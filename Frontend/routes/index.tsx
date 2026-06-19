import { Head } from "fresh/runtime";
import { define } from "../utils.ts";
import InterviewWizard from "../islands/InterviewWizard.tsx";

export default define.page(function Home() {
  return (
    <div class="min-h-screen bg-black">
      <Head>
        <title>Entrevista de Trabajo — TM Selección</title>
      </Head>
      <header class="border-b border-neutral-800 bg-black sticky top-0 z-10">
        <div class="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="h-8 w-8 rounded bg-red-600 flex items-center justify-center text-white font-black text-sm">
              TM
            </div>
            <span class="font-bold text-white tracking-tight">TM tecnologias emergentes</span>
          </div>
          <nav class="flex gap-6 text-sm">
            <a href="/" class="text-red-500 font-semibold">Nueva entrevista</a>
            <a href="/Entrevista/list" class="text-neutral-400 hover:text-white transition">
              Historial
            </a>
          </nav>
        </div>
      </header>
      <main class="max-w-5xl mx-auto px-4 py-10">
        <InterviewWizard />
      </main>
      <footer class="border-t border-neutral-900 mt-16 py-6 text-center text-xs text-neutral-600">
        proyecto de Tecnologias Emergentes 2026
      </footer>
    </div>
  );
});
