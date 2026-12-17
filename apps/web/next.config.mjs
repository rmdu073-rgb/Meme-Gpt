/** @type {import('next').NextConfig} */
const nextConfig = {
  // Allow meme images from CDN domains
  images: {
    remotePatterns: [
      { protocol: 'https', hostname: 'cdn.memegpt.com' },
      { protocol: 'https', hostname: '*.r2.dev' },
      { protocol: 'https', hostname: 'i.imgflip.com' },
      { protocol: 'https', hostname: 'imgflip.com' },
      { protocol: 'https', hostname: '*.imgflip.com' },
      { protocol: 'https', hostname: 'media.giphy.com' },
      { protocol: 'https', hostname: '*.giphy.com' },
      { protocol: 'https', hostname: 'media.tenor.com' },
      { protocol: 'https', hostname: 'media1.tenor.com' },
      { protocol: 'https', hostname: '*.tenor.com' },
      { protocol: 'http', hostname: 'localhost' },
    ],

  },

  async rewrites() {
    // In production the browser calls same-origin /api/v1/* (lib/api.ts falls
    // back to ''), and this rewrite forwards it to the FastAPI deployment named
    // by NEXT_PUBLIC_API_URL. Without the variable there is no backend to reach.
    const backend = process.env.NEXT_PUBLIC_API_URL;
    if (backend) {
      return [
        { source: '/api/v1/:path*', destination: `${backend}/api/v1/:path*` },
        { source: '/api/proxy/:path*', destination: `${backend}/api/:path*` },
      ];
    }
    // Proxy /api/proxy/* → FastAPI backend during development
    return [
      {
        source: '/api/proxy/:path*',
        destination: `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/:path*`,
      },
    ];
  },

  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'X-XSS-Protection', value: '1; mode=block' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
        ],
      },
    ];
  },
};

export default nextConfig;
