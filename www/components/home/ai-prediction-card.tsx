"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AiReportDialog } from "@/components/ple/ai-report-dialog";
import { fetchPleEvents } from "@/lib/ple-events-api";
import {
  fetchAiPredictions,
  isBookmakerFallback,
  opponentShare,
  toPercent,
  type AiPrediction,
} from "@/lib/ple-ai-predictions";
import { getPleMatches } from "@/lib/wwe-ple-matches";
import { isPleListed } from "@/lib/wwe-ple";
import { SectionHeading } from "@/components/section-heading";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";

/**
 * 홈 상단 오른쪽의 AI 예측 (KAYFABE 2.0 §2·§5).
 *
 * **상자 없이 잉크 선으로 연다** (2026-12-28) — 홈 하단과 같은 지면 문법이다. 두 선수는
 * 테일 오브 더 테이프처럼 좌우로 마주 서고, 승률은 그 아래 한 줄 막대로 갈린다.
 *
 * **새 데이터를 만들지 않는다.** 이미 있는 `/ple_events/events`로 대회를 고르고
 * `/ple_events/{slug}/ai-predictions`로 그 대회의 예측을 받는다. 근거(에이전트별
 * 판단·출처)는 기존 `AiReportDialog`를 그대로 연다 — 같은 것을 두 벌 만들지 않는다.
 *
 * **예측이 없으면 카드를 지어내지 않는다.** 그 자리에 무엇이 없는지 한 줄로 적고
 * PLE 목록으로 보낸다.
 */
type CardState =
  | { status: "loading" }
  | { status: "empty" }
  | {
      status: "ready";
      slug: string;
      eventLabel: string;
      eventStatus: string;
      matchTitle: string;
      prediction: AiPrediction;
    };

/** 예측을 보여 줄 대회 하나 — 다가오는 대회가 먼저, 없으면 가장 마지막 대회다.
 *
 * **감춘 대회는 후보에서 뺀다.** 예측은 DB에 남아 있으므로 거르지 않으면 목록에
 * 없는 대회가 홈 히어로에 떠오른다.
 */
function pickEventOrder(rows: { slug: string; label: string; status: string }[]) {
  const listed = rows.filter((r) => isPleListed(r.slug));
  const live = listed.filter((r) => r.status === "live");
  const upcoming = listed.filter((r) => r.status === "upcoming");
  const finished = listed.filter((r) => r.status === "finished").reverse();
  return [...live, ...upcoming, ...finished];
}

/** 한 번에 훑을 대회 수. **순서대로 하나씩 물으면** 예측이 없는 대회마다 왕복이 쌓인다. */
const LOOKUP_LIMIT = 6;

