import { UserRound } from "lucide-react";
import { photosForSide, type WrestlerPhoto } from "@/lib/wrestler-photos";
import { cn } from "@/lib/utils";
import thumbs from "@/lib/wrestler-thumbs.json";

/**
 * 원본과 축소본(`w96`·`w256`) 중 화면 크기에 맞는 판을 브라우저가 고르게 한다 (2026-12-29).
 * 500px 원본을 작은 원에 바로 넣으면 크게 한 번에 줄이면서 잔무늬가 자글자글하게 깨졌다.
 * 축소본은 `scripts/build_wrestler_thumbs.py` 가 만들고 색인을 쓴다. wwe.com 핫링크는 없다.
 */
const THUMB_WIDTHS = thumbs as Record<string, number[]>;

function srcSetFor(src: string): string | undefined {
  const widths = THUMB_WIDTHS[src];
  if (!widths || widths.length < 2) return undefined;
  const full = widths[widths.length - 1];
  return widths
    .map((w) => `${w === full ? src : src.replace("/wrestlers/", `/wrestlers/w${w}/`)} ${w}w`)
    .join(", ");
}

/** 원이 그려질 가장 큰 폭(px) — `size-N`·`sm:size-N` 중 큰 값. 못 읽으면 96. */
function displayPx(className: string | undefined): number {
  const sizes = [...(className ?? "").matchAll(/(?:^|\s)(?:sm:|md:|lg:)?size-(\d+)/g)].map(
    (m) => Number(m[1]) * 4,
  );
  return sizes.length > 0 ? Math.max(...sizes) : 96;
}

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
  if (photo.crop) {
    const { x, y, w, h } = photo.crop;
    return (
      <span
        className={cn(
          "relative block shrink-0 overflow-hidden rounded-full bg-surface-2",
          className,
        )}
      >
        {/* eslint-disable-next-line @next/next/no-img-element -- wwe.com 핫링크, images.unoptimized 설정 */}
        <img
          src={photo.src}
          alt=""
          loading="lazy"
          referrerPolicy="no-referrer"
          srcSet={srcSetFor(photo.src)}
          sizes={`${Math.ceil((displayPx(className) * 100) / w)}px`}
          className="absolute max-w-none"
          style={{
            width: `${10000 / w}%`,
            height: `${10000 / h}%`,
            left: `${(-x * 100) / w}%`,
            top: `${(-y * 100) / h}%`,
          }}
        />
      </span>
    );
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element -- 정적 webp·wwe.com 핫링크, images.unoptimized 설정
    <img
      src={photo.src}
      alt=""
      loading="lazy"
      referrerPolicy="no-referrer"
      srcSet={srcSetFor(photo.src)}
      sizes={`${displayPx(className)}px`}
      style={photo.position ? { objectPosition: photo.position } : undefined}
      className={cn("shrink-0 rounded-full bg-surface-2 object-cover object-top", className)}
    />
  );
}

/**
 * 경기 카드 한 칸의 사진 — 단식이면 한 장, 태그 칸이면 멤버 사진을 겹쳐 세운다. 사진이 하나도
 * 없으면 빈 원 하나로 자리를 지킨다(카드 좌우 높이가 맞아야 마주 본다).
 */
export function SideAvatars({
  side,
  className,
  ringClassName = "ring-card",
}: {
  side: string;
  /** 원 하나의 크기(`size-*`). */
  className?: string;
  /** 겹칠 때 원 사이 테두리 색 — 놓이는 면의 색과 맞춘다. */
  ringClassName?: string;
}) {
  const photos = photosForSide(side);
  if (photos.length <= 1) {
    return <WrestlerAvatar photo={photos[0]?.photo} className={className} />;
  }
  return (
    <span className="flex -space-x-3">
      {photos.map(({ name, photo }) => (
        <WrestlerAvatar
          key={name}
          photo={photo}
          className={cn(className, "ring-2", ringClassName)}
        />
      ))}
    </span>
  );
}

/**
 * 사진 출처. CC BY·BY-SA 는 작가·라이선스 표기가 **사용 조건**이다 — 사진을 보여 주는
 * 화면마다 이 줄을 단다. 이름을 누르면 공용 파일 페이지, 라이선스를 누르면 원문이다.
 * wwe.com 핫링크 사진은 따로 묶어 「사진: WWE.com」 으로 적고, 이름은 wwe.com 프로필로 간다.
 */
export function PhotoCredits({
  items,
  className,
}: {
  items: { name: string; photo: WrestlerPhoto }[];
  className?: string;
}) {
  const commons = items.filter(({ photo }) => photo.source !== "wwe");
  const wwe = items.filter(({ photo }) => photo.source === "wwe");
  if (items.length === 0) return null;
  return (
    <p className={cn("text-xs text-muted-foreground", className)}>
      {commons.length > 0 && (
        <>
          사진(원형으로 자름): 위키미디어 공용 —{" "}
          {commons.map(({ name, photo }, i) => (
            <span key={name}>
              {i > 0 && " · "}
              <CreditLink href={photo.filePage}>{name}</CreditLink>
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
        </>
      )}
      {commons.length > 0 && wwe.length > 0 && <br />}
      {wwe.length > 0 && (
        <>
          사진: WWE.com —{" "}
          {wwe.map(({ name, photo }, i) => (
            <span key={name}>
              {i > 0 && " · "}
              <CreditLink href={photo.filePage}>{name}</CreditLink>
            </span>
          ))}
        </>
      )}
    </p>
  );
}

function CreditLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="hover:text-foreground hover:underline"
    >
      {children}
    </a>
  );
}
