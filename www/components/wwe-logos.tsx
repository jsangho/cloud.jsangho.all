import { brandLogo, pleLogo } from "@/lib/wwe-assets";
import { cn } from "@/lib/utils";

/**
 * 대회 로고. 로고 대부분이 **흰 글자**라 밝은 면에 그대로 얹으면 사라진다 — 그래서 늘
 * 어두운 판(`.dark` + `bg-card`, 홈 「다음 PLE」 띠와 같은 면) 위에 선다. 로고가 없는 대회
 * (NXT 대회 등)는 아무것도 그리지 않는다 — 이름은 이웃 글자가 말한다.
 */
export function PleLogoPlate({
  slug,
  className,
  imgClassName,
}: {
  slug: string;
  /** 판 크기·여백. */
  className?: string;
  /** 로고 높이(`h-*`). */
  imgClassName?: string;
}) {
  const src = pleLogo(slug);
  if (!src) return null;
  return (
    <span
      aria-hidden
      className={cn(
        "dark flex items-center justify-center rounded-lg bg-card px-3 py-2",
        className,
      )}
    >
      {/* eslint-disable-next-line @next/next/no-img-element -- 정적 로고, images.unoptimized 설정 */}
      <img src={src} alt="" className={cn("h-8 w-auto max-w-full object-contain", imgClassName)} />
    </span>
  );
}

/**
 * 브랜드 로고 — 구분 표시라 장식으로 숨기고, 이름은 `sr-only` 로 읽힌다. 로고가 없는
 * 브랜드(Evolve·Free Agent)는 글자 라벨로 대신한다.
 *
 * RAW·NXT 로고는 글자가 흰색·은색이라 밝은 면에선 빨간 띠만 남는다(실측) — 그래서 대회
 * 로고처럼 작은 어두운 판 위에 선다. 판은 어두운 면 위에서도 그대로 둔다(한 모양).
 */
export function BrandMark({
  brand,
  className,
}: {
  brand: string | null | undefined;
  className?: string;
}) {
  if (!brand) return null;
  const src = brandLogo(brand);
  if (!src) {
    return <span className={cn("shrink-0 text-xs text-muted-foreground", className)}>{brand}</span>;
  }
  return (
    <span className="dark inline-flex shrink-0 items-center rounded-md bg-card px-1.5 py-1">
      {/* eslint-disable-next-line @next/next/no-img-element -- 정적 로고, images.unoptimized 설정 */}
      <img src={src} alt="" aria-hidden className={cn("h-4 w-auto object-contain", className)} />
      <span className="sr-only">{brand}</span>
    </span>
  );
}
