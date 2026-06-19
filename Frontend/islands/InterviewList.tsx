import { useSignal } from "@preact/signals";
import { useEffect } from "preact/hooks";
import { exportInterviewPdf, listInterviews, type InterviewSummary } from "../lib/api.ts";

function isPositiveVerdict(veredicto?: string) {
  const v = (veredicto || "").toUpperCase().replace(/\s+/g, "_");
  return v === "APTO" || v === "POSITIVO" || v === "APROBADO";
}

function formatDate(iso: string | null) {
  if (!iso) return "—";
  try {
    return new Date(iso).toLocaleString("es-ES");
  } catch {
    return iso;
  }
}

export default function InterviewList() {
  const interviews = useSignal<InterviewSummary[]>([]);
  const loading = useSignal(true);
  const error = useSignal("");

  useEffect(() => {
    listInterviews()
      .then((data) => {
        interviews.value = data;
        loading.value = false;
      })
      .catch((e) => {
        error.value = e instanceof Error ? e.message : "Error al cargar";
        loading.value = false;
      });
  }, []);

  if (loading.value) {
    return (
      <div class="text-center py-16">
        <div class="inline-block h-10 w-10 animate-spin rounded-full border-4 border-red-600 border-t-transparent" />
        <p class="mt-4 text-neutral-400">Cargando entrevistas...</p>
      </div>
    );
  }

  if (error.value) {
    return (
      <div class="text-center py-16 text-red-400 bg-red-950/50 border border-red-900 rounded-xl">
        {error.value}
      </div>
    );
  }

  if (!interviews.value.length) {
    return (
      <div class="text-center py-16 text-neutral-400 rounded-xl border border-neutral-800 bg-neutral-950">
        <p class="text-lg text-white">No hay entrevistas registradas aún.</p>
        <a href="/" class="inline-block mt-4 text-red-500 hover:text-red-400 font-semibold">
          Iniciar una entrevista →
        </a>
      </div>
    );
  }

  return (
    <div class="overflow-x-auto rounded-xl border border-neutral-800 bg-neutral-950">
      <table class="w-full text-left text-sm">
        <thead class="bg-neutral-900 text-neutral-300 border-b border-neutral-800">
          <tr>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider">#</th>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider">Candidato</th>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider">Puesto</th>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider">Puntaje</th>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider">Veredicto</th>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider">Fecha</th>
            <th class="px-5 py-4 font-semibold text-xs uppercase tracking-wider text-right">Acciones</th>
          </tr>
        </thead>
        <tbody>
          {interviews.value.map((row) => (
            <tr key={row.id} class="border-t border-neutral-800/50 hover:bg-neutral-900/50 transition">
              <td class="px-5 py-4 text-neutral-500">{row.id}</td>
              <td class="px-5 py-4 font-medium text-white">{row.nombre}</td>
              <td class="px-5 py-4 text-neutral-400">{row.titulo || "—"}</td>
              <td class="px-5 py-4">
                <span class="font-bold text-white">
                  {row.score_general != null ? row.score_general : "—"}
                </span>
              </td>
              <td class="px-5 py-4">
                <span
                  class={`inline-flex rounded-full px-3 py-1 text-xs font-bold ${
                    isPositiveVerdict(row.veredicto)
                      ? "bg-red-950 text-red-400 border border-red-900"
                      : "bg-neutral-900 text-neutral-500 border border-neutral-700"
                  }`}
                >
                  {row.veredicto || "—"}
                </span>
              </td>
              <td class="px-5 py-4 text-neutral-500 whitespace-nowrap">
                {formatDate(row.created_at)}
              </td>
              <td class="px-5 py-4 text-right">
                <button
                  type="button"
                  onClick={() => exportInterviewPdf(row.id)}
                  class="inline-flex items-center gap-1.5 rounded-lg bg-red-600 px-4 py-2 text-xs font-bold text-white hover:bg-red-700 transition"
                >
                  Exportar PDF
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
