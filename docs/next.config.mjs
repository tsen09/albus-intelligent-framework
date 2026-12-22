import { createMDX } from 'fumadocs-mdx/next';
const withMDX = createMDX();
export default withMDX({
  basePath: '/docs',
  reactStrictMode: true,
  experimental: { cpus: 2 },
});
