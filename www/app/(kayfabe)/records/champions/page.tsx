"use client";

import { ChampionshipBoard } from "@/components/championship/championship-board";
import { PageHeader } from "@/components/page-header";
import { RecordsSubnav } from "@/components/records/records-subnav";
import { WweArenaShell } from "@/components/wwe-arena-shell";

export default function RecordsChampionsPage() {
  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <PageHeader
          title="챔피언"
          description="브랜드별 현역 챔피언을 메인·2선·태그·기타 순으로 확인할 수 있습니다."
          className="mb-4"
        />

        <RecordsSubnav active="champions" />

        <ChampionshipBoard />
      </div>
    </WweArenaShell>
  );
}
