"use client";

import Link from "next/link";
import { PleLogoPlate } from "@/components/wwe-logos";
import { useEffect, useState } from "react";
import { Bar, BarChart, ResponsiveContainer } from "recharts";
import {
  DataCenterShell,
  DataUnavailable,
  LoadingBlock,
  StatTile,
} from "@/components/data-center/data-center-shell";
import {
  CHART_COLORS,
  ChartFrame,
  ChartGrid,
  ChartLegend,
  ChartTooltip,
  ChartXAxis,
  ChartYAxis,
  seriesColor,
} from "@/components/charts/chart-theme";
import { fetchDataCenterAnalytics, type DataCenterAnalytics } from "@/lib/data-center-api";

/**
 * PLE 데이터 (Phase 2 §8).
 *
 * **예측 화면과 역할이 다르다.** `/ple`은 예측하러 가는 곳이고 여기는 대회를
 * 데이터로 보는 곳이다 — 예측 로직은 한 줄도 건드리지 않는다.
 */
export default function DataCenterPlePage() {
  const [analytics, setAnalytics] = useState<DataCenterAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const data = await fetchDataCenterAnalytics();
      if (cancelled) return;
      setAnalytics(data);
      setLoading(false);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const totalMatches = analytics?.events.reduce((sum, e) => sum + e.matches, 0) ?? 0;
  const totalFinished = analytics?.events.reduce((sum, e) => sum + e.finished, 0) ?? 0;
  const chartData =
    analytics?.events.map((event) => ({
      name: event.label,
      타이틀전: event.titleMatches,
      일반: event.matches - event.titleMatches,
    })) ?? [];

  return (
    <DataCenterShell title="대회" description="대회마다 몇 경기, 그중 타이틀전은 몇.">
      {loading ? (
        <LoadingBlock rows={3} />
      ) : !analytics ? (
        <DataUnavailable what="대회 데이터" />
      ) : (
        <div className="flex flex-col gap-6">
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <StatTile value={analytics.events.length} label="Events" />
            <StatTile value={totalMatches} label="Matches" />
            <StatTile value={totalFinished} label="Finished" />
            <StatTile value={analytics.titleMatches} label="Title Matches" tone="gold" />
          </div>

          <ChartFrame
            title="대회별 경기 구성"
            description="타이틀전과 일반 경기를 나눠 쌓았습니다."
            note={`대회 ${analytics.events.length}개 · 경기 ${totalMatches}건 기준입니다.`}
          >
            <div className="min-w-[34rem]">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={chartData} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
                  <ChartGrid />
                  <ChartXAxis
                    dataKey="name"
                    interval={0}
                    angle={-20}
                    textAnchor="end"
                    height={62}
                  />
                  <ChartYAxis allowDecimals={false} />
                  <ChartTooltip unit="경기" />
                  <ChartLegend />
                  {/* 쌓은 칸 사이에 2px 표면 간격을 둔다 (DESIGN.md §16). */}
                  <Bar
                    dataKey="타이틀전"
                    stackId="matches"
                    fill={seriesColor(1)}
                    stroke="var(--card)"
                    strokeWidth={2}
                  />
                  <Bar
                    dataKey="일반"
                    stackId="matches"
                    fill={seriesColor(0)}
                    stroke="var(--card)"
                    strokeWidth={2}
                    radius={[4, 4, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </ChartFrame>

          <section aria-labelledby="event-table">
            <h2
              id="event-table"
              className="mb-4 border-t-2 border-foreground pt-3 font-sport text-2xl leading-none text-foreground sm:text-3xl"
            >
              대회 목록
            </h2>
            {/* 상자 카드 대신 대회 한 줄 — 로고·이름·숫자 셋(2026-12-29 「AI 티」 정리). */}
            <div className="grid grid-cols-[minmax(0,1fr)_repeat(3,3.5rem)] items-end gap-x-3 border-b border-foreground/70 pb-2 text-xs text-muted-foreground sm:grid-cols-[minmax(0,1fr)_repeat(3,4.5rem)]">
              <span>대회</span>
              <span className="text-right">경기</span>
              <span className="text-right">종료</span>
              <span className="text-right">타이틀전</span>
            </div>
            <ul className="divide-y divide-border">
              {analytics.events.map((event) => (
                <li
                  key={event.slug}
                  className="grid grid-cols-[minmax(0,1fr)_repeat(3,3.5rem)] items-center gap-x-3 py-3 sm:grid-cols-[minmax(0,1fr)_repeat(3,4.5rem)]"
                >
                  <Link
                    href={`/data-center/matches?event=${event.slug}`}
                    className="group flex min-w-0 items-center gap-3"
                  >
                    <PleLogoPlate
                      slug={event.slug}
                      className="hidden h-10 w-24 shrink-0 px-2 py-1 sm:flex"
                      imgClassName="h-7"
                    />
                    <span className="min-w-0">
                      <span className="block truncate font-sport text-lg leading-tight text-foreground group-hover:underline">
                        {event.label}
                      </span>
                      <span className="text-xs tabular-nums text-muted-foreground">
                        {event.year}
                        {event.month ? `.${String(event.month).padStart(2, "0")}` : ""}
                      </span>
                    </span>
                  </Link>
                  <span className="text-right text-lg font-bold tabular-nums text-foreground">
                    {event.matches}
                  </span>
                  <span className="text-right text-lg font-bold tabular-nums text-foreground">
                    {event.finished}
                  </span>
                  <span
                    className="text-right text-lg font-bold tabular-nums"
                    style={{ color: CHART_COLORS.user }}
                  >
                    {event.titleMatches}
                  </span>
                </li>
              ))}
            </ul>
          </section>
        </div>
      )}
    </DataCenterShell>
  );
}
