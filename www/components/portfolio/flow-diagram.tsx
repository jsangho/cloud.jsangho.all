import { RotateCcw } from "lucide-react";

import { Emphasis } from "@/components/portfolio/emphasis";
import { cn } from "@/lib/utils";

/**
 * 기술 흐름도 — 가운데로 쌓이는 순서도. 서버 컴포넌트다(상태도 fetch도 없다).
 *
 * **DOM 과 CSS 로 그린다.** 좌표를 손으로 쥐지 않으므로 라이트/다크 토큰이
 * 그대로 먹고, 긴 한글 라벨이 칸을 넘기지 않고, 글자가 선택·검색된다. 화살표만
 * 작은 SVG 를 쓴다.
 *
 * **가운데 정렬이다** (2026-10-08). 전에는 연결말을 왼쪽 열에 따로 두어서 글과
 * 칸이 화면 양 끝에 떨어졌다. 지금은 단계마다 **화살표 → 조건 글 → 칸** 이 한
 * 중심선 위에 선다. 조건은 화살표 위에 붙으니 어느 칸으로 가는 조건인지 한눈에
 * 보인다. 병렬 칸은 같은 줄에 나란히, 빠지는 길은 칸 아래 붉은 막대로 적는다.
 *
 * **색은 둘만 쓴다** (DESIGN.md §2): 모델 칸의 블루, 빠지는 길의 레드.
 * 나머지 종류는 도형과 이름으로 갈린다 — 색각 이상에서도 같은 말이 남는다.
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
  /** 이 단계로 들어오는 화살표 위에 붙는 조건. 첫 단계는 비운다. */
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

      <div className="px-5 py-8 sm:px-6">
        <ol className="mx-auto flex max-w-3xl flex-col items-stretch">
          {flow.steps.map((step, index) => (
            <li key={step.nodes.map((n) => n.label).join("|")} className="flex flex-col">
              {index > 0 && <Connector label={step.edge} />}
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

/** 단계와 단계 사이. 세로선, 조건 글, 화살촉 순서로 가운데 선다. */
function Connector({ label }: { label?: string }) {
  return (
    <div aria-hidden={!label} className="flex flex-col items-center gap-1.5 py-3">
      <span className="h-3 w-px bg-foreground/25" />
      {label && (
        <span className="rounded-full border border-border bg-surface-2 px-3 py-1 text-xs leading-none text-muted-foreground">
          {label}
        </span>
      )}
      <span className="h-3 w-px bg-foreground/25" />
      <svg width="10" height="6" viewBox="0 0 10 6" className="text-foreground/40">
        <path d="M0 0 L5 6 L10 0 Z" fill="currentColor" />
      </svg>
    </div>
  );
}

function StepBlock({ step }: { step: FlowStep }) {
  const isParallel = step.nodes.length > 1;

  return (
    <div className="flex flex-col items-center gap-3">
      {isParallel && step.parallel && (
        <p className="text-xs text-muted-foreground">{step.parallel}</p>
      )}

      <div
        className={cn(
          "flex w-full flex-wrap justify-center gap-3",
          isParallel ? "items-stretch" : "items-start",
        )}
      >
        {step.nodes.map((node) => (
          <NodeCard key={node.label} node={node} wide={isParallel} />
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
        <div className="flex w-full max-w-xl gap-3 rounded-md bg-live/5 py-2.5 pl-3 pr-4">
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
  );
}

function NodeCard({ node, wide }: { node: FlowNode; wide: boolean }) {
  return (
    <div
      className={cn(
        "flex min-w-0 flex-col rounded-xl px-4 py-3",
        KIND_STYLE[node.kind],
        /* 한 칸이면 읽기 좋은 폭으로 가운데, 나란하면 같은 폭을 나눠 쓴다.
           셋까지만 가로로 두는 이유는 넷이 되면 한 칸이 글자 두 자 폭이 된다. */
        wide ? "w-full sm:w-64 sm:flex-1" : "w-full max-w-md",
      )}
    >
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
