import { RotateCcw } from "lucide-react";

import { Emphasis } from "@/components/portfolio/emphasis";
import { cn } from "@/lib/utils";

/**
 * 기술 흐름도 — 위에서 아래로 흐르는 단계 도면. 서버 컴포넌트다(상태도 fetch도 없다).
 *
 * **SVG 가 아니라 DOM 이다.** 좌표를 손으로 쥐지 않으므로 라이트/다크 토큰이
 * 그대로 먹고, 긴 한글 라벨이 칸을 넘기지 않고, 글자가 선택·검색된다. 대가는
 * 자유로운 분기선을 못 그리는 것이다 — 그래서 모델이 세로 한 줄이고, 병렬은
 * 한 단계에 칸을 나란히 두는 것으로, 빠지는 길은 단계 아래 붉은 막대로 적는다.
 *
 * **한 단계는 한 띠다** (2026-10-08). 전에는 단계의 연결말이 칸 위에 한 줄을
 * 따로 차지해 단계마다 높이가 두 겹이었다. 지금은 넓은 화면에서 왼쪽 칸(연결말)
 * 과 오른쪽 칸(카드)으로 갈라 **같은 줄에** 둔다. 카드의 열은 모든 단계에서
 * 같은 x 에 서므로 눈이 좌우로 튀지 않는다. 좁은 화면에서는 연결말이 카드 위로
 * 올라가 한 열로 쌓인다.
 *
 * **레일은 하나다.** 왼쪽 세로선과 점이 순서를 말하고, 마지막 단계에서 선을 끊는다.
 * 번호는 달지 않는다 — 레일이 이미 순서를 말한다.
 *
 * **종류는 색이 아니라 모양으로 먼저 갈린다.** 색은 둘만 쓴다 (DESIGN.md §2):
 * 모델 칸의 블루, 빠지는 길의 레드. 나머지 종류는 중립 표면 위의 도형과 이름으로
 * 읽힌다 — 색각 이상에서도 같은 말이 남는다.
 */

/** 칸의 종류. 색이 아니라 **도형과 이름**으로 갈린다. */
export type FlowNodeKind = "code" | "model" | "store" | "external" | "gate" | "output";

const KIND_LABEL: Record<FlowNodeKind, string> = {
  code: "코드",
  model: "모델",
  store: "저장",
  external: "외부",
  gate: "관문",
  output: "산출",
};

/** 종류마다 다른 도형. 흐름도 관례를 따른다 — 관문은 마름모, 저장소는 원통. */
const KIND_MARK: Record<FlowNodeKind, string> = {
  code: "size-2 rounded-[2px] border border-muted-foreground",
  model: "size-2 rounded-full bg-data",
  store: "h-2.5 w-2 rounded-[2px] border-x border-muted-foreground bg-muted-foreground/30",
  external: "size-2 rounded-full border border-dashed border-muted-foreground",
  gate: "size-1.5 rotate-45 bg-foreground",
  output: "size-2 rounded-[1px] bg-foreground",
};

/** 카드 표면. 모델 칸만 블루 틴트, 외부는 점선 테두리로 "밖에서 온다"를 말한다. */
const KIND_STYLE: Record<FlowNodeKind, string> = {
  code: "bg-card ring-1 ring-border",
  model: "bg-data/10 ring-1 ring-data/35",
  store: "bg-surface-2",
  external: "border border-dashed border-border",
  gate: "bg-card ring-1 ring-foreground/20",
  output: "bg-card ring-1 ring-border",
};

export type FlowNode = {
  label: string;
  kind: FlowNodeKind;
  /** 이 칸이 실제로 하는 일. 한 줄에 하나. */
  detail?: readonly string[];
  /** 실측값·근거. **실제로 재 본 값만 적는다.** */
  measured?: string;
};

