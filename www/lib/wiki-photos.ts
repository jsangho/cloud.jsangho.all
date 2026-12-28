/**
 * 선수 사진 — 영어 위키백과 문서의 대표 이미지 중 **자유 라이선스만** 받는다.
 *
 * - `pilicense=free` 라 비자유(공정 이용) 사진은 아예 오지 않는다. 없으면 사진 없이 그린다.
 * - 사진마다 **작가·라이선스·원본 링크**를 함께 받는다 — CC BY·BY-SA 는 표기가 조건이다.
 * - 문서 제목은 서버가 준다(`articleTitle`, 조회수를 센 그 문서). 링네임으로 다시 찾으면
 *   동명이인·동음이의 문서를 집는다.
 * - 브라우저가 위키미디어 API를 직접 부른다(`origin=*` CORS). 서버는 사진을 받지 않는다.
 */

const API = "https://en.wikipedia.org/w/api.php";
const COMMONS_FILE = "https://commons.wikimedia.org/wiki/File:";
/** 사진은 곁가지다 — 늦으면 사진 없이 그린다. */
const TIMEOUT_MS = 6000;

export type WikiPhoto = {
  src: string;
  /** 위키미디어 공용 파일 페이지 — 출처·라이선스 원문. */
  filePage: string;
  artist: string | null;
  license: string | null;
  /** 라이선스 원문 주소 — CC BY 는 라이선스 URI 를 함께 적어야 한다. */
  licenseUrl: string | null;
};

type PageImagesResponse = {
  query?: {
    normalized?: { from: string; to: string }[];
    redirects?: { from: string; to: string }[];
    pages?: { title: string; pageimage?: string; thumbnail?: { source: string } }[];
  };
};

type ImageInfoResponse = {
  query?: {
    normalized?: { from: string; to: string }[];
    pages?: {
      title: string;
      imageinfo?: {
        extmetadata?: Record<string, { value?: string } | undefined>;
      }[];
    }[];
  };
};

function stripTags(html: string | undefined): string | null {
  if (!html) return null;
  const text = html
    .replace(/<[^>]*>/g, "")
    .replace(/\s+/g, " ")
    .trim();
  return text || null;
}

async function getJson<T>(params: Record<string, string>): Promise<T | null> {
  const query = new URLSearchParams({ format: "json", formatversion: "2", origin: "*", ...params });
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const res = await fetch(`${API}?${query.toString()}`, { signal: controller.signal });
    if (!res.ok) return null;
    return (await res.json()) as T;
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

/** 위키 문서 제목 → 사진. 사진이 없거나 받지 못한 제목은 결과에 없다. */
export async function fetchWikiPhotos(
  titles: string[],
  size = 160,
): Promise<Map<string, WikiPhoto>> {
  const out = new Map<string, WikiPhoto>();
  const unique = [...new Set(titles.filter(Boolean))];
  if (unique.length === 0) return out;

  const images = await getJson<PageImagesResponse>({
    action: "query",
    redirects: "1",
    prop: "pageimages",
    piprop: "thumbnail|name",
    pithumbsize: String(size),
    pilicense: "free",
    titles: unique.join("|"),
  });
  const query = images?.query;
  if (!query?.pages) return out;

  // 요청한 제목이 정규화·넘겨주기로 바뀐 경우를 되짚는다.
  const forward = new Map<string, string>();
  for (const step of [...(query.normalized ?? []), ...(query.redirects ?? [])]) {
    forward.set(step.from, step.to);
  }
  const resolve = (title: string) => {
    let current = title;
    for (let i = 0; i < 3 && forward.has(current); i += 1) current = forward.get(current)!;
    return current;
  };

  const byPage = new Map<string, { file: string; src: string }>();
  for (const page of query.pages) {
    if (page.pageimage && page.thumbnail?.source) {
      byPage.set(page.title, { file: page.pageimage, src: page.thumbnail.source });
    }
  }
  if (byPage.size === 0) return out;

  const files = [...new Set([...byPage.values()].map((v) => v.file))];
  const info = await getJson<ImageInfoResponse>({
    action: "query",
    prop: "imageinfo",
    iiprop: "extmetadata",
    iiextmetadatafilter: "Artist|LicenseShortName|LicenseUrl",
    titles: files.map((f) => `File:${f}`).join("|"),
  });
  const meta = new Map<
    string,
    { artist: string | null; license: string | null; licenseUrl: string | null }
  >();
  for (const page of info?.query?.pages ?? []) {
    const ext = page.imageinfo?.[0]?.extmetadata;
    // 응답 제목은 「File:A B.jpg」 — 요청한 파일명(밑줄)과 맞춘다.
    const key = page.title.replace(/^File:/, "").replace(/ /g, "_");
    meta.set(key, {
      artist: stripTags(ext?.Artist?.value),
      license: stripTags(ext?.LicenseShortName?.value),
      licenseUrl: stripTags(ext?.LicenseUrl?.value),
    });
  }

  for (const title of unique) {
    const hit = byPage.get(resolve(title));
    if (!hit) continue;
    const credit = meta.get(hit.file.replace(/ /g, "_"));
    out.set(title, {
      src: hit.src,
      filePage: `${COMMONS_FILE}${encodeURIComponent(hit.file)}`,
      artist: credit?.artist ?? null,
      license: credit?.license ?? null,
      licenseUrl: credit?.licenseUrl ?? null,
    });
  }
  return out;
}
