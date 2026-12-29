import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

type SectionHeadingProps = {
  id?: string;
  title: ReactNode;
  /** 제목 아래 한 줄 — 기간·분모·출처. */
  note?: ReactNode;
  /** 오른쪽 끝 — 「전체 보기」 같은 링크 하나. */
  action?: ReactNode;
  className?: string;
};

/**
 * 구역 제목 — 홈 하단에서 시작해 모든 화면이 같이 쓴다. **상자 대신 굵은 잉크 선 하나로 구역을 연다** (2026-12-28).
 *
 * 홈 하단 여섯 구역이 모두 같은 둥근 카드(`rounded-2xl border bg-card`)라 위계가 평평했고,
 * 구역마다 작은 회색 머리글 + 제목을 겹쳐 템플릿처럼 읽혔다(slop-audit LAYOUT-05 ·
 * TYPE-02). 경기 프로그램·스포츠 지면이 구역을 여는 방식 — 위에 굵은 선, 그 아래 제목 —
 * 으로 바꾸고 머리글은 없앴다. 상자는 실제 개체(다음 PLE·챗 입력)에만 남긴다.
 */
export function SectionHeading({ id, title, note, action, className }: SectionHeadingProps) {
  return (
    <div
      className={cn(
        "flex flex-wrap items-end justify-between gap-x-4 gap-y-1 border-t-2 border-foreground pt-3",
        className,
      )}
    >
      <div className="min-w-0">
        {/* 2026-12-29 — 디스플레이 서체(영문 Anton · 한글 Pretendard 900)로 바꿨다. */}
        <h2 id={id} className="font-sport text-2xl leading-none text-foreground sm:text-3xl">
          {title}
        </h2>
        {note && <p className="mt-1.5 text-xs text-muted-foreground">{note}</p>}
      </div>
      {action}
    </div>
  );
}
