"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { RecordsSubnav } from "@/components/records/records-subnav";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import { BrandMark } from "@/components/wwe-logos";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { fetchChampionshipBoard, type ChampionshipBoard } from "@/lib/championship-api";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { beltImage } from "@/lib/wwe-assets";

/**
 * 벨트 목록 (2026-12-29 사용자 — 「벨트도 따로 페이지를 만들어서」).
 *
 * 벨트를 **그림으로 고르는 입구**다. 누르면 그 벨트의 역대 챔피언·기록 페이지
 * (`/data-center/championships/[belt]`)로 간다. 목록은 현 챔피언 보드에서 오므로 현존
 * 벨트만 선다 — 폐지 벨트는 데이터 센터 「벨트」 표의 접힌 줄에 있다.
 *
 * 카드는 벨트 사진이 투명 배경 금속이라 어두운 면이다(DESIGN §2 구역 예외 — 홈 「현재
 * 챔피언」 대표 카드와 같은 이유).
 */
export default function RecordsBeltsPage() {
  const [board, setBoard] = useState<ChampionshipBoard | null | undefined>(undefined);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const result = await fetchChampionshipBoard();
      if (!cancelled) setBoard(result);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const credited = [
    ...new Set(board?.brands.flatMap((b) => b.titles.flatMap((t) => t.champions)) ?? []),
  ].flatMap((name) => {
    const photo = wrestlerPhoto(name);
    return photo ? [{ name, photo }] : [];
  });

  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <PageHeader
          title="벨트"
          description="벨트를 고르면 역대 챔피언·최장 재위·초대 챔피언 같은 기록을 볼 수 있습니다."
          className="mb-4"
        />

        <RecordsSubnav active="belts" />

        {board === undefined ? (
          <div className="flex items-center justify-center gap-2 border-y border-border py-10 text-sm text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin text-brand-400/80" />
            불러오는 중…
          </div>
        ) : board === null ? (
          <p className="border-y border-border py-10 text-center text-sm text-muted-foreground">
            벨트 목록을 불러오지 못했습니다.
          </p>
        ) : (
          <div className="flex flex-col gap-10">
            {board.brands.map((brand) => (
              <section key={brand.id} aria-labelledby={`belts-${brand.id}`}>
                <div className="mb-4 flex items-center gap-3 border-t-2 border-foreground pt-3">
                  <BrandMark brand={brand.id === "global" ? null : brand.id} className="h-7" />
                  <h2
                    id={`belts-${brand.id}`}
                    className="text-lg font-bold text-foreground sm:text-xl"
                  >
                    {brand.label}
                  </h2>
                </div>
                <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                  {brand.titles.map((title) => {
                    const belt = beltImage(title.beltName, "hero");
                    return (
                      <li key={title.beltName}>
                        <Link
                          href={`/data-center/championships/${encodeURIComponent(title.beltName)}`}
                          className="dark flex h-full flex-col rounded-xl bg-card p-4 text-foreground transition-colors hover:bg-card-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground"
                        >
                          <span className="flex h-28 items-center justify-center">
                            {belt ? (
                              // eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진, images.unoptimized 설정
                              <img
                                src={belt}
                                alt=""
                                aria-hidden
                                className="max-h-full w-auto max-w-full object-contain"
                              />
                            ) : (
                              <span className="font-sport text-lg text-muted-foreground">
                                {title.beltName}
                              </span>
                            )}
                          </span>
                          <span className="mt-3 line-clamp-2 text-sm font-semibold">
                            {title.beltName}
                          </span>
                          <span className="mt-3 flex items-center gap-3">
                            {title.champions.length > 0 && (
                              <span className="flex -space-x-2">
                                {title.champions.map((name) => (
                                  <WrestlerAvatar
                                    key={name}
                                    photo={wrestlerPhoto(name)}
                                    className="size-9 ring-2 ring-card"
                                  />
                                ))}
                              </span>
                            )}
                            <span className="min-w-0 truncate text-sm text-muted-foreground">
                              {title.champions.length === 0
                                ? "공석"
                                : (title.teamName ?? title.champions.join(" & "))}
                            </span>
                          </span>
                          <span className="mt-auto pt-3 text-xs font-semibold text-brand-link">
                            역대 챔피언·기록 →
                          </span>
                        </Link>
                      </li>
                    );
                  })}
                </ul>
              </section>
            ))}
            <PhotoCredits items={credited} className="leading-relaxed" />
          </div>
        )}
      </div>
    </WweArenaShell>
  );
}
