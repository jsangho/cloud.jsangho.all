import { PageHeader } from "@/components/page-header";
import { PleStatusBoard } from "@/components/ple/ple-status-board";
import { WweArenaShell } from "@/components/wwe-arena-shell";

export default function PlePage() {
  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl min-w-0 px-4 py-8 sm:py-10">
        <PageHeader
          title="2026–27 PLE 예측"
          description={
            <>
              진행 중 · 예정 · 종료로 나눠 봅니다. 예측할 대회를 고르고{" "}
              <span className="font-sport font-semibold text-head-of-table">Head of the Table</span>
              에 도전하세요.
            </>
          }
          className="mb-10"
        />
        <PleStatusBoard />
      </div>
    </WweArenaShell>
  );
}
