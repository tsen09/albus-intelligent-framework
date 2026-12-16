"""Contract tests for the public Albus exception hierarchy."""

import importlib
import json
import pkgutil
import unittest

from albus.shared import exceptions as errors


class SharedExceptionTests(unittest.TestCase):
    def test_exports_match_modules(self) -> None:
        discovered = {}
        for info in pkgutil.iter_modules(errors.__path__):
            module = importlib.import_module(f"{errors.__name__}.{info.name}")
            for name, cls in vars(module).items():
                if isinstance(cls, type) and cls.__module__ == module.__name__:
                    self.assertNotIn(name, discovered)
                    discovered[name] = cls
                    self.assertIs(getattr(errors, name), cls)
        self.assertCountEqual(errors.__all__, discovered.keys())

    def test_contract(self) -> None:
        codes = set()
        self.assertEqual(errors.AlbusError.__bases__, (Exception,))
        for name in errors.__all__:
            with self.subTest(name=name):
                cls = getattr(errors, name)
                self.assertTrue(issubclass(cls, errors.AlbusError))
                error = cls()
                self.assertEqual(str(error), cls.public_message)
                self.assertTrue(str(error))
                self.assertIsInstance(error.retryable, bool)
                self.assertRegex(error.code, r"^[a-z]+[.][a-z][a-z0-9_]*$")
                self.assertNotIn(error.code, codes)
                codes.add(error.code)

    def test_public_payload_excludes_context_and_cause(self) -> None:
        try:
            raise errors.LLMTimeoutError(
                "private prompt", context={"key": "secret"}
            ) from TimeoutError("internal URL")
        except errors.LLMError as exc:
            self.assertIsInstance(exc.__cause__, TimeoutError)
            self.assertEqual(exc.args, ("private prompt",))
            self.assertEqual(exc.context["key"], "secret")
            self.assertEqual(
                json.loads(json.dumps(exc.to_public_dict())),
                {"code": "llm.timeout", "message": "The language model request timed out."},
            )
        else:
            self.fail("Expected an LLM failure")

    def test_context_is_per_instance(self) -> None:
        original = {"operation": "read"}
        first = errors.DatabaseError(context=original)
        original.clear()
        self.assertEqual(first.context, {"operation": "read"})
        self.assertEqual(errors.DatabaseError().context, {})

    def test_domain_boundaries(self) -> None:
        self.assertIsInstance(errors.UserNotAuthorizedError(), errors.AuthorizationError)
        self.assertNotIsInstance(errors.UserNotAuthorizedError(), errors.AuthenticationError)
        self.assertIsInstance(errors.MCPToolCallError(), errors.ToolError)
        self.assertIsInstance(errors.MCPToolCallError(), errors.MCPError)
        self.assertIsInstance(errors.MissingSettingError(), errors.ConfigurationError)
        self.assertEqual(errors.UserNotAuthorizedError.code, "authorization.user_not_authorized")

    def test_retry_hints(self) -> None:
        self.assertTrue(errors.LLMTimeoutError.retryable)
        self.assertFalse(errors.LLMMaxRetriesError.retryable)
        self.assertFalse(errors.ToolTimeoutError.retryable)
        self.assertFalse(errors.UserNotAuthorizedError.retryable)
