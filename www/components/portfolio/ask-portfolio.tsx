"use client";

import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";

/**
 * 포트폴리오에게 묻기 — 화면 오른쪽 아래에 떠 있는 질문 패널.
 * 대화 기록은 이 화면 안에만 둔다 (저장하지 않는다).
 * 답은 `/api/portfolio-chat` 이 포트폴리오 자료만 근거로 만든다.
 */

const PANEL_ID = "ask-portfolio-panel";

const SUGGESTIONS = [
  "백엔드에서 어떤 일을 했나요?",
  "팀 프로젝트에서 맡은 몫은 무엇인가요?",
  "AI 에이전트는 어떻게 설계했나요?",
] as const;

type Turn = { role: "user" | "assistant"; content: string };

type ApiResponse = { reply?: string; error?: string };

export function AskPortfolio() {
  const [isOpen, setIsOpen] = useState(false);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [turns, isLoading, errorMessage]);

  async function ask(question: string) {
    const text = question.trim();
    if (!text || isLoading) return;

    const next: Turn[] = [...turns, { role: "user", content: text }];
    setTurns(next);
    setInput("");
    setErrorMessage(null);
    setIsLoading(true);

    try {
      const res = await fetch("/api/portfolio-chat", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ messages: next }),
      });
      const data = (await res.json().catch(() => null)) as ApiResponse | null;
      if (!res.ok || !data?.reply) {
        setErrorMessage(data?.error ?? "답변을 가져오지 못했습니다. 잠시 후 다시 시도해 주세요.");
        return;
      }
      setTurns((prev) => [...prev, { role: "assistant", content: data.reply ?? "" }]);
    } catch {
      setErrorMessage("네트워크 오류로 답변을 가져오지 못했습니다.");
    } finally {
      setIsLoading(false);
    }
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void ask(input);
  }

  function onPanelKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === "Escape") setIsOpen(false);
  }

  if (!isOpen) {
    return (
      <button
        type="button"
        onClick={() => setIsOpen(true)}
        aria-expanded={false}
        aria-controls={PANEL_ID}
        className="fixed bottom-5 right-5 z-50 rounded-full bg-primary px-6 py-3.5 text-base font-semibold text-primary-foreground transition-opacity hover:opacity-90 sm:bottom-6 sm:right-6"
      >
        포트폴리오에게 묻기
      </button>
    );
  }

  return (
    <div
      id={PANEL_ID}
      role="dialog"
      aria-modal="false"
      aria-labelledby="ask-portfolio-title"
      onKeyDown={onPanelKeyDown}
      className="fixed bottom-5 right-5 z-50 flex h-[min(560px,calc(100dvh-6rem))] w-[min(440px,calc(100vw-2.5rem))] flex-col overflow-hidden rounded-2xl border border-border bg-card sm:bottom-6 sm:right-6"
    >
      <header className="flex items-center justify-between gap-3 border-b border-border px-4 py-3">
        <div className="min-w-0">
          <p id="ask-portfolio-title" className="text-base font-semibold text-foreground">
            포트폴리오에게 묻기
          </p>
          <p className="text-sm text-muted-foreground">이 사이트에 적힌 내용만 근거로 답합니다</p>
        </div>
        <button
          type="button"
          onClick={() => setIsOpen(false)}
          aria-label="닫기"
          className="shrink-0 rounded-md px-2 py-1 text-sm text-muted-foreground transition-colors hover:bg-card-2 hover:text-foreground"
        >
          닫기
        </button>
      </header>

      <div className="flex-1 overflow-y-auto px-4 py-4" aria-live="polite">
        {turns.length === 0 && (
          <div className="flex flex-col gap-3">
            <p className="text-sm text-muted-foreground">
              궁금한 점을 골라 보거나 직접 적어 주세요.
            </p>
            <ul className="flex flex-col gap-2">
              {SUGGESTIONS.map((q) => (
                <li key={q}>
                  <button
                    type="button"
                    onClick={() => void ask(q)}
                    disabled={isLoading}
                    className="w-full rounded-md border border-border px-3 py-2.5 text-left text-base text-foreground transition-colors hover:bg-card-2 disabled:opacity-50"
                  >
                    {q}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}

        <ol className="flex flex-col gap-3">
          {turns.map((turn, i) => (
            <li
              key={`${turn.role}-${i}`}
              className={
                turn.role === "user"
                  ? "ml-auto max-w-[85%] rounded-xl bg-card-2 px-3 py-2 text-base font-semibold text-foreground"
                  : "max-w-[92%] rounded-xl border border-border px-3 py-2 text-base leading-relaxed text-foreground"
              }
            >
              {turn.content}
            </li>
          ))}
          {isLoading && <li className="text-sm text-muted-foreground">답변을 만드는 중입니다…</li>}
        </ol>

        {errorMessage && (
          <p role="alert" className="mt-3 text-sm text-live">
            {errorMessage}
          </p>
        )}
        <div ref={endRef} />
      </div>

      <form onSubmit={onSubmit} className="flex gap-2 border-t border-border p-3">
        <label htmlFor="ask-portfolio-input" className="sr-only">
          포트폴리오에 질문하기
        </label>
        <input
          id="ask-portfolio-input"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          maxLength={500}
          autoFocus
          placeholder="궁금한 점을 적어 주세요"
          className="min-w-0 flex-1 rounded-lg border border-border bg-background px-3 py-2.5 text-base text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
        />
        <button
          type="submit"
          disabled={isLoading || input.trim().length === 0}
          className="rounded-lg bg-primary px-5 py-2.5 text-base font-semibold text-primary-foreground transition-opacity hover:opacity-90 disabled:opacity-40"
        >
          묻기
        </button>
      </form>
    </div>
  );
}
