import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  cacheComponents: true,
  partialPrefetching: true,
  poweredByHeader: false,
  htmlLimitedBots: /.*/,
  skipTrailingSlashRedirect: true,
  experimental: { globalNotFound: true },
  typescript: { ignoreBuildErrors: process.env.TYPES_CHECKED_IN_CI === "1" },
  images: {
    formats: ["image/avif", "image/webp"],
    qualities: [60, 75],
    imageSizes: [16, 32, 48, 64, 96, 128, 256, 384, 480],
    localPatterns: [
      { pathname: "/**", search: "" },
      { pathname: "/media/**", search: "?crop=portrait" },
    ],
  },
  outputFileTracingIncludes: {
    "/og/[locale]/[kind]/[file]": ["./assets/fonts/og/*.ttf"],
  },
  async headers() {
    const noindex = [{ key: "X-Robots-Tag", value: "noindex, nofollow" }];
    const security = [
      {
        key: "Content-Security-Policy",
        value: "frame-ancestors 'self'; base-uri 'self'; object-src 'none'; form-action 'self'",
      },
      { key: "X-Frame-Options", value: "SAMEORIGIN" },
      { key: "X-Content-Type-Options", value: "nosniff" },
      { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
    ];
    return [
      { source: "/:path*", headers: security },
      {
        source: "/hero/:path*",
        headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }],
      },
      { source: "/admin/:path*", headers: noindex },
      { source: "/api/:path*", headers: noindex },
      { source: "/md/:path*", headers: noindex },
      {
        source: "/((?!_next/|api/|admin/|media/|hero/|og/|md/).*)",
        headers: [{ key: "Link", value: '</llms.txt>; rel="describedby"; type="text/plain"' }],
      },
    ];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
