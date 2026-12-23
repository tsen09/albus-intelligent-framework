"""Offline checks for Albus agent helpers and delegation."""

import asyncio
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from albus.agents.base import BaseAgent
from albus.agents.subagents.conversation_agent.conversation_agent import (
    ConversationAgent,
    ConversationEvent,
)
from albus.agents.utils.instructions import load_instructions
from albus.agents.utils.messages import build_messages, final_text, text_delta
from albus.models.factory import build_model
from albus.shared.config.loader import ConfigurationError
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool


class FakeModel(FakeMessagesListChatModel):
    def bind_tools(self, *args, **kwargs):
        return self


class AgentTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "AGENTS.md"
        self.path.write_text("Answer quickly.", encoding="utf-8")
        self.settings = Mock()
        self.config = SimpleNamespace(
            name="conversation_agent",
            enabled=True,
            streaming_enabled=True,
            execution_timeout_seconds=5,
            max_turns=5,
            max_tool_calls=3,
            tools=None,
            disallowed_tools=["task"],
            skills=None,
            system_prompt="Guide",
            prompt_overlay=SimpleNamespace(apply=str.strip),
        )
        self.settings.subagents = {"conversation_agent": self.config}

    def test_skills(self):
        root = self.path.parent / ".skills"
        for name in ("a", "b"):
            (root / name).mkdir(parents=True)
            (root / name / "SKILL.md").write_text("Skill " + name, encoding="utf-8")
        self.assertNotIn("Skill", load_instructions(self.path))
        self.assertNotIn(
            "Skill", load_instructions(self.path, skills_path=root, skills=[])
        )
        selected = load_instructions(self.path, skills_path=root, skills=["b"])
        self.assertIn("Skill b", selected)
        self.assertNotIn("Skill a", selected)
        with self.assertRaises(ConfigurationError):
            load_instructions(self.path, skills_path=root, skills=["missing"])

    def test_messages(self):
        history = [HumanMessage(content="first")]
        self.assertEqual(len(build_messages("next", history)), 2)
        self.assertEqual(len(history), 1)
        for question in (" ", "a\x00b"):
            with self.assertRaises(ValueError):
                build_messages(question)
        self.assertEqual(final_text(AIMessage(content="ok")), "ok")
        self.assertEqual(text_delta(history[0]), "")
        with self.assertRaises(RuntimeError):
            final_text(history[0])

    def test_factory(self):
        self.settings.model_for.return_value = SimpleNamespace(
            provider="openrouter", model="test", max_output_tokens=100
        )
        self.settings.llm = SimpleNamespace(
            providers={"openrouter": SimpleNamespace(base_url=None)},
            timeout_seconds=4,
            max_retries=1,
        )
        with patch("langchain_openrouter.ChatOpenRouter") as client:
            build_model(self.settings, "other_agent")
            self.settings.model_for.assert_called_once_with("other_agent")
            self.settings.api_key_for.assert_called_once_with("other_agent")
            self.assertEqual(client.call_args.kwargs["timeout"], 4000)

    def test_optional_agent(self):
        self.config.enabled = False
        self.assertIsNone(ConversationAgent.from_settings(self.settings))
        self.settings.subagents.clear()
        self.assertIsNone(ConversationAgent.from_settings(self.settings))

    def test_lifecycle(self):
        class Echo(BaseAgent):
            async def ainvoke(self, question):
                return question

        logger = Mock()
        agent = Echo(
            name="echo", display_name="Echo", description="Repeat", logger=logger
        )
        log = logger.bind.return_value.bind.return_value
        with self.assertRaises(asyncio.CancelledError), agent._run("json"):
            raise asyncio.CancelledError
        log.info.assert_called_with("chat.generation.cancelled")
        with self.assertRaises(ValueError), agent._run("json"):
            raise ValueError("private")
        log.error.assert_called_once_with(
            "chat.generation.failed", error_type="ValueError"
        )

    async def test_tool_stream(self):
        @tool
        def lookup(question: str) -> str:
            """Look up test data."""
            return "private result"

        model = FakeModel(
            responses=[
                AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "lookup",
                            "args": {"question": "private input"},
                            "id": "test",
                        }
                    ],
                ),
                AIMessage(content="Done"),
            ]
        )
        with patch(ConversationAgent.__module__ + ".build_model", return_value=model):
            agent = ConversationAgent(
                settings=self.settings,
                agents_md_path=self.path,
                tools=[lookup],
                logger=Mock(),
            )
        events = [e async for e in agent.astream("Question")]
        self.assertTrue(all(isinstance(e, ConversationEvent) for e in events))
        self.assertEqual([e.event for e in events], ["tool_start", "tool_end", "token"])
        self.assertNotIn("private", repr(events))
        self.assertEqual(await agent.as_tool().ainvoke({"question": "Again"}), "Done")


if __name__ == "__main__":
    unittest.main()
