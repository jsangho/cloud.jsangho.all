"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { ChevronDown } from "lucide-react";
import {
  DataCenterShell,
  DataUnavailable,
  LoadingBlock,
} from "@/components/data-center/data-center-shell";
import { BeltReignHistory } from "@/components/data-center/belt-reign-history";
import {
  fetchBeltDetail,
  fetchBeltReigns,
  type BeltDetail,
  type BeltReigns,
} from "@/lib/data-center-api";
import { fetchChampionshipBoard } from "@/lib/championship-api";
import type { BrandRoster, ChampionshipBoard, TitleReign } from "@/lib/championship-api";
import { formatChampionshipDate, TIER_LABELS } from "@/lib/wwe-current-champions";
import { BeltRecords } from "@/components/data-center/belt-records";
import { SectionHeading } from "@/components/section-heading";
import { BrandMark } from "@/components/wwe-logos";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { beltImage } from "@/lib/wwe-assets";

/**
 * 벨트 하나 (2026-10-07).
 *
 * **두 곳에서 받아 겹친다.** 현 챔피언은 이미 있던 `/api/title-acquisitions/` 보드가
 * 주고, 획득 이력은 데이터 센터가 준다 — 같은 것을 두 곳에서 만들지 않는다.
 *
 * **이력을 시간순으로 늘어놓지 않는다.** `wonAt`이 `"Payback — June 16, 2013"` 같은
 * 자유 텍스트라 정렬하면 틀린 순서가 된다. 보유자를 획득 횟수 순으로 세운다.
 */

type BeltPageState = {
  loading: boolean;
  detail: BeltDetail | null;
  /** 위키 이력 문서에서 옮긴 역대 재위. 못 받으면 `null`. */
  reigns: BeltReigns | null;
  /** 보드에서 찾은 현 챔피언 + 그 브랜드. 보드를 못 받으면 `null`. */
  current: { brand: BrandRoster; reign: TitleReign } | null;
  /** 보드는 받았는데 그 안에 이 벨트가 없었다 = 현존하지 않는 이름이다. */
  notABelt: boolean;
};

const initialState: BeltPageState = {
  loading: true,
  detail: null,
  reigns: null,
  current: null,
  notABelt: false,
};

function findOnBoard(board: ChampionshipBoard, beltName: string) {
  for (const brand of board.brands) {
    const reign = brand.titles.find((title) => title.beltName === beltName);
    if (reign) return { brand, reign };
  }
  return null;
}

