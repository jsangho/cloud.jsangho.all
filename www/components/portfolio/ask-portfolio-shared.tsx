import type { CSSProperties } from "react";

/**
 * 포트폴리오 AI 채팅 — 두 파일(`ask-portfolio.tsx`, `ask-portfolio-panel.tsx`)이 함께 쓰는 값.
 *
 * 색은 이 파일의 `ASK_THEME` 한 곳에만 있다. AI 기능 바깥에서는 이 인디고를 쓰지 않는다.
 * 사이트 바탕(`PF_THEME`)과는 별개 축이라 전역 토큰은 건드리지 않는다.
 */

export const ASK_THEME = {
  "--ask-accent": "#4C5BD4",
  "--ask-accent-hover": "#3F4DC2",
  "--ask-accent-soft": "#F2F4FD",
  "--ask-accent-line": "#D5D9F5",
  "--ask-accent-ink": "#2F3A9E",
  "--ask-ink": "#111111",
  "--ask-muted": "#555555",
  "--ask-line": "#ECEAE4",
  "--ask-paper": "#FAFAF8",
} as CSSProperties;

export const PANEL_ID = "ask-portfolio-panel";

export const ASK_GREETING =
  "안녕하세요, 정상호의 포트폴리오 AI입니다. 프로젝트, 기술, 경력에 대해 편하게 물어보세요.";

export const ASK_SUGGESTIONS = [
  "KAYFABE는 어떻게 만들었나요?",
  "장려상 받은 프로젝트를 설명해주세요",
  "주로 쓰는 기술 스택은 무엇인가요?",
] as const;

export const ASK_ERROR_TEXT = "답변을 불러오지 못했어요. 잠시 후 다시 시도해주세요.";

export type AskTurn = { role: "user" | "assistant"; content: string };

type IconProps = { className?: string };

const strokeProps = {
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.8,
  strokeLinecap: "round",
  strokeLinejoin: "round",
} as const;

/** 큰 별 하나 + 작은 별 하나. 이 AI 기능의 아이콘이다. */
export function SparkleIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={className} {...strokeProps}>
      <path d="M10 4.5l1.6 4.4 4.4 1.6-4.4 1.6L10 16.5l-1.6-4.4L4 10.5l4.4-1.6z" />
      <path d="M18 3.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z" />
    </svg>
  );
}

export function SendIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={className} {...strokeProps}>
      <path d="M5 12h14" />
      <path d="M13 6l6 6-6 6" />
    </svg>
  );
}

export function CloseIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={className} {...strokeProps}>
      <path d="M6 6l12 12" />
      <path d="M18 6L6 18" />
    </svg>
  );
}
