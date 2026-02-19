import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
    reactStrictMode: false,
    output: 'standalone',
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
    async rewrites() {
        return [
            {
                source: '/api/:path*',
                destination: 'http://localhost:8003/api/:path*',
            },
        ];
    },
};

export default nextConfig;
