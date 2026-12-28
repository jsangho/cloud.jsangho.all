import { NextRequest, NextResponse } from "next/server";
import { CASES } from "@/lib/portfolio-cases";
import { DEMOS } from "@/lib/portfolio-demos";
import { PROJECTS } from "@/lib/portfolio-projects";
import { STACK } from "@/lib/portfolio-stack";

/**
 * 포트폴리오에게 묻기 — 방문자 질문에 포트폴리오 자료만 근거로 답한다.
 *
 * 자료는 `lib/portfolio-*.ts` 의 데이터를 그대로 넣는다. 그래서 사이트 문구를
 * 고치면 답변도 같이 바뀐다. 자료에 없는 내용은 답하지 않도록 시스템 프롬프트로 막는다.
 */

export const runtime = "nodejs";
export const maxDuration = 30;

const API_URL = "https://api.anthropic.com/v1/messages";
const API_VERSION = "2023-06-01";
const DEFAULT_MODEL = "claude-haiku-5-5";
const MAX_OUTPUT_TOKENS = 700;

/** 한 요청에 보내는 대화 길이 상한. 오래된 턴은 잘라낸다. */
const MAX_HISTORY = 10;
const MAX_MESSAGE_CHARS = 500;

/** IP당 시간당 호출 상한. 인스턴스마다 따로 세는 best-effort 제한이다. */
const RATE_LIMIT_PER_HOUR = 20;
const HOUR_MS = 60 * 60 * 1000;
const hits = new Map<string, { count: number; resetAt: number }>();

/** 키가 없거나 무효일 때 방문자에게 보이는 문구. */
const UNAVAILABLE_TEXT = "지금은 AI 답변을 쓸 수 없습니다. 잠시 후 다시 시도해 주세요.";

type ChatTurn = { role: "user" | "assistant"; content: string };

function clientKey(req: NextRequest): string {
  return req.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || "unknown";
}

function isRateLimited(key: string, now: number): boolean {
  const entry = hits.get(key);
  if (!entry || entry.resetAt <= now) {
    hits.set(key, { count: 1, resetAt: now + HOUR_MS });
    return false;
  }
  entry.count += 1;
  return entry.count > RATE_LIMIT_PER_HOUR;
}

function parseTurns(body: unknown): ChatTurn[] | null {
  if (
    !body ||
    typeof body !== "object" ||
    !Array.isArray((body as { messages?: unknown }).messages)
  ) {
    return null;
  }
  const turns: ChatTurn[] = [];
  for (const item of (body as { messages: unknown[] }).messages) {
    if (!item || typeof item !== "object") return null;
    const { role, content } = item as { role?: unknown; content?: unknown };
    if ((role !== "user" && role !== "assistant") || typeof content !== "string") return null;
    const text = content.trim();
    if (!text) return null;
    turns.push({ role, content: text.slice(0, MAX_MESSAGE_CHARS) });
  }
  // 대화는 방문자 질문으로 끝나야 하고, 앞쪽은 사용자 턴부터 시작해야 한다.
  const recent = turns.slice(-MAX_HISTORY);
  while (recent.length > 0 && recent[0].role !== "user") recent.shift();
  if (recent.length === 0 || recent[recent.length - 1].role !== "user") return null;
  return recent;
}

/** 공개된 포트폴리오 자료만 담는다. 연락처 상수는 넣지 않는다. */
function buildSystemPrompt(): string {
  const material = {
    프로젝트: PROJECTS,
    사례: CASES,
    데모: DEMOS,
    기술스택: STACK,
  };
  return [
    "당신은 개발자 포트폴리오 사이트의 안내자입니다.",
    "아래 '자료'에 적힌 내용만 근거로 방문자의 질문에 한국어로 답하세요.",
    '- 자료에 없는 사실(경력, 회사, 날짜, 수치, 수상, 기술 경험)은 추측하거나 만들지 마세요. 모르면 "포트폴리오에는 나와 있지 않습니다."라고 답하세요.',
    "- 팀 프로젝트에서 맡은 몫과 혼자 한 일을 섞지 마세요. 자료의 role 정보를 따르세요.",
    "- 관련 사례가 있으면 이름과 함께 /cases/<slug> 경로를 알려 주세요.",
    "- 답은 짧게, 세 문장 안팎으로 쓰세요.",
    "",
    "자료:",
    JSON.stringify(material),
  ].join("\n");
}

function resolveModel(): string {
  return process.env.CLAUDE_MODEL_WORK?.trim() || DEFAULT_MODEL;
}

export async function POST(req: NextRequest) {
  const apiKey = process.env.CLAUDE_API_KEY?.trim();
  if (!apiKey) {
    // 설정 이름은 방문자에게 보이지 않게 서버 로그에만 남긴다.
    // eslint-disable-next-line no-console
    console.error("[portfolio-chat] CLAUDE_API_KEY is not set");
    return NextResponse.json({ error: UNAVAILABLE_TEXT }, { status: 503 });
  }

  if (isRateLimited(clientKey(req), Date.now())) {
    return NextResponse.json(
      { error: "질문이 너무 많습니다. 잠시 후 다시 시도해 주세요." },
      { status: 429 },
    );
  }

  let body: unknown;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "요청 형식이 잘못되었습니다." }, { status: 400 });
  }
  const turns = parseTurns(body);
  if (!turns) {
    return NextResponse.json({ error: "질문을 확인해 주세요." }, { status: 400 });
  }

  let upstream: Response;
  try {
    upstream = await fetch(API_URL, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "x-api-key": apiKey,
        "anthropic-version": API_VERSION,
      },
      body: JSON.stringify({
        model: resolveModel(),
        max_tokens: MAX_OUTPUT_TOKENS,
        system: buildSystemPrompt(),
        messages: turns,
      }),
    });
  } catch (err) {
    // eslint-disable-next-line no-console
    console.error("[portfolio-chat] upstream fetch failed", err);
    return NextResponse.json({ error: "답변 생성에 실패했습니다." }, { status: 502 });
  }

  if (!upstream.ok) {
    // 401이면 키가 무효다. 원인을 알 수 있게 상태와 본문 앞부분만 로그에 남긴다.
    const detail = (await upstream.text().catch(() => "")).slice(0, 300);
    // eslint-disable-next-line no-console
    console.error(`[portfolio-chat] upstream ${upstream.status}: ${detail}`);
    const error = upstream.status === 401 ? UNAVAILABLE_TEXT : "답변 생성에 실패했습니다.";
    return NextResponse.json({ error }, { status: 502 });
  }

  const data = (await upstream.json()) as { content?: { type: string; text?: string }[] };
  const reply = (data.content ?? [])
    .filter((block) => block.type === "text")
    .map((block) => block.text ?? "")
    .join("")
    .trim();

  if (!reply) {
    return NextResponse.json({ error: "답변이 비어 있습니다." }, { status: 502 });
  }
  return NextResponse.json({ reply });
}