export function AiPredictionCard({ className }: { className?: string }) {
  const [state, setState] = useState<CardState>({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const events = await fetchPleEvents();
      const candidates = pickEventOrder(events).slice(0, LOOKUP_LIMIT);
      const results = await Promise.all(candidates.map((e) => fetchAiPredictions(e.slug)));
      if (cancelled) return;

      for (const [index, event] of candidates.entries()) {
        const result = results[index];
        if (result.status !== "ready") continue;

        // 카드 순서대로 보고 **단일전 예측을 먼저** 고른다 — 두 쪽 승률을
        // 나란히 세울 수 있는 것이 다인전보다 이 카드에 맞는다.
        const cards = getPleMatches(event.slug);
        const singles = cards.find((card) => card.format === "singles" && result.byMatch[card.id]);
        const any = singles ?? cards.find((card) => result.byMatch[card.id]);
        if (!any) continue;

        setState({
          status: "ready",
          slug: event.slug,
          eventLabel: event.label,
          eventStatus: event.status,
          matchTitle: any.title,
          prediction: result.byMatch[any.id],
        });
        return;
      }
      setState({ status: "empty" });
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  if (state.status === "loading") {
    // 완성된 모양과 같은 뼈대 — 대회 목록과 예측을 두 번 왕복해서 받으므로 짧지 않다.
    return (
      <section className={className} role="status" aria-label="AI 예측을 불러오는 중">
        <SectionHeading title="AI 예측" note="불러오는 중…" />
        <div className="mt-5 flex animate-pulse flex-col gap-4">
          <div className="grid grid-cols-[1fr_auto_1fr] items-end gap-3">
            <div className="h-14 rounded-lg bg-surface-2" />
            <div className="h-4 w-6 rounded-full bg-surface-2" />
            <div className="h-14 rounded-lg bg-surface-2" />
          </div>
          <div className="h-2 rounded-full bg-surface-2" />
        </div>
      </section>
    );
  }

  if (state.status === "empty") {
    return (
      <section className={className}>
        <SectionHeading title="AI 예측" />
        <p className="mt-4 text-sm text-muted-foreground">
          아직 채점할 AI 예측이 없습니다. 대회가 열리면 여기에 승률과 근거가 섭니다.{" "}
          <Link
            href="/ple"
            className="font-semibold text-brand-link underline-offset-4 hover:underline"
          >
            PLE 목록 보기
          </Link>
        </p>
      </section>
    );
  }

  const { prediction, slug, eventLabel, eventStatus, matchTitle } = state;
  // **지난 대회의 예측이면 그렇게 적는다.** 결과가 이미 나온 경기를 다가올
  // 경기처럼 세우면 그게 곧 거짓말이다.
  const past = eventStatus === "finished";
  const mine = toPercent(prediction.winProbability);
  const other = opponentShare(slug, prediction);
  const fallback = isBookmakerFallback(prediction);
  // 두 선수가 사진으로 마주 선다 — 사진이 없는 쪽(팀 이름 등)은 빈 원으로 자리만 지킨다.
  const pickPhoto = wrestlerPhoto(prediction.pickName);
  const otherPhoto = other ? wrestlerPhoto(other.name) : null;
  const credited = [
    ...(pickPhoto ? [{ name: prediction.pickName, photo: pickPhoto }] : []),
    ...(other && otherPhoto ? [{ name: other.name, photo: otherPhoto }] : []),
  ];

  return (
    <section className={className} aria-labelledby="home-ai-pick-title">
      <SectionHeading
        id="home-ai-pick-title"
        title="AI 예측"
        note={
          <>
            {past && "지난 대회 · "}
            {eventLabel} · {matchTitle}
          </>
        }
        action={
          <span className="text-xs font-semibold text-data">
            {fallback ? "배당 기반" : "멀티 에이전트"}
          </span>
        }
      />

      {other ? (
        <div className="mt-5 grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-end gap-3">
          <div className="min-w-0">
            <WrestlerAvatar
              photo={pickPhoto}
              className="mb-3 size-20 ring-2 ring-data ring-offset-2 ring-offset-card sm:size-24"
            />
            <p className="text-xs font-semibold text-data">AI 픽</p>
            <p className="mt-1 truncate font-sport text-2xl leading-tight text-foreground sm:text-3xl">
              {prediction.pickName}
            </p>
            <p className="mt-1 text-4xl font-bold tabular-nums text-data">{mine}%</p>
          </div>
          <p className="pb-3 font-sport text-lg text-muted-foreground">VS</p>
          <div className="flex min-w-0 flex-col items-end text-right">
            <WrestlerAvatar
              photo={otherPhoto}
              className="mb-3 size-20 opacity-80 grayscale sm:size-24"
            />
            {/* 「AI 픽」 줄과 높이를 맞춘다 — 이름이 같은 선에 서야 마주 본다. */}
            <p aria-hidden className="text-xs">
              &nbsp;
            </p>
            <p className="max-w-full truncate font-sport text-2xl leading-tight text-muted-foreground sm:text-3xl">
              {other.name}
            </p>
            <p className="mt-1 text-4xl font-bold tabular-nums text-muted-foreground">
              {toPercent(other.probability)}%
            </p>
          </div>
        </div>
      ) : (
        <div className="mt-5">
          {pickPhoto && (
            <WrestlerAvatar
              photo={pickPhoto}
              className="mb-3 size-20 ring-2 ring-data ring-offset-2 ring-offset-card sm:size-24"
            />
          )}
          <p className="text-xs font-semibold text-data">AI 픽</p>
          <div className="mt-1 flex items-baseline justify-between gap-3">
            <p className="min-w-0 truncate font-sport text-2xl text-foreground sm:text-3xl">
              {prediction.pickName}
            </p>
            <p className="shrink-0 text-4xl font-bold tabular-nums text-data">{mine}%</p>
          </div>
          <p className="mt-1 text-xs text-muted-foreground">
            여러 명이 붙는 경기라 나머지 승률은 한 사람 몫으로 나누지 않습니다.
          </p>
        </div>
      )}

      {/* 승률 막대 — 왼쪽이 AI 픽. 다인전도 픽 몫만 칠하고 나머지는 비워 둔다. */}
      <div
        className="mt-4 flex h-2 overflow-hidden rounded-full bg-border"
        role="img"
        aria-label={`AI 픽 승률 ${mine}%`}
      >
        <div className="h-full bg-data" style={{ width: `${mine}%` }} />
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
        <p className="text-xs text-muted-foreground">
          확신도 <span className="tabular-nums">{toPercent(prediction.confidence)}%</span>
        </p>
        <AiReportDialog slug={slug} matchTitle={matchTitle} prediction={prediction} />
      </div>
      {credited.length > 0 && <PhotoCredits items={credited} className="mt-3 leading-relaxed" />}
    </section>
  );
}
