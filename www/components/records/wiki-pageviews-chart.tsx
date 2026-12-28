"use client";

import { useEffect, useState } from "react";
import { Line, LineChart, ResponsiveContainer } from "recharts";
import {
  ChartFrame,
  ChartGrid,
  ChartTooltip,
  ChartXAxis,
  ChartYAxis,
} from "@/components/charts/chart-theme";
import { fetchWrestlerPageviews, type WrestlerPageviews } from "@/lib/data-center-api";

/**
 * 선수 상세의 위키백과 관심도 (2026-12-28).
 *
 * **데이터 색(블루) 한 계열**이다 — 주목도는 성취가 아니라 관측값이다.
 *
 * 빈 날은 0이 아니라 **끊긴 선**으로 그린다. 서버는 값이 있는 날만 주고, 여기서 창의
 * 모든 날을 펼쳐 빈 날을 `null`로 채운다 — 0으로 채우면 "아무도 안 봤다"로 읽힌다.
 *
 * 기록이 없는 선수(위키 문서를 못 찾았거나 수집 전)는 **절 전체를 그리지 않는다.**
 */
type ChartRow = { label: string; 조회수: number | null };

const DAY_MS = 24 * 60 * 60 * 1000;

/** ISO 날짜 → UTC 자정 ms. 날짜 산수를 로컬 시간대에 맡기지 않는다. */
function isoToUtc(iso: string): number {
  const [y, m, d] = iso.split("-").map(Number);
  return Date.UTC(y, m - 1, d);
}

function toRows(data: WrestlerPageviews): ChartRow[] {
  const byDay = new Map(data.points.map((p) => [p.day, p.views]));
  const rows: ChartRow[] = [];
  // 첫 값이 있는 날부터 — 수집 시작 전 날짜까지 빈칸으로 늘어놓지 않는다.
  const first = data.points[0]?.day ?? data.start;
  for (let t = isoToUtc(first); t <= isoToUtc(data.end); t += DAY_MS) {
    const iso = new Date(t).toISOString().slice(0, 10);
    rows.push({
      label: `${Number(iso.slice(5, 7))}.${Number(iso.slice(8, 10))}`,
      조회수: byDay.get(iso) ?? null,
    });
  }
  return rows;
}

type PageviewsState =
  | { status: "loading" }
  | { status: "none" }
  | { status: "ok"; data: WrestlerPageviews };

export function WikiPageviewsChart({ name }: { name: string }) {
  const [state, setState] = useState<PageviewsState>({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    setState({ status: "loading" });
    void fetchWrestlerPageviews(name).then((data) => {
      if (cancelled) return;
      setState(data && data.points.length > 0 ? { status: "ok", data } : { status: "none" });
    });
    return () => {
      cancelled = true;
    };
  }, [name]);

  if (state.status !== "ok") return null;
  const { data } = state;
  const rows = toRows(data);

  return (
    <ChartFrame
      title="위키백과 관심도"
      description="영문 위키백과 선수 문서의 하루 조회수입니다."
      note={`${data.end.replaceAll("-", ".")}까지 (UTC 기준 하루) · 값이 없는 날은 선을 끊습니다.`}
    >
      <div className="mb-3 flex items-baseline gap-2">
        <span className="text-2xl font-bold tabular-nums text-data">
          {data.weekTotal.toLocaleString("ko-KR")}
        </span>
        <span className="text-xs text-muted-foreground">
          최근 7일 조회수
          {data.weekDays < 7 && ` (값이 있는 ${data.weekDays}일 합계)`}
        </span>
      </div>
      <div className="min-w-[20rem]">
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
            <ChartGrid />
            <ChartXAxis dataKey="label" interval="preserveStartEnd" minTickGap={24} />
            <ChartYAxis
              width={44}
              allowDecimals={false}
              tickFormatter={(value: number) => value.toLocaleString("ko-KR")}
            />
            <ChartTooltip unit="회" />
            <Line
              type="monotone"
              dataKey="조회수"
              stroke="var(--chart-1)"
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
              connectNulls={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </ChartFrame>
  );
}
