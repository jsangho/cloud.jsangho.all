/**
 * 선수 사진 — 저장소에 받아 둔 위키미디어 공용 **자유 라이선스** 사진(2026-12-28).
 *
 * 생성: `scripts/fetch_wrestler_photos.py` (한 번 돌리고 커밋한다). 파일은 `public/wrestlers/`,
 * 작가·라이선스는 `wrestler-photos.json`. WWE 공식 사진은 저작물이라 쓰지 않는다.
 * 자유 사진이 없는 선수는 `null` — 화면은 빈 원을 그린다(다른 사진으로 메우지 않는다).
 */
import photos from "@/lib/wrestler-photos.json";

export type WrestlerPhoto = {
  src: string;
  /** 위키미디어 공용 파일 페이지 — 출처·라이선스 원문. */
  filePage: string;
  artist: string | null;
  license: string | null;
  /** CC BY 는 라이선스 URI 를 함께 적어야 한다. */
  licenseUrl: string | null;
};

const BY_NAME: Record<string, WrestlerPhoto> = photos;

export function wrestlerPhoto(name: string): WrestlerPhoto | null {
  return BY_NAME[name] ?? null;
}
