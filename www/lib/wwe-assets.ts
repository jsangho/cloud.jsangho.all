/**
 * 저장소에 있는 WWE 이미지 자산(`public/brands` · `public/belts` · `public/ple/hero`)의 경로.
 * 화면마다 경로를 다시 적지 않게 한 곳에 둔다 — **파일이 없는 이름은 `undefined`** 이고,
 * 그 자리는 이미지 없이 글자만 선다(없는 그림을 지어내지 않는다).
 */

/**
 * 브랜드 로고. 보드의 긴 이름(「Friday Night SmackDown」)·명부의 짧은 이름(「RAW」)·보드 id
 * (`smackdown`) 어느 쪽으로 물어도 찾는다. Evolve·Free Agent 는 로고 파일이 없다.
 */
export function brandLogo(brand: string | null | undefined): string | undefined {
  const key = (brand ?? "").toLowerCase();
  if (key.includes("smackdown")) return "/brands/smackdown.webp";
  if (key.includes("raw")) return "/brands/raw.webp";
  if (key === "nxt" || key.startsWith("nxt ")) return "/brands/nxt.webp";
  return undefined;
}

/** `public/belts/` 에 있는 벨트 — 현존 18종. 폐지 벨트·NXT 2선 일부는 사진이 없다. */
const BELT_FILES = new Set([
  "intercontinental_championship",
  "nxt_championship",
  "nxt_north_american_championship",
  "nxt_tag_team_championship",
  "nxt_womens_championship",
  "nxt_womens_north_american_championship",
  "undisputed_wwe_championship",
  "united_states_championship",
  "womens_world_championship",
  "world_heavyweight_championship",
  "world_tag_team_championship",
  "wwe_speed_championship",
  "wwe_tag_team_championship",
  "wwe_womens_championship",
  "wwe_womens_intercontinental_championship",
  "wwe_womens_speed_championship",
  "wwe_womens_tag_team_championship",
  "wwe_womens_united_states_championship",
]);

/** 파일 이름이 벨트 이름 규칙과 다른 것만 적는다 — 나머지는 이름에서 만든다. */
const BELT_FILE_OVERRIDES: Record<string, string> = {
  "WWE Intercontinental Championship": "intercontinental_championship",
  "Women's Intercontinental Championship": "wwe_womens_intercontinental_championship",
  "WWE United States Championship": "united_states_championship",
  "Women's United States Championship": "wwe_womens_united_states_championship",
};

/** `Women's World Championship` → `womens_world_championship` — `public/belts/` 파일 이름 규칙. */
export function beltFile(beltName: string): string {
  return (
    BELT_FILE_OVERRIDES[beltName] ??
    beltName
      .toLowerCase()
      .replace(/['’]/g, "")
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_|_$/g, "")
  );
}

/**
 * 벨트 사진. `hero` 는 큰 칸용(약 760px), 기본은 목록용(384px). 투명 배경 금속이라 밝은
 * 면에서는 윤곽이 풀린다 — 크게 쓸 때는 어두운 판 위에 둔다(DESIGN §2 구역 예외).
 */
export function beltImage(beltName: string, size: "hero" | "row" = "row"): string | undefined {
  const file = beltFile(beltName);
  if (!BELT_FILES.has(file)) return undefined;
  return size === "hero" ? `/belts/hero/${file}.webp` : `/belts/${file}.webp`;
}

/**
 * 대회 로고 — `public/ple/hero/` 의 로고(대부분 **흰 글자**, 투명 배경). 연도·회차 접미사를
 * 떼고 찾는다(`royal-rumble-2027` → `royal-rumble`). NXT 대회는 로고가 없다.
 */
const PLE_LOGOS: Record<string, string> = {
  "royal-rumble": "/ple/hero/1_royal_rumble.webp",
  "elimination-chamber": "/ple/hero/2_elimination_chamber.webp",
  wrestlemania: "/ple/hero/4_wrestlemania.webp",
  backlash: "/ple/hero/5_backlash.webp",
  "clash-in-italy": "/ple/hero/6_clash_series.webp",
  "night-of-champions": "/ple/hero/7_night_of_champions.webp",
  summerslam: "/ple/hero/8_summerslam.webp",
  "money-in-the-bank": "/ple/hero/9_money_in_the_bank.webp",
  "crown-jewel": "/ple/hero/10_crown_jewel.webp",
  "survivor-series": "/ple/hero/11_survivor_series_war.webp",
};

export function pleLogo(slug: string): string | undefined {
  return PLE_LOGOS[slug.replace(/-\d+$/, "")];
}

/** 글에 나온 대회 이름 → 로고. 대회 이름이 없으면 브랜드(RAW·SmackDown·NXT) 로고. */
const PLE_WORDS: [RegExp, string][] = [
  [/Royal Rumble/i, "royal-rumble"],
  [/Elimination Chamber/i, "elimination-chamber"],
  [/WrestleMania/i, "wrestlemania"],
  [/Backlash/i, "backlash"],
  [/Clash in Italy/i, "clash-in-italy"],
  [/Night of Champions/i, "night-of-champions"],
  [/SummerSlam/i, "summerslam"],
  [/Money in the Bank/i, "money-in-the-bank"],
  [/Crown Jewel/i, "crown-jewel"],
  [/Survivor Series/i, "survivor-series"],
];
const BRAND_WORDS: [RegExp, string][] = [
  [/SmackDown/i, "smackdown"],
  [/\bNXT\b/, "nxt"],
  [/\b(?:Raw|RAW)\b/, "raw"],
];

export function logoInText(text: string): string | undefined {
  for (const [pattern, slug] of PLE_WORDS) if (pattern.test(text)) return pleLogo(slug);
  for (const [pattern, brand] of BRAND_WORDS) if (pattern.test(text)) return brandLogo(brand);
  return undefined;
}
