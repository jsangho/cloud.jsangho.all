"use client";

import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import {
  ASK_GREETING,
  ASK_SUGGESTIONS,
  CloseIcon,
  PANEL_ID,
  SendIcon,
  SparkleIcon,
  type AskTurn,
} from "./ask-portfolio-shared";

type AskPortfolioPanelProps = {
  turns: readonly AskTurn[];
  isLoading: boolean;
  errorText: string | null;
  onSend: (question: string) => void;
  onClose: () => void;
};

type BubbleProps = {
  role: AskTurn["role"];
  muted?: boolean;
  children: string;
};

const BUBBLE_BASE =
  "max-w-[85%] px-3.5 py-2.5 text-[14px] leading-[1.55] whitespace-pre-wrap break-keep";

function Bubble({ role, muted = false, children }: BubbleProps) {
  if (role === "user") {
    return (
      <p
        className={`${BUBBLE_BASE} ml-auto rounded-[16px_4px_16px_16px] bg-[var(--ask-accent)] text-white`}
      >
        {children}
      </p>
    );
  }
  return (
    <p
      className={`${BUBBLE_BASE} self-start rounded-[4px_16px_16px_16px] border border-[var(--ask-line)] bg-white ${
        muted ? "text-[var(--ask-muted)]" : "text-[var(--ask-ink)]"
      }`}
    >
      {children}
    </p>
  );
}

const CHIP_CLASS =
  "min-h-11 rounded-[12px] border border-[var(--ask-accent-line)] bg-[var(--ask-accent-soft)] px-3 py-2.5 text-left text-[13px] text-[var(--ask-accent-ink)] motion-safe:transition-colors hover:bg-[var(--ask-accent-line)] disabled:opacity-40 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ask-accent)]";

export function AskPortfolioPanel({
  turns,
  isLoading,
  errorText,
  onSend,
  onClose,
}: AskPortfolioPanelProps) {
  const [draft, setDraft] = useState("");
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    endRef.current?.scrollIntoView({ block: "end", behavior: reduce ? "auto" : "smooth" });
  }, [turns, isLoading, errorText]);

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || isLoading) return;
    setDraft("");
    onSend(text);
  }

  function onPanelKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === "Escape") onClose();
  }

  return (
    <div
      id={PANEL_ID}
      role="dialog"
      aria-modal="false"
      aria-labelledby="ask-portfolio-title"
      onKeyDown={onPanelKeyDown}
      className="fixed right-8 bottom-[calc(116px_+_var(--ask-lift))] z-50 flex h-[min(560px,calc(100vh_-_160px))] w-[380px] flex-col overflow-hidden rounded-[20px] bg-white shadow-[0_16px_48px_rgba(17,17,17,0.22)] max-[640px]:right-4 max-[640px]:bottom-[calc(84px_+_var(--ask-lift))] max-[640px]:h-[calc(100vh_-_120px)] max-[640px]:w-[calc(100vw_-_32px)]"
    >
      <header className="flex items-center gap-3 bg-[var(--ask-accent)] px-4 py-4 text-white">
        <span className="grid size-9 shrink-0 place-items-center rounded-full bg-white text-[var(--ask-accent)]">
          <SparkleIcon className="size-5" />
        </span>
        <div className="min-w-0 flex-1">
          <p id="ask-portfolio-title" className="text-[16px] font-bold">
            포트폴리오 AI
          </p>
          <p className="text-[12px] opacity-85">프로젝트 · 기술스택 · 경력 무엇이든</p>
        </div>
        <button
          type="button"
          onClick={onClose}
          aria-label="채팅 닫기"
          className="grid size-11 shrink-0 place-items-center rounded-full bg-white/20 text-white motion-safe:transition-colors hover:bg-white/30 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white"
        >
          <CloseIcon className="size-4" />
        </button>
      </header>

      <div className="flex-1 overflow-y-auto bg-[var(--ask-paper)] p-4" aria-live="polite">
        <ol className="flex flex-col gap-3">
          <li className="flex flex-col">
            <Bubble role="assistant">{ASK_GREETING}</Bubble>
          </li>
          {turns.map((turn, i) => (
            <li key={`${turn.role}-${i}`} className="flex flex-col">
              <Bubble role={turn.role}>{turn.content}</Bubble>
            </li>
          ))}
          {isLoading && (
            <li className="flex flex-col">
              <Bubble role="assistant" muted>
                답변 작성 중…
              </Bubble>
            </li>
          )}
          {errorText && !isLoading && (
            <li className="flex flex-col">
              <Bubble role="assistant" muted>
                {errorText}
              </Bubble>
            </li>
          )}
        </ol>

        {turns.length === 0 && (
          <ul className="mt-4 flex flex-col gap-2">
            {ASK_SUGGESTIONS.map((q) => (
              <li key={q}>
                <button
                  type="button"
                  onClick={() => onSend(q)}
                  disabled={isLoading}
                  className={`${CHIP_CLASS} w-full`}
                >
                  {q}
                </button>
              </li>
            ))}
          </ul>
        )}
        <div ref={endRef} />
      </div>

      <form
        onSubmit={onSubmit}
        className="flex gap-2 border-t border-[var(--ask-line)] bg-white p-3"
      >
        <label htmlFor="ask-portfolio-input" className="sr-only">
          질문 입력
        </label>
        <input
          id="ask-portfolio-input"
          type="text"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          maxLength={500}
          autoFocus
          placeholder="궁금한 걸 입력하세요"
          className="h-11 min-w-0 flex-1 rounded-xl border border-[var(--ask-line)] bg-white px-3.5 text-[14px] text-[var(--ask-ink)] placeholder:text-[var(--ask-muted)] outline-none motion-safe:transition-colors focus:border-[var(--ask-accent)]"
        />
        <button
          type="submit"
          aria-label="보내기"
          disabled={isLoading || draft.trim().length === 0}
          className="grid size-11 shrink-0 place-items-center rounded-xl bg-[var(--ask-accent)] text-white motion-safe:transition-colors hover:bg-[var(--ask-accent-hover)] disabled:opacity-40 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ask-accent)]"
        >
          <SendIcon className="size-5" />
        </button>
      </form>
    </div>
  );
}
