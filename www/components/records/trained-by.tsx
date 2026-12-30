"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { fetchTrainers } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

/**
 * 선수 페이지의 「기른 사람」 한 줄 (2026-12-30) — 트레이너 페이지(코치 → 제자)의 반대 방향.
 * 트레이너 표를 뒤집어 이 선수를 제자로 둔 이름을 모은다. 모르면 줄째 그리지 않는다.
 */
export function TrainedBy({ name, className }: { name: string; className?: string }) {
  const [trainers, setTrainers] = useState<string[]>([]);

  useEffect(() => {
    let cancelled = false;
    void fetchTrainers().then((data) => {
      if (cancelled || !data) return;
      setTrainers(data.groups.filter((g) => g.members.includes(name)).map((g) => g.name));
    });
    return () => {
      cancelled = true;
    };
  }, [name]);

  if (trainers.length === 0) return null;
  return (
    <p className={cn("text-sm text-muted-foreground", className)}>
      기른 사람 <span className="text-foreground">{trainers.join(" · ")}</span>{" "}
      <Link
        href="/data-center/trainers"
        className="ml-1 text-xs font-semibold text-brand-link underline-offset-4 hover:underline"
      >
        트레이너 전체
      </Link>
    </p>
  );
}
