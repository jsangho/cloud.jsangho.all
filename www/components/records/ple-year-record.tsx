import type { PleCareerRecord, PleYearRecord } from "@/lib/data-center-api";
import { SectionHeading } from "@/components/section-heading";

/**
 * 선수 상세의 역대 PLE 연도별 전적 (2026-12-30).
 *
 * 위키백과 대회 결과표에서 센 값이다. **최근 해가 위**다 — 지금 선수를 보러 온 사람이
 * 먼저 읽는 것은 올해다. PLE에 나오지 않은 해는 행이 없다(0승 0패를 만들지 않는다).
 *
 * 승률 막대는 **승률 한 값만** 그린다. 경기 수가 적은 해(1~2경기)의 100%가 막대로
 * 부풀어 보이지 않게, 옆에 경기 수를 함께 적는다.
 */
function rate(r: PleYearRecord): string {
  return r.winRate === null ? "—" : `${Math.round(r.winRate * 100)}%`;
}

export function PleYearRecordTable({ record }: { record: PleCareerRecord }) {
  const years = [...record.years].reverse();
  const { total } = record;
  const hasDraws = record.years.some((y) => y.draws > 0);

  return (
    <section aria-label="연도별 PLE 전적">
      <SectionHeading
        title="연도별 PLE 전적"
        action={
          <span className="text-sm tabular-nums text-muted-foreground">
            {record.years[0].year}–{record.years[record.years.length - 1].year}
          </span>
        }
        className="mb-4"
      />
      <div className="overflow-x-auto">
        <table className="w-full min-w-[22rem] text-sm tabular-nums">
          <thead>
            <tr className="border-b border-border text-xs text-muted-foreground">
              <th className="py-2 pr-4 text-left font-medium">연도</th>
              <th className="py-2 pr-4 text-right font-medium">승</th>
              <th className="py-2 pr-4 text-right font-medium">패</th>
              {hasDraws && <th className="py-2 pr-4 text-right font-medium">무·무효</th>}
              <th className="py-2 pr-4 text-right font-medium">경기</th>
              <th className="w-1/3 py-2 text-left font-medium">승률</th>
            </tr>
          </thead>
          <tbody>
            {years.map((y) => {
              const matches = y.wins + y.losses + y.draws;
              return (
                <tr key={y.year} className="border-b border-border/60">
                  <td className="py-2 pr-4 font-semibold text-foreground">{y.year}</td>
                  <td className="py-2 pr-4 text-right text-foreground">{y.wins}</td>
                  <td className="py-2 pr-4 text-right text-muted-foreground">{y.losses}</td>
                  {hasDraws && (
                    <td className="py-2 pr-4 text-right text-muted-foreground">{y.draws}</td>
                  )}
                  <td className="py-2 pr-4 text-right text-muted-foreground">{matches}</td>
                  <td className="py-2">
                    <span className="flex items-center gap-2">
                      <span className="h-1.5 w-full max-w-40 overflow-hidden rounded-full bg-surface-2">
                        <span
                          className="block h-full rounded-full bg-data-400"
                          style={{ width: `${(y.winRate ?? 0) * 100}%` }}
                        />
                      </span>
                      <span className="w-10 text-right font-semibold text-foreground">
                        {rate(y)}
                      </span>
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
          <tfoot>
            <tr className="font-semibold text-foreground">
              <td className="py-2 pr-4">통산</td>
              <td className="py-2 pr-4 text-right">{total.wins}</td>
              <td className="py-2 pr-4 text-right">{total.losses}</td>
              {hasDraws && <td className="py-2 pr-4 text-right">{total.draws}</td>}
              <td className="py-2 pr-4 text-right">{total.wins + total.losses + total.draws}</td>
              <td className="py-2">{rate(total)}</td>
            </tr>
          </tfoot>
        </table>
      </div>
      <p className="mt-2 text-xs text-muted-foreground">
        영문 위키백과 대회 결과표 기준 · 다크 매치와 로열럼블·배틀로열(진 사람이 표에 다 적히지 않는
        경기)은 세지 않습니다 · 무승부·무효는 승률에서 뺍니다.
      </p>
    </section>
  );
}