export type FlowStep = {
  nodes: readonly FlowNode[];
  /** 칸이 둘 이상일 때 왜 나란한지 — "동시 호출" · "둘 중 하나". */
  parallel?: string;
  /** 이 단계로 들어오는 화살표에 붙는 말. 첫 단계는 비운다. */
  edge?: string;
  /** 여기서 빠져나가는 길 — 반려·보류·폴백. 레드는 이 자리에만 선다. */
  exit?: { label: string; detail: string };
  /** 되돌아가는 루프. 상한을 함께 적는다. */
  loop?: string;
};

export type Flow = {
  /** 도면 번호 — "01". 본문에서 "도 01" 로 가리킬 수 있게 둔다. */
  no: string;
  title: string;
  /** 한 줄 요약. 도면을 안 보고도 무슨 흐름인지 알 수 있게. */
  summary: string;
  steps: readonly FlowStep[];
  /** 도면 아래 각주 — 실측 환경, 감수한 트레이드오프, 안 하기로 한 것. */
  notes?: readonly string[];
};

export function FlowDiagram({ flow }: { flow: Flow }) {
  return (
    <figure
      id={flowAnchorId(flow.no)}
      className="scroll-mt-4 overflow-hidden rounded-2xl bg-card ring-1 ring-border"
    >
      <figcaption className="flex flex-col gap-1 border-b border-border bg-surface-2 px-5 py-4 sm:px-6">
        <p className="font-sport text-sm tabular-nums text-muted-foreground">도 {flow.no}</p>
        <h3 className="text-lg font-bold text-foreground">{flow.title}</h3>
        <p className="max-w-3xl text-sm leading-relaxed text-muted-foreground">{flow.summary}</p>
      </figcaption>

      <div className="px-5 py-6 sm:px-6">
        {/* 레일은 `<li>` 의 왼쪽 테두리다. 마지막 단계만 선을 끊어 흐름이
            거기서 끝났음을 말한다 — 선이 허공으로 더 내려가지 않는다. */}
        <ol className="flex flex-col">
          {flow.steps.map((step) => (
            <li
              key={step.nodes.map((n) => n.label).join("|")}
              className="relative border-l border-border pb-6 pl-6 last:border-transparent last:pb-0 sm:pl-8"
            >
              <span
                aria-hidden
                className="absolute -left-[4px] top-2 size-[7px] rounded-full bg-foreground/40"
              />
              <StepBlock step={step} />
            </li>
          ))}
        </ol>
      </div>

      {flow.notes && flow.notes.length > 0 && (
        <ul className="flex flex-col gap-1.5 border-t border-border bg-surface-2 px-5 py-4 text-xs leading-relaxed text-muted-foreground sm:px-6">
          {flow.notes.map((note) => (
            <li key={note} className="flex gap-1.5">
              <span aria-hidden>※</span>
              <span>
                <Emphasis text={note} />
              </span>
            </li>
          ))}
        </ul>
      )}
    </figure>
  );
}

/** 섹션 머리의 도면 목차가 가리키는 앵커. 도면과 목차가 같은 함수를 쓴다. */
export function flowAnchorId(no: string): string {
  return `flow-${no}`;
}

