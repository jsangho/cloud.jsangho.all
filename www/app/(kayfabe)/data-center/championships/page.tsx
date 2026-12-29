"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  DataCenterShell,
  DataUnavailable,
  LoadingBlock,
  StatTile,
} from "@/components/data-center/data-center-shell";
import { fetchChampionshipStats, type ChampionshipStats } from "@/lib/data-center-api";
import { fetchChampionshipBoard } from "@/lib/championship-api";
import type { ChampionshipBoard } from "@/lib/championship-api";
import { BrandMark } from "@/components/wwe-logos";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { beltImage } from "@/lib/wwe-assets";

function beltHref(beltName: string): string {
  return `/data-center/championships/${encodeURIComponent(beltName)}`;
}

/** 목록용 작은 벨트 사진. 사진이 없는 벨트는 같은 폭의 빈 자리로 줄을 맞춘다. */
function BeltThumb({ beltName, className }: { beltName: string; className?: string }) {
  const src = beltImage(beltName);
  if (!src) return <span aria-hidden className={`shrink-0 ${className ?? ""}`} />;
  return (
    // eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진, images.unoptimized 설정
    <img src={src} alt="" aria-hidden className={`shrink-0 object-contain ${className ?? ""}`} />
  );
}

/**
 * 챔피언십 (Phase 2 §9).
 *
 * 현 챔피언은 **이미 있던** `/api/title-acquisitions/` 보드를 그대로 쓰고,
 * 획득 집계만 데이터 센터 API가 낸다 — 같은 것을 두 곳에서 만들지 않는다.
 *
 * **최장 재위는 없다.** `won_at`이 `"Payback — June 16, 2013"` 같은 자유 텍스트라
 * 재위 기간을 낼 수 없다(2026-08-20 사용자 결정). 날짜를 추정해 넣지 않는다.
 */
