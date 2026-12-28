/**
 * 같은 요청이 **진행 중일 때만** 약속을 나눠 쓴다. 끝나면 바로 잊는다.
 *
 * 홈은 여러 카드가 같은 엔드포인트를 동시에 부른다(대회 목록 둘, AI 성적 둘).
 * 결과를 보관하는 캐시가 아니라서 낡은 값이 남지 않는다 — 신선도는 HTTP 캐시
 * 헤더(`Cache-Control`)가 정한다.
 */
export function shareInFlight<K, T>(fn: (key: K) => Promise<T>): (key: K) => Promise<T> {
  const pending = new Map<K, Promise<T>>();
  return (key: K) => {
    const existing = pending.get(key);
    if (existing) return existing;
    const promise = fn(key).finally(() => pending.delete(key));
    pending.set(key, promise);
    return promise;
  };
}
