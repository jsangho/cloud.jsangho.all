"use client";

import { useEffect, useState, type CSSProperties } from "react";
import { AskPortfolioPanel } from "./ask-portfolio-panel";
import {
  ASK_ERROR_TEXT,
  ASK_SUGGESTIONS,
  ASK_THEME,
  CloseIcon,
  PANEL_ID,
  SparkleIcon,
  type AskTurn,
} from "./ask-portfolio-shared";

/**
 * 포트폴리오 AI 채팅 — 우측 하단 플로팅 버튼, 질문 예시 말풍선, 채팅창.
 *
 * - 요청·응답은 기존 방식 그대로다: `POST /api/portfolio-chat` 에 `{ messages }` 를 보내고
 *   `{ reply }` 또는 `{ error }` 를 JSON으로 받는다. 응답은 스트리밍이 아니라 한 번에 온다.
 * - 대화 기록은 이 화면 안에만 둔다 (저장하지 않는다). 서버 오류 문구가 오면 그대로 보여 준다.
 * - 푸터가 보이면 버튼과 창을 푸터 위로 올린다 (`--ask-lift`).
 * - 말풍선 닫기·칩 클릭·버튼 클릭 중 하나라도 하면 sessionStorage에 기록해 같은 세션에서는 다시 띄우지 않는다.
 */

const TEASER_KEY = "ask-portfolio-teaser-dismissed";
const TEASER_DELAY_MS = 3000;
const FOOTER_GAP_PX = 32;

type ApiResponse = { reply?: string; error?: string };

function readDismissed(): boolean {
  try {
    return window.sessionStorage.getItem(TEASER_KEY) === "1";
  } catch {
    return false;
  }
}

function writeDismissed(): void {
  try {
    window.sessionStorage.setItem(TEASER_KEY, "1");
  } catch {
    // 저장소가 막혀 있어도 기능은 그대로 둔다. 말풍선이 다시 뜰 뿐이다.
  }
}

const CHIP_CLASS =
  "min-h-11 w-full rounded-[12px] border border-[var(--ask-accent-line)] bg-[var(--ask-accent-soft)] px-3 py-2.5 text-left text-[13px] text-[var(--ask-accent-ink)] motion-safe:transition-colors hover:bg-[var(--ask-accent-line)] disabled:opacity-40 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ask-accent)]";

