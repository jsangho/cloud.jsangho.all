/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: false,
  typescript: {
    ignoreBuildErrors: true,
  },
  images: {
    unoptimized: true,
  },
  /**
   * 겹치던 화면을 데이터 센터로 합쳤다 (2026-12-30). 옛 주소·북마크가 깨지지 않게
   * 임시(307)로 돌린다. 선수 상세(`/records/[name]`)와 비교(`/records/compare`)는 그대로다.
   */
  async redirects() {
    return [
      { source: "/records", destination: "/data-center/wrestlers", permanent: false },
      { source: "/records/belts", destination: "/data-center/championships", permanent: false },
      { source: "/records/champions", destination: "/data-center/championships", permanent: false },
    ];
  },
};

export default nextConfig;