function StepBlock({ step }: { step: FlowStep }) {
  const isParallel = step.nodes.length > 1;
  /* 연결말과 병렬 사유는 같은 자리에 선다. 데이터에 `edge: ""` 가 섞여 있어
     빈 문자열은 그냥 떨어져 나간다. */
  const lead = step.edge || (isParallel ? step.parallel : undefined);

  return (
    <div className="grid gap-3 sm:grid-cols-[11rem_minmax(0,1fr)] sm:gap-6">
      <p className="text-xs leading-5 text-muted-foreground sm:pt-2 sm:text-right">{lead}</p>

      <div className="flex min-w-0 flex-col gap-3">
        <div
          className={cn(
            "grid gap-3",
            /* 병렬 칸은 폭을 나눠 쓰고, 모바일에서는 세로로 쌓인다. 셋까지만
               가로로 두는 이유는 넷이 되면 한 칸이 글자 두 자 폭이 된다. */
            isParallel && step.nodes.length === 2 && "sm:grid-cols-2",
            isParallel && step.nodes.length >= 3 && "sm:grid-cols-3",
          )}
        >
          {step.nodes.map((node) => (
            <NodeCard key={node.label} node={node} />
          ))}
        </div>

        {step.loop && (
          <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <RotateCcw aria-hidden className="size-3.5 shrink-0" />
            {step.loop}
          </p>
        )}

        {/* 빠져나가는 길. 카드가 아니라 **주석처럼** 읽혀야 한다 — 같은 모양의
            칸이면 다음 단계로 이어지는 칸처럼 보이고, 그러면 반려가 흐름의 일부가
            된다. 그래서 테두리 없이 붉은 막대와 붉은 글자만 남겼다. */}
        {step.exit && (
          <div className="flex gap-3 rounded-md bg-live/5 py-2 pl-3 pr-3">
            <span aria-hidden className="w-0.5 shrink-0 self-stretch rounded-full bg-live" />
            <div className="min-w-0">
              <p className="text-xs font-semibold text-live">{step.exit.label}</p>
              <p className="mt-0.5 text-xs leading-relaxed text-muted-foreground">
                {step.exit.detail}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function NodeCard({ node }: { node: FlowNode }) {
  return (
    <div className={cn("flex min-w-0 flex-col rounded-xl px-3.5 py-3", KIND_STYLE[node.kind])}>
      <div className="flex items-center gap-2">
        <span aria-hidden className={cn("shrink-0", KIND_MARK[node.kind])} />
        <span
          className={cn(
            "text-[0.6875rem] font-medium",
            node.kind === "model" ? "text-data" : "text-muted-foreground",
          )}
        >
          {KIND_LABEL[node.kind]}
        </span>
      </div>

      <p className="mt-1.5 text-sm font-semibold leading-snug text-foreground">{node.label}</p>

      {node.detail && node.detail.length > 0 && (
        <ul className="mt-1.5 flex flex-col gap-0.5 text-xs leading-relaxed text-muted-foreground">
          {node.detail.map((line) => (
            <li key={line}>
              <Emphasis text={line} />
            </li>
          ))}
        </ul>
      )}

      {node.measured && (
        <p className="mt-auto border-t border-border/70 pt-2 text-xs tabular-nums text-muted-foreground">
          {node.measured}
        </p>
      )}
    </div>
  );
}

/**
 * 칸 종류 범례. **도면마다 반복하지 않는다** — 페이지에 한 번 세워 두고,
 * 도면이 여럿이면 그 위에 한 번만 둔다.
 */
export function FlowLegend() {
  const items: readonly FlowNodeKind[] = ["code", "model", "store", "external", "gate", "output"];
  const WHAT: Record<FlowNodeKind, string> = {
    code: "결정론 코드 — 같은 입력이면 같은 출력",
    model: "언어·비전 모델",
    store: "저장소",
    external: "외부 서비스·공개 소스",
    gate: "관문 — 통과 못 하면 빠진다",
    output: "사람이 보는 산출물",
  };

  return (
    // 줄바꿈에 맡기면 여섯 항목의 왼쪽 끝이 전부 어긋난다 — 격자로 고정한다.
    <dl className="grid gap-x-6 gap-y-3 text-xs sm:grid-cols-2 lg:grid-cols-3">
      {items.map((kind) => (
        <div key={kind} className="flex items-center gap-2.5">
          <dt className="flex shrink-0 items-center justify-center" aria-label={KIND_LABEL[kind]}>
            <span aria-hidden className={KIND_MARK[kind]} />
          </dt>
          <dd className="leading-5 text-muted-foreground">
            <span
              className={cn(
                "mr-1.5 font-medium",
                kind === "model" ? "text-data" : "text-foreground",
              )}
            >
              {KIND_LABEL[kind]}
            </span>
            {WHAT[kind]}
          </dd>
        </div>
      ))}
    </dl>
  );
}
