import Link from "next/link";
import { PleEventGrid } from "@/components/ple-event-grid";
import { WWE_PLE_MAIN, WWE_PLE_NXT } from "@/lib/wwe-ple";

export default function ResultsPage() {
  return (
    <main className="min-h-[calc(100dvh-5.5rem)] w-full min-w-0 bg-background px-4 py-10 text-foreground">
      <div className="mx-auto w-full max-w-5xl min-w-0">
        <header className="mb-8 text-center">
          <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            PLE 경기 결과
          </h1>
          <p className="mt-2 text-sm text-muted-foreground sm:text-base">
            대회를 고르면 경기별 확정 결과를 볼 수 있습니다. 결과는 예측 채점과 순위에 반영됩니다.
          </p>
        </header>
        <PleEventGrid variant="large" hrefPrefix="/results" events={WWE_PLE_MAIN} />
        <h2 className="font-sport mt-10 mb-3 text-lg text-foreground">NXT</h2>
        <PleEventGrid variant="large" hrefPrefix="/results" events={WWE_PLE_NXT} />
        <p className="mt-8 text-center text-sm text-muted-foreground">
          <Link href="/ple" className="underline-offset-2 hover:text-foreground hover:underline">
            예측 페이지로 이동
          </Link>
        </p>
      </div>
    </main>
  );
}