export function AskPortfolio() {
  const [isOpen, setIsOpen] = useState(false);
  const [turns, setTurns] = useState<AskTurn[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [errorText, setErrorText] = useState<string | null>(null);
  const [teaserVisible, setTeaserVisible] = useState(false);
  const [lift, setLift] = useState(0);

  // 3초 뒤 질문 예시 말풍선. 이미 닫았던 세션이면 띄우지 않는다.
  useEffect(() => {
    if (readDismissed()) return;
    const timer = window.setTimeout(() => setTeaserVisible(true), TEASER_DELAY_MS);
    return () => window.clearTimeout(timer);
  }, []);

  // 푸터가 화면에 걸리면 그만큼 위로 올린다. 푸터가 완전히 보이면 푸터 높이 + 여유.
  useEffect(() => {
    const footer = document.getElementById("site-footer");
    if (!footer) return;

    let inView = false;
    const measure = () => {
      if (!inView) {
        setLift(0);
        return;
      }
      const rect = footer.getBoundingClientRect();
      const visible = Math.min(Math.max(0, window.innerHeight - rect.top), rect.height);
      setLift(visible > 0 ? visible + FOOTER_GAP_PX : 0);
    };

    const observer = new IntersectionObserver(
      ([entry]) => {
        inView = entry?.isIntersecting ?? false;
        measure();
      },
      { threshold: 0 },
    );
    observer.observe(footer);
    window.addEventListener("scroll", measure, { passive: true });
    window.addEventListener("resize", measure);
    return () => {
      observer.disconnect();
      window.removeEventListener("scroll", measure);
      window.removeEventListener("resize", measure);
    };
  }, []);

  function dismissTeaser() {
    setTeaserVisible(false);
    writeDismissed();
  }

  function toggleOpen() {
    dismissTeaser();
    setIsOpen((open) => !open);
  }

  async function ask(question: string) {
    const text = question.trim();
    if (!text || isLoading) return;

    const next: AskTurn[] = [...turns, { role: "user", content: text }];
    setTurns(next);
    setErrorText(null);
    setIsLoading(true);

    try {
      const res = await fetch("/api/portfolio-chat", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ messages: next }),
      });
      const data = (await res.json().catch(() => null)) as ApiResponse | null;
      if (!res.ok || !data?.reply) {
        setErrorText(data?.error ?? ASK_ERROR_TEXT);
        return;
      }
      setTurns((prev) => [...prev, { role: "assistant", content: data.reply ?? "" }]);
    } catch {
      setErrorText(ASK_ERROR_TEXT);
    } finally {
      setIsLoading(false);
    }
  }

  function startChat(question: string) {
    dismissTeaser();
    setIsOpen(true);
    void ask(question);
  }

  const rootStyle = { ...ASK_THEME, "--ask-lift": `${lift}px` } as CSSProperties;

  return (
    <div style={rootStyle}>
      {teaserVisible && !isOpen && (
        <div className="ask-pop fixed right-8 bottom-[calc(116px_+_var(--ask-lift))] z-50 w-[340px] rounded-[18px] bg-white p-5 shadow-[0_12px_40px_rgba(17,17,17,0.16)] max-[640px]:right-4 max-[640px]:w-[calc(100vw_-_32px)] max-[640px]:bottom-[calc(84px_+_var(--ask-lift))]">
          <div className="flex items-start justify-between gap-3">
            <div>
              <p className="text-[15px] font-bold text-[var(--ask-ink)]">
                바쁘시면 AI에게 물어보세요
              </p>
              <p className="mt-1 text-[13px] text-[var(--ask-muted)]">
                프로젝트 설명을 요약해드려요
              </p>
            </div>
            <button
              type="button"
              onClick={dismissTeaser}
              aria-label="닫기"
              className="-mt-2 -mr-2 grid size-11 shrink-0 place-items-center rounded-full text-[var(--ask-muted)] motion-safe:transition-colors hover:bg-[var(--ask-paper)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ask-accent)]"
            >
              <CloseIcon className="size-4" />
            </button>
          </div>
          <ul className="mt-4 flex flex-col gap-2">
            {ASK_SUGGESTIONS.map((q) => (
              <li key={q}>
                <button type="button" onClick={() => startChat(q)} className={CHIP_CLASS}>
                  {q}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {isOpen && (
        <AskPortfolioPanel
          turns={turns}
          isLoading={isLoading}
          errorText={errorText}
          onSend={(q) => void ask(q)}
          onClose={() => setIsOpen(false)}
        />
      )}

      <button
        type="button"
        onClick={toggleOpen}
        aria-expanded={isOpen}
        aria-controls={PANEL_ID}
        className="ask-rise fixed right-8 bottom-[calc(32px_+_var(--ask-lift))] z-50 flex h-[68px] items-center gap-3.5 rounded-full bg-[var(--ask-accent)] pr-7 pl-3 text-left text-white shadow-[0_10px_28px_rgba(76,91,212,0.38),0_2px_6px_rgba(17,17,17,0.12)] motion-safe:transition-[bottom,transform,background-color] motion-safe:duration-300 hover:bg-[var(--ask-accent-hover)] motion-safe:hover:-translate-y-[3px] focus-visible:outline-2 focus-visible:outline-offset-[3px] focus-visible:outline-[var(--ask-accent)] max-[640px]:right-4 max-[640px]:bottom-[calc(16px_+_var(--ask-lift))] max-[640px]:h-14"
      >
        <span className="grid size-11 shrink-0 place-items-center rounded-full bg-white text-[var(--ask-accent)]">
          <SparkleIcon className="size-6" />
        </span>
        <span className="flex flex-col">
          <span className="text-[16px] leading-tight font-bold">
            {isOpen ? "닫기" : "AI와 자유롭게 물어보기"}
          </span>
          <span className="text-[12px] opacity-85 max-[640px]:hidden">
            궁금한 건 바로 답해드려요
          </span>
        </span>
      </button>
    </div>
  );
}