export default function BeltDetailPage() {
  const params = useParams();
  const rawBelt = typeof params.belt === "string" ? params.belt : "";
  const beltName = decodeURIComponent(rawBelt);

  const [state, setState] = useState<BeltPageState>(initialState);

  useEffect(() => {
    if (!beltName) {
      setState({ ...initialState, loading: false, notABelt: true });
      return;
    }

    let cancelled = false;
    setState(initialState);
    void (async () => {
      const [detail, board, reigns] = await Promise.all([
        fetchBeltDetail(beltName),
        fetchChampionshipBoard(),
        fetchBeltReigns(beltName),
      ]);
      if (cancelled) return;
      const found = board ? findOnBoard(board, beltName) : null;
      setState({
        loading: false,
        detail,
        reigns,
        current: found,
        notABelt: board !== null && found === null,
      });
    })();
    return () => {
      cancelled = true;
    };
  }, [beltName]);

  const { loading, detail, reigns, current, notABelt } = state;
  const topHolder = detail?.holders[0] ?? null;
  // 지금 재위 일수 — 역대 재위 표가 오늘(KST)까지 센 값. 표를 못 받으면 숨긴다.
  const currentDays = reigns?.reigns.find((r) => r.isCurrent)?.days ?? null;
  const shownNames = [
    ...new Set([
      ...(current?.reign.champions ?? []),
      ...(detail?.holders.map((h) => h.name) ?? []),
      ...(reigns?.reigns.flatMap((r) => (r.champion ? [r.champion] : [])) ?? []),
    ]),
  ];
  const credited = shownNames.flatMap((name) => {
    const photo = wrestlerPhoto(name);
    return photo ? [{ name, photo }] : [];
  });

  return (
    <DataCenterShell
      title={beltName || "벨트"}
      description={
        current
          ? `${current.brand.label} · ${TIER_LABELS[current.reign.tier]}`
          : "현 챔피언 보드에 올라 있는 벨트의 획득 기록입니다."
      }
    >
      {loading ? (
        <LoadingBlock rows={4} />
      ) : notABelt ? (
        <div className="rounded-xl border border-dashed border-border bg-card/50 px-4 py-8 text-center">
          <p className="text-sm text-foreground">현 챔피언 보드에 없는 벨트입니다.</p>
          <p className="mt-1 text-xs text-muted-foreground">
            폐지됐거나 이름이 바뀐 벨트일 수 있습니다. 바뀐 이름은 벨트 목록에서 옛 이름과 함께
            표시됩니다.
          </p>
          <Link
            href="/data-center/championships"
            className="mt-3 inline-block text-sm text-brand-link underline-offset-4 hover:underline"
          >
            벨트 목록으로
          </Link>
        </div>
      ) : (
        <div className="flex flex-col gap-8">
          <section aria-label="현 챔피언">
            {!current ? (
              <DataUnavailable what="현 챔피언 보드" />
            ) : (
              /* 벨트 사진이 투명 배경 금속이라 어두운 판 위에 세운다(DESIGN §2 구역 예외 — 홈
                 「현재 챔피언」 대표 카드와 같은 이유·같은 방법). */
              <div className="dark overflow-hidden rounded-2xl bg-card text-foreground">
                <div className="grid grid-cols-1 items-center gap-6 p-5 sm:p-8 md:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
                  <div className="flex flex-col items-center gap-4">
                    {beltImage(beltName, "hero") && (
                      // eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진, images.unoptimized 설정
                      <img
                        src={beltImage(beltName, "hero")}
                        alt=""
                        aria-hidden
                        className="h-auto w-full max-w-lg"
                      />
                    )}
                    <BrandMark
                      brand={current.brand.id === "global" ? null : current.brand.id}
                      className="h-8"
                    />
                  </div>
                  <div className="flex flex-col items-center text-center md:items-start md:text-left">
                    {current.reign.champions.length > 0 && (
                      <div className="flex -space-x-4">
                        {current.reign.champions.map((name) => (
                          <WrestlerAvatar
                            key={name}
                            photo={wrestlerPhoto(name)}
                            className="size-28 ring-4 ring-card sm:size-36"
                          />
                        ))}
                      </div>
                    )}
                    <p className="mt-4 text-xs font-semibold tracking-widest text-brand-link">
                      현 챔피언
                    </p>
                    <p className="mt-1 font-sport text-4xl leading-none sm:text-5xl">
                      {current.reign.champions.length === 0 && (
                        <span className="text-muted-foreground">공석</span>
                      )}
                      {current.reign.champions.map((name, index) => (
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
                    </p>
                    {current.reign.teamName && (
                      <p className="mt-1 text-sm text-muted-foreground">{current.reign.teamName}</p>
                    )}
                    {currentDays !== null && (
                      <p className="mt-3 text-4xl font-bold tabular-nums">
                        {currentDays.toLocaleString("ko-KR")}
                        <span className="ml-1 text-base font-medium text-muted-foreground">
                          일째
                        </span>
                      </p>
                    )}
                    <p className="mt-2 text-xs tabular-nums text-muted-foreground">
                      {formatChampionshipDate(current.reign.wonAt)}
                      {current.reign.champions.length === 0 && "부터 공석"}
                      {current.reign.wonEvent && ` · ${current.reign.wonEvent}`}
                    </p>
                  </div>
                </div>
                {/* 벨트 전체 숫자 — 따로 타일 줄을 세우지 않고 히어로 아랫단에 붙인다. */}
                {detail && detail.reigns > 0 && (
                  <dl className="grid grid-cols-3 divide-x divide-border border-t border-border">
                    {[
                      { label: "기록된 획득", value: `${detail.reigns}회` },
                      { label: "기록된 보유자", value: `${detail.holderCount}명` },
                      {
                        label: "최다 보유",
                        value: topHolder ? `${topHolder.name} ${topHolder.reigns}회` : "—",
                      },
                    ].map((cell) => (
                      <div key={cell.label} className="min-w-0 px-5 py-4 sm:px-8">
                        <dt className="text-xs text-muted-foreground">{cell.label}</dt>
                        <dd className="mt-1 truncate text-base font-semibold tabular-nums">
                          {cell.value}
                        </dd>
                      </div>
                    ))}
                  </dl>
                )}
              </div>
            )}
          </section>

          {reigns && (
            <section aria-labelledby="belt-records">
              <SectionHeading id="belt-records" title="기록" className="mb-4" />
              <BeltRecords data={reigns} />
            </section>
          )}

          <section aria-labelledby="reign-history">
            <SectionHeading
              id="reign-history"
              action={
                <span className="text-sm tabular-nums text-muted-foreground">
                  {reigns?.summary
                    ? `위키 기준 ${reigns.summary.reignCount}회 · ${reigns.summary.championCount}명`
                    : undefined}
                </span>
              }
              title="역대 재위"
              className="mb-4"
            />
            {!reigns ? <DataUnavailable what="역대 재위" /> : <BeltReignHistory data={reigns} />}
          </section>

          {!detail ? (
            <DataUnavailable what="획득 기록" />
          ) : (
            <section aria-labelledby="holders">
              <SectionHeading
                id="holders"
                action={
                  <span className="text-sm tabular-nums text-muted-foreground">{`${detail.holderCount}명`}</span>
                }
                title="최다 보유"
                className="mb-4"
              />
              {detail.holders.length === 0 ? (
                <p className="py-8 text-center text-sm text-muted-foreground">
                  획득 이력 카탈로그에 이 벨트의 기록이 아직 없습니다.
                </p>
              ) : (
                <ol className="divide-y divide-border">
                  {detail.holders.map((holder, index) => (
                    <li key={holder.name}>
                      {/* 접어 둔다 — 먼저 답할 질문은 「누가 몇 번」이고 언제인지는 그다음이다. */}
                      <details className="group">
                        <summary className="flex cursor-pointer list-none items-center gap-4 py-3 [&::-webkit-details-marker]:hidden">
                          <span className="font-sport w-6 shrink-0 text-xl leading-none text-muted-foreground">
                            {index + 1}
                          </span>
                          <WrestlerAvatar photo={wrestlerPhoto(holder.name)} className="size-10" />
                          <Link
                            href={`/records/${encodeURIComponent(holder.name)}`}
                            className="min-w-0 flex-1 truncate font-semibold text-foreground underline-offset-4 hover:underline"
                          >
                            {holder.name}
                          </Link>
                          <span className="shrink-0 text-lg font-bold tabular-nums text-foreground">
                            {holder.reigns}
                            <span className="ml-0.5 text-sm font-medium text-muted-foreground">
                              회
                            </span>
                          </span>
                          <ChevronDown
                            aria-hidden
                            className="size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180"
                          />
                        </summary>
                        <ul className="mb-3 ml-20 flex flex-col gap-1">
                          {holder.history.map((reign, reignIndex) => (
                            <li
                              key={`${reign.beltName}-${reign.wonAt}-${reignIndex}`}
                              className="text-xs tabular-nums text-muted-foreground"
                            >
                              {reign.wonAt}
                              {reign.beltName !== detail.beltName && ` (${reign.beltName})`}
                            </li>
                          ))}
                        </ul>
                      </details>
                    </li>
                  ))}
                </ol>
              )}
              <p className="mt-3 text-xs text-muted-foreground">
                획득 이력 카탈로그 기준 · 획득 횟수 순
                {detail.formerNames.length > 0 &&
                  ` · 옛 이름(${detail.formerNames.join(" · ")}) 시절 포함`}
              </p>
            </section>
          )}

          <PhotoCredits items={credited} className="leading-relaxed" />
        </div>
      )}
    </DataCenterShell>
  );
}
