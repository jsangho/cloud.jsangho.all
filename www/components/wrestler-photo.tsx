import { UserRound } from "lucide-react";
import type { WrestlerPhoto } from "@/lib/wrestler-photos";
import { cn } from "@/lib/utils";

/** 원형 선수 사진. 사진이 없으면 같은 크기의 빈 원이다 — 레이아웃이 흔들리지 않게. */
export function WrestlerAvatar({
  photo,
  className,
}: {
  photo: WrestlerPhoto | null | undefined;
  /** 크기는 `size-*` 로 준다. */
  className?: string;
}) {
  if (!photo) {
    return (
      <span
        className={cn(
          "flex shrink-0 items-center justify-center rounded-full bg-surface-2 text-muted-foreground",
          className,
        )}
        aria-hidden
      >
        <UserRound className="size-1/2" />
      </span>
    );
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element -- 정적 webp, images.unoptimized 설정
    <img
      src={photo.src}
      alt=""
      loading="lazy"
      className={cn("shrink-0 rounded-full bg-surface-2 object-cover object-top", className)}
    />
  );
}

/**
 * 사진 출처. CC BY·BY-SA 는 작가·라이선스 표기가 **사용 조건**이다 — 사진을 보여 주는
 * 화면마다 이 줄을 단다. 이름을 누르면 공용 파일 페이지, 라이선스를 누르면 원문이다.
 */
export function PhotoCredits({
  items,
  className,
}: {
  items: { name: string; photo: WrestlerPhoto }[];
  className?: string;
}) {
  if (items.length === 0) return null;
  return (
    <p className={cn("text-xs text-muted-foreground", className)}>
      사진(원형으로 자름): 위키미디어 공용 —{" "}
      {items.map(({ name, photo }, i) => (
        <span key={name}>
          {i > 0 && " · "}
          <a
            href={photo.filePage}
            target="_blank"
            rel="noopener noreferrer"
            className="hover:text-foreground hover:underline"
          >
            {name}
          </a>
          {photo.artist && ` (${photo.artist}`}
          {photo.license && (
            <>
              {photo.artist ? ", " : " ("}
              {photo.licenseUrl ? (
                <a
                  href={photo.licenseUrl}
                  target="_blank"
                  rel="noopener noreferrer license"
                  className="hover:text-foreground hover:underline"
                >
                  {photo.license}
                </a>
              ) : (
                photo.license
              )}
            </>
          )}
          {(photo.artist || photo.license) && ")"}
        </span>
      ))}
    </p>
  );
}
