import Link from "next/link";
import type { BeltReigns, TitleReignRow } from "@/lib/data-center-api";
import { WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";

/**
 * 벨트 하나의 기록 (2026-12-29 사용자 — 「역대 챔피언이나 여러 가지 기록」).
 *
 * **새 데이터를 만들지 않는다.** 이미 받아 둔 역대 재위 표(위키 이력 문서)에서 센다. 일수를
 * 모르는 재위는 일수 비교에서 빼고, 그 수를 분모와 함께 밝힌다(DESIGN §14). 지금 재위는
 * 아직 끝나지 않았으므로 최단·평균에 넣지 않는다 — 넣으면 오늘 날짜에 따라 값이 흔들린다.
 */
type Ranked = { reign: TitleReignRow; days: number };

function formatDays(days: number): string {
  return `${days.toLocaleString("ko-KR")}일`;
}

function formatWonOn(wonOn: string | null): string {
  return wonOn ? wonOn.replaceAll("-", ".") : "날짜 미상";
}

function ChampionLink({ name }: { name: string }) {
  return (
    <Link
      href={`/records/${encodeURIComponent(name)}`}
      className="font-semibold text-foreground underline-offset-4 hover:text-brand-link hover:underline"
    >
      {name}
    </Link>
  );
}

/** 기록 한 칸 — 그림(선수 사진)·숫자·설명. 숫자가 주인공이다(DESIGN §1). */
function RecordCell({
  label,
  name,
  value,
  note,
}: {
  label: string;
  name: string | null;
  value: string;
  note?: string | null;
}) {
  return (
    <div className="flex items-center gap-3 border-b border-border py-3">
      {name && <WrestlerAvatar photo={wrestlerPhoto(name)} className="size-12" />}
      <div className="min-w-0 flex-1">
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="mt-0.5 text-lg font-bold tabular-nums text-foreground">{value}</p>
        <p className="truncate text-xs text-muted-foreground">
          {name && <ChampionLink name={name} />}
          {name && note && " · "}
          {note}
        </p>
      </div>
    </div>
  );
}

export function BeltRecords({ data }: { data: BeltReigns }) {
  const champions = data.reigns.filter((r) => !r.isVacancy && r.champion);
  if (champions.length === 0) return null;

  const finished: Ranked[] = champions
    .filter((r) => !r.isCurrent && r.days !== null)
    .map((reign) => ({ reign, days: reign.days ?? 0 }));
  const dated: Ranked[] = champions
    .filter((r) => r.days !== null)
    .map((reign) => ({ reign, days: reign.days ?? 0 }));

  const longest = [...dated].sort((a, b) => b.days - a.days).slice(0, 5);
  const shortest = [...finished].sort((a, b) => a.days - b.days)[0] ?? null;
  const average =
    finished.length > 0
      ? Math.round(finished.reduce((sum, r) => sum + r.days, 0) / finished.length)
      : null;
  const first = champions[0];
  const vacancies = data.reigns.filter((r) => r.isVacancy).length;

  // 벨트가 가장 자주 주인을 바꾼 대회 — 대회 이름의 「Night 1」 같은 꼬리는 떼고 센다.
  const byEvent = new Map<string, number>();
  for (const r of champions) {
    if (!r.event) continue;
    const key = r.event.replace(/\s+Night\s+\d+$/i, "");
    byEvent.set(key, (byEvent.get(key) ?? 0) + 1);
  }
  const topEvent = [...byEvent.entries()].sort((a, b) => b[1] - a[1])[0] ?? null;

  return (
    <div className="grid grid-cols-1 gap-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
      <div>
        <h3 className="border-b border-foreground/70 pb-2 text-sm font-semibold text-foreground">
          최장 재위
        </h3>
        <ol>
          {longest.map(({ reign, days }, index) => (
            <li
              key={reign.order}
              className="flex items-center gap-3 border-b border-border py-2.5 last:border-b-0"
            >
              <span className="w-5 shrink-0 text-sm font-bold tabular-nums text-muted-foreground">
                {index + 1}
              </span>
              <WrestlerAvatar photo={wrestlerPhoto(reign.champion ?? "")} className="size-10" />
              <span className="min-w-0 flex-1">
                <ChampionLink name={reign.champion ?? ""} />
                <span className="block truncate text-xs text-muted-foreground">
                  {formatWonOn(reign.wonOn)}
                  {reign.event && ` · ${reign.event}`}
                </span>
              </span>
              <span className="shrink-0 text-right text-sm font-bold tabular-nums text-foreground">
                {reign.isCurrent && (
                  <span className="mr-1.5 text-xs font-medium text-brand-link">진행 중</span>
                )}
                {formatDays(days)}
              </span>
            </li>
          ))}
        </ol>
        <p className="mt-2 text-xs text-muted-foreground">
          일수를 아는 재위 {dated.length}회 / 전체 {champions.length}회 중 · 진행 중인 재위는
          오늘까지 센 값
        </p>
      </div>

      <div>
        <h3 className="border-b border-foreground/70 pb-2 text-sm font-semibold text-foreground">
          그 밖의 기록
        </h3>
        <RecordCell
          label="초대 챔피언"
          name={first.champion}
          value={formatWonOn(first.wonOn)}
          note={first.event}
        />
        {shortest && (
          <RecordCell
            label="최단 재위"
            name={shortest.reign.champion}
            value={formatDays(shortest.days)}
            note={shortest.reign.event}
          />
        )}
        {average !== null && (
          <RecordCell
            label="평균 재위"
            name={null}
            value={formatDays(average)}
            note={`끝난 재위 ${finished.length}회 평균`}
          />
        )}
        {topEvent && topEvent[1] > 1 && (
          <RecordCell
            label="주인이 가장 많이 바뀐 대회"
            name={null}
            value={`${topEvent[1]}회`}
            note={topEvent[0]}
          />
        )}
        <RecordCell
          label="공석"
          name={null}
          value={`${vacancies}회`}
          note={vacancies > 0 ? "부상·박탈 등으로 벨트가 비었던 횟수" : "한 번도 비지 않았다"}
        />
      </div>
    </div>
  );
}