export default function DataCenterChampionshipsPage() {
  const [stats, setStats] = useState<ChampionshipStats | null>(null);
  const [board, setBoard] = useState<ChampionshipBoard | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const [s, b] = await Promise.all([fetchChampionshipStats(), fetchChampionshipBoard()]);
      if (cancelled) return;
      setStats(s);
      setBoard(b);
      setLoading(false);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const shown = [
    ...new Set([
      ...(board?.brands.flatMap((b) => b.titles.flatMap((t) => t.champions)) ?? []),
      ...(stats?.topHolders.map((h) => h.name) ?? []),
    ]),
  ];
  const credited = shown.flatMap((name) => {
    const photo = wrestlerPhoto(name);
    return photo ? [{ name, photo }] : [];
  });

  return (
    <DataCenterShell
      title="벨트"
      description="현 챔피언과 벨트별 획득 기록입니다. 재위 기간은 원본이 자유 텍스트라 계산하지 않습니다."
    >
      {loading ? (
        <LoadingBlock rows={4} />
      ) : (
        <div className="flex flex-col gap-8">
          {stats && (
            <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
              <StatTile value={stats.beltCount} label="Belts" note="현존" tone="gold" />
              <StatTile value={stats.totalAcquisitions} label="Reigns" note="폐지 벨트 포함" />
              <StatTile value={stats.holderCount} label="Champions" note="폐지 벨트 포함" />
              <StatTile
                value={stats.topHolders[0]?.name ?? null}
                label="Most Reigns"
                note={
                  stats.topHolders[0]
                    ? `${stats.topHolders[0].reigns}회 · 벨트 ${stats.topHolders[0].belts}종`
                    : undefined
                }
                tone="gold"
              />
            </div>
          )}

          <section aria-labelledby="current-champions">
            <h2
              id="current-champions"
              className="mb-4 border-t-2 border-foreground pt-3 text-lg font-bold text-foreground sm:text-xl"
            >
              현 챔피언
              {board && (
                <span className="ml-2 text-xs font-normal text-muted-foreground">
                  {board.asOf} 기준
                </span>
              )}
            </h2>
            {!board ? (
              <DataUnavailable what="현 챔피언 보드" />
            ) : (
              <div className="grid grid-cols-1 gap-3 lg:grid-cols-2">
                {board.brands.map((brand) => (
                  <div key={brand.id} className="rounded-xl border border-border bg-card p-4">
                    <div className="flex items-center gap-3">
                      <BrandMark brand={brand.id === "global" ? null : brand.id} className="h-6" />
                      <p className="font-sport text-base text-foreground">{brand.label}</p>
                    </div>
                    <ul className="mt-2 flex flex-col gap-2">
                      {brand.titles.map((title) => (
                        <li
                          key={`${brand.id}-${title.beltName}`}
                          className="flex flex-wrap items-center gap-x-2 gap-y-0.5 border-t border-border pt-2 first:border-0 first:pt-0"
                        >
                          <BeltThumb beltName={title.beltName} className="h-6 w-12" />
                          <Link
                            href={beltHref(title.beltName)}
                            className="min-w-0 flex-1 text-xs text-muted-foreground underline-offset-4 hover:text-foreground hover:underline"
                          >
                            {title.beltName}
                          </Link>
                          <span className="flex -space-x-2">
                            {title.champions.map((name) => (
                              <WrestlerAvatar
                                key={name}
                                photo={wrestlerPhoto(name)}
                                className="size-7 ring-2 ring-card"
                              />
                            ))}
                          </span>
                          <span className="text-sm text-brand-link">
                            {title.champions.length === 0 && (
                              <span className="text-muted-foreground">공석</span>
                            )}
                            {title.champions.map((name, index) => (
                              <span key={name}>
                                {index > 0 && " & "}
                                <Link
                                  href={`/records/${encodeURIComponent(name)}`}
                                  className="underline-offset-4 hover:underline"
                                >
                                  {name}
                                </Link>
                              </span>
                            ))}
                          </span>
                          <span className="text-xs tabular-nums text-muted-foreground">
                            {title.wonAt}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            )}
          </section>

          {!stats ? (
            <DataUnavailable what="벨트 집계" />
          ) : (
            <>
              <section aria-labelledby="most-reigns">
                <h2
                  id="most-reigns"
                  className="mb-4 border-t-2 border-foreground pt-3 text-lg font-bold text-foreground sm:text-xl"
                >
                  최다 획득
                </h2>
                <ul className="grid grid-cols-1 gap-x-8 sm:grid-cols-2 lg:grid-cols-3">
                  {stats.topHolders.map((holder, index) => (
                    <li key={holder.name}>
                      <Link
                        href={`/records/${encodeURIComponent(holder.name)}`}
                        className="flex items-center gap-3 border-b border-border py-2.5 transition-colors hover:text-brand-link"
                      >
                        <span className="w-5 shrink-0 text-sm font-bold tabular-nums text-muted-foreground">
                          {index + 1}
                        </span>
                        <WrestlerAvatar photo={wrestlerPhoto(holder.name)} className="size-9" />
                        <span className="min-w-0 flex-1 truncate text-sm text-foreground">
                          {holder.name}
                        </span>
                        <span className="shrink-0 text-sm font-bold tabular-nums text-brand-link">
                          {holder.reigns}회
                        </span>
                        <span className="shrink-0 text-xs tabular-nums text-muted-foreground">
                          벨트 {holder.belts}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>

              <section aria-labelledby="belt-table">
                <h2
                  id="belt-table"
                  className="mb-4 border-t-2 border-foreground pt-3 text-lg font-bold text-foreground sm:text-xl"
                >
                  벨트별 획득 횟수
                  <span className="ml-2 text-xs font-normal text-muted-foreground">
                    지금 있는 벨트 {stats.belts.length}종
                  </span>
                </h2>
                <div className="overflow-x-auto rounded-xl border border-border">
                  <table className="w-full min-w-[34rem] border-collapse text-sm">
                    <thead>
                      <tr className="bg-card-2 text-left text-xs uppercase tracking-wide text-muted-foreground">
                        <th className="px-4 py-2 font-medium">벨트</th>
                        <th className="px-4 py-2 text-right font-medium">획득</th>
                        <th className="px-4 py-2 text-right font-medium">보유자</th>
                        <th className="px-4 py-2 font-medium">최다</th>
                      </tr>
                    </thead>
                    <tbody>
                      {stats.belts.map((belt) => (
                        <tr key={belt.beltName} className="border-t border-border bg-card">
                          <td className="px-4 py-2">
                            <span className="flex items-center gap-3">
                              <BeltThumb beltName={belt.beltName} className="h-7 w-14" />
                              <span>
                                <Link
                                  href={beltHref(belt.beltName)}
                                  className="text-brand-link underline-offset-4 hover:underline"
                                >
                                  {belt.beltName}
                                </Link>
                                {belt.formerNames.length > 0 && (
                                  <span className="ml-2 text-xs text-muted-foreground">
                                    옛 이름 {belt.formerNames.join(" · ")} 포함
                                  </span>
                                )}
                              </span>
                            </span>
                          </td>
                          <td className="px-4 py-2 text-right tabular-nums text-foreground">
                            {belt.reigns > 0 ? belt.reigns : "—"}
                          </td>
                          <td className="px-4 py-2 text-right tabular-nums text-muted-foreground">
                            {belt.holders > 0 ? belt.holders : "—"}
                          </td>
                          <td className="px-4 py-2 text-muted-foreground">
                            {belt.topHolder ? (
                              <>
                                <Link
                                  href={`/records/${encodeURIComponent(belt.topHolder)}`}
                                  className="text-brand-link underline-offset-4 hover:underline"
                                >
                                  {belt.topHolder}
                                </Link>
                                <span className="ml-1 tabular-nums">{belt.topHolderReigns}회</span>
                              </>
                            ) : (
                              "기록 없음"
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <PhotoCredits items={credited} className="mt-3 leading-relaxed" />
                <p className="mt-2 text-xs text-muted-foreground">
                  원본의 획득 일자가 자유 텍스트(예: “Payback — June 16, 2013”)라 재위 기간은
                  계산하지 않습니다. 데이터 구조가 정리되면 최장 재위를 더합니다.
                </p>
                {stats.excludedBelts.length > 0 && (
                  <details className="mt-2 text-xs text-muted-foreground">
                    <summary className="cursor-pointer">
                      집계에서 뺀 벨트 {stats.excludedBelts.length}종 ·{" "}
                      {stats.excludedBelts.reduce((sum, b) => sum + b.reigns, 0)}회
                    </summary>
                    <ul className="mt-2 flex flex-col gap-1">
                      {stats.excludedBelts.map((belt) => (
                        <li key={belt.beltName}>
                          <span className="text-foreground">{belt.beltName}</span>{" "}
                          <span className="tabular-nums">{belt.reigns}회</span> — {belt.reason}
                        </li>
                      ))}
                    </ul>
                  </details>
                )}
              </section>
            </>
          )}
        </div>
      )}
    </DataCenterShell>
  );
}
