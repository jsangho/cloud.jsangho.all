/**
 * 선수 사진 — 저장소에 받아 둔 위키미디어 공용 **자유 라이선스** 사진(2026-12-28).
 *
 * 생성: `scripts/fetch_wrestler_photos.py` (한 번 돌리고 커밋한다). 파일은 `public/wrestlers/`,
 * 작가·라이선스는 `wrestler-photos.json`. WWE 공식 사진은 저작물이라 쓰지 않는다.
 *
 * 자유 사진이 없는 선수는 wwe.com 프로필 사진을 **핫링크**로 보여 준다(2026-12-29 사용자 결정).
 * 파일을 받아 올리지 않고 wwe.com 서버의 이미지를 그대로 부르며, 누르면 그 선수의 wwe.com
 * 프로필로 간다. 생성: `scripts/fetch_wwe_profile_photos.py` → `wrestler-photos-wwe.json`.
 * 둘 다 없으면 `null` — 화면은 빈 원을 그린다.
 */
import photos from "@/lib/wrestler-photos.json";
import wwePhotos from "@/lib/wrestler-photos-wwe.json";

export type WrestlerPhoto = {
  src: string;
  /** 위키미디어 공용 파일 페이지(출처·라이선스 원문) — WWE 사진이면 선수의 wwe.com 프로필. */
  filePage: string;
  artist: string | null;
  license: string | null;
  /** CC BY 는 라이선스 URI 를 함께 적어야 한다. */
  licenseUrl: string | null;
  /** `"wwe"` 면 wwe.com 핫링크 사진이다. 없으면 위키미디어 공용 자유 사진. */
  source?: "wwe";
  /** CSS object-position — 가로로 긴 경기 예고 그래픽에서 그 선수 쪽을 보여 줄 때만. */
  position?: string;
  /**
   * 원본에서 정사각형으로 잘라 볼 영역(원본 가로·세로에 대한 %). 선수가 작게 나온 경기
   * 사진에서 얼굴만 키울 때 쓴다 — w·h 는 원본 비율을 감안해 **화면에서 정사각형**이 되게 준다.
   */
  crop?: { x: number; y: number; w: number; h: number };
};

const BY_NAME: Record<string, WrestlerPhoto> = photos;
const WWE_BY_NAME = wwePhotos as Record<string, WrestlerPhoto>;

export function wrestlerPhoto(name: string): WrestlerPhoto | null {
  return BY_NAME[name] ?? WWE_BY_NAME[name] ?? null;
}

/**
 * 경기 카드의 한 칸에 선 사람들 — 「A & B」·「A and B」 처럼 적힌 태그 칸은 멤버별로 나눈다.
 * 칸 이름 그대로 사진이 있으면(링네임에 & 가 든 선수 등) 그쪽을 먼저 쓴다. 사진 없는 이름은 뺀다.
 */
export function photosForSide(side: string): { name: string; photo: WrestlerPhoto }[] {
  const whole = wrestlerPhoto(side);
  if (whole) return [{ name: side, photo: whole }];
  return side
    .split(/\s+(?:&|and)\s+|,\s*/)
    .map((name) => name.trim())
    .flatMap((name) => {
      const photo = name ? wrestlerPhoto(name) : null;
      return photo ? [{ name, photo }] : [];
    });
}

/**
 * 글(기사 제목 등)에 나온 선수 중 사진이 있는 사람 — 나온 순서대로, 최대 `max` 명.
 *
 * 대소문자를 가려 찾는다(링네임은 고유명사다). 긴 이름부터 맞춰 「Jey Uso」 안의 「Uso」
 * 같은 겹침을 막는다. 흔한 낱말과 같은 링네임은 오탐이 많아 뺀다.
 */
const COMMON_WORD_NAMES = new Set(["Angel"]);
const SORTED_NAMES = [...new Set([...Object.keys(BY_NAME), ...Object.keys(WWE_BY_NAME)])]
  .filter((name) => !COMMON_WORD_NAMES.has(name))
  .sort((a, b) => b.length - a.length);

function escapeRegExp(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function photosInText(text: string, max = 2): { name: string; photo: WrestlerPhoto }[] {
  const taken: [number, number][] = [];
  const found: { name: string; photo: WrestlerPhoto; at: number }[] = [];
  for (const name of SORTED_NAMES) {
    const match = new RegExp(`(^|[^\\p{L}])${escapeRegExp(name)}(?![\\p{L}])`, "u").exec(text);
    if (!match) continue;
    const start = match.index + match[1].length;
    const end = start + name.length;
    if (taken.some(([a, b]) => start < b && end > a)) continue;
    taken.push([start, end]);
    const photo = wrestlerPhoto(name);
    if (photo) found.push({ name, photo, at: start });
  }
  return found
    .sort((a, b) => a.at - b.at)
    .slice(0, max)
    .map(({ name, photo }) => ({ name, photo }));
}
