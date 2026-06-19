import { Head } from "fresh/runtime";
import { define } from "../../utils.ts";
import InterviewList from "../../islands/InterviewList.tsx";

export default define.page(function EntrevistaList() {
  return (
    <div class="min-h-screen bg-black">
      <Head>
        <title>Historial de Entrevistas — TM Selección</title>
      </Head>
      <header class="border-b border-neutral-800 bg-black sticky top-0 z-10">
        <div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="h-8 w-8 rounded bg-red-600 flex items-center justify-center text-white font-black text-sm">
              TM
            </div>
            <span class="font-bold text-white tracking-tight">TM tecnologias emergentes</span>
          </div>
          <nav class="flex gap-6 text-sm">
            <a href="/" class="text-neutral-400 hover:text-white transition">Nueva entrevista</a>
            <a href="/Entrevista/list" class="text-red-500 font-semibold">Historial</a>
          </nav>
        </div>
      </header>
      <main class="max-w-6xl mx-auto px-4 py-10 space-y-6">
        <div class="border-b border-neutral-800 pb-6">
          <h1 class="text-3xl font-bold text-white">Historial de entrevistas</h1>
          <p class="text-neutral-400 mt-2">
            Candidatos evaluados con calificación técnica y de recursos humanos.
          </p>
        </div>
        <InterviewList />
      </main>
    </div>
  );
});
