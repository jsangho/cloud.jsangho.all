"use client";

import { ChampionshipBoard } from "@/components/championship/championship-board";
import { PageHeader } from "@/components/page-header";
import { RecordsSubnav } from "@/components/records/records-subnav";
import { WweArenaShell } from "@/components/wwe-arena-shell";

export default function RecordsChampionsPage() {
  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <PageHeader title="챔피언" description="브랜드별 지금의 챔피언." className="mb-4" />

        <RecordsSubnav active="champions" />

        <ChampionshipBoard />
      </div>
    </WweArenaShell>
  );
}
