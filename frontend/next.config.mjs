/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    unoptimized: true,
  },
  experimental: {
    optimizePackageImports: ['@/lib'],
  },
  typescript: {
    tsconfigPath: './tsconfig.json',
  },
  turbopack: {},
}

export default nextConfig
