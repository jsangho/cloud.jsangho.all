"use client";

import Image from "next/image";
import { useRef, useState } from "react";

/**
 * 사진 캐러셀 — 옆으로 한 장씩 넘긴다.
 *
 * 넘기는 방법은 셋이다: 손가락이나 트랙패드로 밀기(브라우저의 scroll-snap),
 * 이전·다음 버튼, 점 버튼. 버튼은 화면이 좁아도 항상 보이게 아래에 둔다.
 * 키보드는 버튼에 포커스를 두고 Enter로 넘긴다.
 *
 * 사진은 전부 DOM에 올라가지만 `priority` 는 첫 장만 쓴다 — 나머지는 넘길 때
 * 가져와도 늦지 않다.
 */

export type CarouselPhoto = { src: string; alt: string };

export function PhotoCarousel({ photos }: { photos: readonly CarouselPhoto[] }) {
  const trackRef = useRef<HTMLDivElement>(null);
  const [index, setIndex] = useState(0);
  const single = photos.length <= 1;

  function go(target: number) {
    const track = trackRef.current;
    if (!track) return;
    const next = (target + photos.length) % photos.length;
    track.scrollTo({ left: next * track.clientWidth, behavior: "smooth" });
    setIndex(next);
  }

  function syncIndex() {
    const track = trackRef.current;
    if (!track || track.clientWidth === 0) return;
    setIndex(Math.round(track.scrollLeft / track.clientWidth));
  }

  return (
    <div className="flex flex-col gap-4">
      <div
        ref={trackRef}
        onScroll={syncIndex}
        tabIndex={0}
        role="region"
        aria-roledescription="캐러셀"
        aria-label="프로젝트 사진"
        className="flex snap-x snap-mandatory overflow-x-auto rounded-2xl border border-border bg-card-2 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand-link"
      >
        {photos.map((photo, i) => (
          <div
            key={photo.src}
            role="group"
            aria-roledescription="슬라이드"
            aria-label={`${i + 1} / ${photos.length}`}
            className="relative aspect-[16/10] w-full shrink-0 snap-start"
          >
            <Image
              src={photo.src}
              alt={photo.alt}
              fill
              sizes="(max-width: 896px) 100vw, 896px"
              className="object-cover object-top"
              priority={i === 0}
            />
          </div>
        ))}
      </div>

      {!single && (
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-2" role="group" aria-label="사진 위치">
            {photos.map((photo, i) => (
              <button
                key={photo.src}
                type="button"
                onClick={() => go(i)}
                aria-label={`${i + 1}번 사진`}
                aria-current={i === index}
                className={
                  i === index
                    ? "size-2.5 rounded-full bg-foreground"
                    : "size-2.5 rounded-full bg-border hover:bg-muted-foreground"
                }
              />
            ))}
          </div>

          <div className="flex items-center gap-2 text-sm">
            <button
              type="button"
              onClick={() => go(index - 1)}
              className="rounded-full border border-border px-4 py-1.5 text-foreground transition-colors hover:bg-card-2"
            >
              이전
            </button>
            <span className="min-w-12 text-center tabular-nums text-muted-foreground">
              {index + 1} / {photos.length}
            </span>
            <button
              type="button"
              onClick={() => go(index + 1)}
              className="rounded-full border border-border px-4 py-1.5 text-foreground transition-colors hover:bg-card-2"
            >
              다음
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
