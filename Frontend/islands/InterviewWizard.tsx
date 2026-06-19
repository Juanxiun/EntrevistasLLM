import { useSignal, useComputed } from "@preact/signals";
import { useState, useEffect, useRef } from "preact/hooks";
import {
  type CalibrationArea,
  type CalibrationConfig,
  type CalibrationMode,
  type CandidateProfile,
  type Evaluation,
  type Question,
  CALIBRATION_AREAS,
  evaluateInterview,
  generateQuestions,
  isPdfFile,
  uploadCv,
} from "../lib/api.ts";
import QuestionEditor from "./QuestionEditor.tsx";

type Step = "upload" | "loading" | "interview" | "evaluating" | "result";

// Mensajes rotativos para el estado de carga del LLM
const LOADING_MSGS_CV = [
  "Extrayendo texto del CV...",
  "Analizando perfil con IA...",
  "Esto puede tardar 1-2 min en CVs elaborados...",
  "El modelo local está procesando...",
  "Casi listo, generando preguntas...",
];

const LOADING_MSGS_EVAL = [
  "Evaluando tus respuestas...",
  "Analizando dominio técnico...",
  "Calculando puntajes...",
  "Generando retroalimentación detallada...",
  "Redactando recomendaciones finales...",
];

function isPositiveVerdict(veredicto?: string) {
  const v = (veredicto || "").toUpperCase().replace(/\s+/g, "_");
  return v === "APTO" || v === "POSITIVO" || v === "APROBADO";
}

function questionTypeLabel(type?: string) {
  if (type === "hr") return "Recursos Humanos";
  return "Técnica";
}

// Componente de carga con mensajes rotativos y cronómetro
function LoadingScreen({ messages, label }: { messages: string[]; label: string }) {
  const msgIndex = useSignal(0);
  const elapsed = useSignal(0);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    intervalRef.current = setInterval(() => {
      msgIndex.value = (msgIndex.value + 1) % messages.length;
    }, 4000);

    timerRef.current = setInterval(() => {
      elapsed.value += 1;
    }, 1000);

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, []);

  const mins = Math.floor(elapsed.value / 60);
  const secs = elapsed.value % 60;
  const timeStr = mins > 0
    ? `${mins}:${String(secs).padStart(2, "0")} min`
    : `${secs}s`;

  return (
    <div class="text-center py-24 space-y-8">
      {/* Spinner */}
      <div class="relative inline-flex items-center justify-center">
        <div class="h-20 w-20 animate-spin rounded-full border-4 border-red-600 border-t-transparent" />
        <span class="absolute text-2xl">🤖</span>
      </div>

      {/* Mensaje rotativo */}
      <div class="space-y-3">
        <p class="text-xl font-semibold text-white transition-all">
          {messages[msgIndex.value]}
        </p>
        <p class="text-sm text-neutral-500">{label}</p>
      </div>

      {/* Cronómetro */}
      <div class="inline-flex items-center gap-2 rounded-full border border-neutral-800 bg-neutral-950 px-4 py-2 text-sm text-neutral-400">
        <span class="h-2 w-2 rounded-full bg-red-500 animate-ping inline-block" />
        Tiempo transcurrido: <span class="font-mono text-white">{timeStr}</span>
      </div>

      {/* Aviso si tarda más de 45s */}
      {elapsed.value > 45 && (
        <p class="text-xs text-amber-500/80 max-w-sm mx-auto">
          ⚠️ El modelo local está procesando un CV extenso. Por favor espera, no cierres la ventana.
        </p>
      )}
    </div>
  );
}

export default function InterviewWizard() {
  const step = useSignal<Step>("upload");
  const error = useSignal("");
  const profile = useSignal<CandidateProfile | null>(null);
  const questions = useSignal<Question[]>([]);
  const currentIndex = useSignal(0);
  const answers = useSignal<Record<string, string>>({});
  const answerHtml = useSignal("");
  const answerText = useSignal("");
  const listening = useSignal(false);
  const evaluation = useSignal<Evaluation | null>(null);
  const interviewId = useSignal<number | null>(null);
  const cvFilename = useSignal("");
  const selectedAreas = useSignal<CalibrationArea[]>([]);
  const calibrationMode = useSignal<CalibrationMode>("libre");
  const pendingFile = useSignal<File | null>(null);
  const loadingPhase = useSignal<"cv" | "questions">("cv");

  const [dragOver, setDragOver] = useState(false);

  const currentQuestion = () => questions.value[currentIndex.value];

  const getCalibration = (): CalibrationConfig => ({
    areas: calibrationMode.value === "libre" ? [] : selectedAreas.value,
    mode: calibrationMode.value,
  });

  const toggleArea = (area: CalibrationArea) => {
    if (calibrationMode.value === "libre") return;
    const current = selectedAreas.value;
    if (current.includes(area)) {
      const next = current.filter((a) => a !== area);
      selectedAreas.value = next.length ? next : [area];
    } else {
      selectedAreas.value = [...current, area];
    }
  };

  const setMode = (mode: CalibrationMode) => {
    calibrationMode.value = mode;
    if (mode === "libre") {
      selectedAreas.value = [];
    } else if (!selectedAreas.value.length) {
      selectedAreas.value = ["backend"];
    }
  };

  const startInterview = async (file: File) => {
    error.value = "";
    step.value = "loading";
    loadingPhase.value = "cv";
    cvFilename.value = file.name;

    try {
      // Fase 1: subir y analizar CV
      const cvResult = await uploadCv(file);
      profile.value = cvResult.candidate_profile;

      // Fase 2: generar preguntas
      loadingPhase.value = "questions";
      const qs = await generateQuestions(cvResult.candidate_profile, getCalibration());
      questions.value = Array.isArray(qs) ? qs : [];
      if (!questions.value.length) {
        throw new Error("No se generaron preguntas. Intenta de nuevo.");
      }
      currentIndex.value = 0;
      answers.value = {};
      answerHtml.value = "";
      answerText.value = "";
      step.value = "interview";
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Error inesperado";
      step.value = "upload";
    }
  };

  const handleFileSelect = (file: File) => {
    if (!isPdfFile(file)) {
      error.value = "Solo se aceptan archivos PDF.";
      return;
    }
    pendingFile.value = file;
    error.value = "";
  };

  const handleStart = () => {
    const file = pendingFile.value;
    if (!file) {
      error.value = "Selecciona un CV en PDF para continuar.";
      return;
    }
    if (calibrationMode.value === "areas" && !selectedAreas.value.length) {
      error.value = "Selecciona al menos un área de calibración o activa el modo libre.";
      return;
    }
    startInterview(file);
  };

  const saveCurrentAnswer = () => {
    const q = currentQuestion();
    if (!q) return false;
    const text = answerText.value.trim();
    if (!text) {
      error.value = "Responde la pregunta antes de continuar.";
      return false;
    }
    answers.value = { ...answers.value, [String(q.id)]: text };
    error.value = "";
    return true;
  };

  const goNext = () => {
    if (!saveCurrentAnswer()) return;
    if (currentIndex.value < questions.value.length - 1) {
      currentIndex.value += 1;
      const next = currentQuestion();
      const saved = next ? answers.value[String(next.id)] || "" : "";
      answerHtml.value = saved;
      answerText.value = saved;
    } else {
      submitInterview();
    }
  };

  const goPrev = () => {
    if (!saveCurrentAnswer()) return;
    if (currentIndex.value > 0) {
      currentIndex.value -= 1;
      const prev = currentQuestion();
      const saved = prev ? answers.value[String(prev.id)] || "" : "";
      answerHtml.value = saved;
      answerText.value = saved;
    }
  };

  const submitInterview = async () => {
    step.value = "evaluating";
    try {
      const result = await evaluateInterview({
        profile: profile.value!,
        answers: answers.value,
        questions: questions.value,
        cv_filename: cvFilename.value,
        calibration: getCalibration(),
      });
      evaluation.value = result.evaluation;
      interviewId.value = result.interview_id;
      step.value = "result";
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Error al evaluar";
      step.value = "interview";
    }
  };

  const reset = () => {
    step.value = "upload";
    profile.value = null;
    questions.value = [];
    evaluation.value = null;
    interviewId.value = null;
    pendingFile.value = null;
    error.value = "";
  };

  const progress = questions.value.length
    ? Math.round(((currentIndex.value + 1) / questions.value.length) * 100)
    : 0;

  const calibrationLabel =
    calibrationMode.value === "libre"
      ? "Modo libre (según CV)"
      : selectedAreas.value
          .map((a) => CALIBRATION_AREAS.find((c) => c.id === a)?.label || a)
          .join(", ");

  return (
    <div class="max-w-4xl mx-auto">
      {step.value === "upload" && (
        <div class="space-y-8">
          <div class="text-center space-y-3 border-b border-neutral-800 pb-8">
            <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-red-950/50 border border-red-900/50 text-red-400 text-xs font-semibold uppercase tracking-widest">
              Plataforma de Selección
            </div>
            <h1 class="text-4xl font-bold text-white tracking-tight">
              Entrevista de Trabajo
            </h1>
            <p class="text-neutral-400 max-w-2xl mx-auto leading-relaxed">
              Sube tu CV, calibra el enfoque de la entrevista y responde preguntas
              técnicas y de recursos humanos personalizadas con evaluación por IA.
            </p>
          </div>

          <section class="rounded-xl border border-neutral-800 bg-neutral-950 p-6 space-y-4">
            <div class="flex items-center justify-between">
              <h2 class="text-lg font-semibold text-white">Área de calibración</h2>
              <div class="flex rounded-lg overflow-hidden border border-neutral-700">
                <button
                  type="button"
                  onClick={() => setMode("areas")}
                  class={`px-4 py-2 text-xs font-semibold transition ${
                    calibrationMode.value === "areas"
                      ? "bg-red-600 text-white"
                      : "bg-neutral-900 text-neutral-400 hover:text-white"
                  }`}
                >
                  Por área
                </button>
                <button
                  type="button"
                  onClick={() => setMode("libre")}
                  class={`px-4 py-2 text-xs font-semibold transition ${
                    calibrationMode.value === "libre"
                      ? "bg-red-600 text-white"
                      : "bg-neutral-900 text-neutral-400 hover:text-white"
                  }`}
                >
                  Modo libre
                </button>
              </div>
            </div>

            {calibrationMode.value === "libre" ? (
              <div class="rounded-lg bg-neutral-900 border border-neutral-800 p-4">
                <p class="text-sm text-neutral-300 leading-relaxed">
                  La entrevista se calibrará automáticamente según tu CV: stack
                  tecnológico, experiencia y rol detectados. Incluye preguntas
                  técnicas y de recursos humanos adaptadas a tu perfil.
                </p>
              </div>
            ) : (
              <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {CALIBRATION_AREAS.map((area) => {
                  const selected = selectedAreas.value.includes(area.id);
                  return (
                    <button
                      key={area.id}
                      type="button"
                      onClick={() => toggleArea(area.id)}
                      class={`text-left rounded-lg border p-4 transition-all ${
                        selected
                          ? "border-red-600 bg-red-950/30 ring-1 ring-red-600"
                          : "border-neutral-800 bg-neutral-900 hover:border-neutral-600"
                      }`}
                    >
                      <div class="flex items-center gap-2 mb-1">
                        <span
                          class={`h-4 w-4 rounded border flex items-center justify-center text-xs ${
                            selected
                              ? "bg-red-600 border-red-600 text-white"
                              : "border-neutral-600"
                          }`}
                        >
                          {selected ? "✓" : ""}
                        </span>
                        <span class="font-semibold text-white text-sm">{area.label}</span>
                      </div>
                      <p class="text-xs text-neutral-500 pl-6">{area.description}</p>
                    </button>
                  );
                })}
              </div>
            )}
          </section>

          <section class="space-y-4">
            <label
              class={`flex flex-col items-center justify-center gap-4 rounded-xl border-2 border-dashed p-10 cursor-pointer transition-all ${
                dragOver
                  ? "border-red-500 bg-red-950/20"
                  : pendingFile.value
                  ? "border-red-600 bg-red-950/10"
                  : "border-neutral-700 bg-neutral-950 hover:border-red-700 hover:bg-neutral-900"
              }`}
              onDragOver={(e) => {
                e.preventDefault();
                setDragOver(true);
              }}
              onDragLeave={() => setDragOver(false)}
              onDrop={(e) => {
                e.preventDefault();
                setDragOver(false);
                const file = e.dataTransfer?.files?.[0];
                if (file) handleFileSelect(file);
              }}
            >
              <div class="h-16 w-16 rounded-full bg-neutral-900 border border-neutral-700 flex items-center justify-center text-3xl">
                📄
              </div>
              <div class="text-center space-y-1">
                <span class="text-lg font-semibold text-white block">
                  {pendingFile.value
                    ? pendingFile.value.name
                    : "Arrastra tu CV o haz clic para seleccionar"}
                </span>
                <span class="text-sm text-neutral-500">
                  PDF — soporta diseños gráficos, columnas e imágenes
                </span>
              </div>
              <input
                type="file"
                accept="application/pdf"
                class="hidden"
                onChange={(e) => {
                  const file = (e.target as HTMLInputElement).files?.[0];
                  if (file) handleFileSelect(file);
                }}
              />
            </label>

            <button
              type="button"
              onClick={handleStart}
              disabled={!pendingFile.value}
              class="w-full rounded-xl py-4 text-base font-bold bg-red-600 text-white hover:bg-red-700 disabled:opacity-40 disabled:cursor-not-allowed transition-all shadow-lg shadow-red-900/30"
            >
              Iniciar entrevista
            </button>
          </section>

          {error.value && (
            <p class="text-center text-red-400 bg-red-950/50 border border-red-900 rounded-lg py-3 px-4">
              {error.value}
            </p>
          )}
        </div>
      )}

      {step.value === "loading" && (
        <LoadingScreen
          key={loadingPhase.value}
          messages={loadingPhase.value === "cv" ? LOADING_MSGS_CV : LOADING_MSGS_CV}
          label={
            loadingPhase.value === "cv"
              ? `Procesando CV · Calibración: ${calibrationLabel}`
              : `Generando preguntas · Calibración: ${calibrationLabel}`
          }
        />
      )}

      {step.value === "interview" && currentQuestion() && (
        <div class="space-y-6">
          <div class="flex flex-wrap items-center justify-between gap-2 text-sm">
            <span class="text-neutral-400">
              Pregunta{" "}
              <span class="text-white font-bold">{currentIndex.value + 1}</span>
              {" "}de{" "}
              <span class="text-white font-bold">{questions.value.length}</span>
            </span>
            <div class="flex items-center gap-3">
              <span class="text-neutral-500 hidden sm:inline">
                {profile.value?.nombre || "Candidato"}
              </span>
              <span class="px-2 py-0.5 rounded text-xs font-medium bg-neutral-900 border border-neutral-700 text-neutral-400">
                {calibrationLabel}
              </span>
            </div>
          </div>

          <div class="h-1.5 rounded-full bg-neutral-800 overflow-hidden">
            <div
              class="h-full bg-red-600 transition-all duration-500 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>

          <div class="rounded-xl border border-neutral-800 bg-neutral-950 shadow-2xl overflow-hidden">
            <div class="border-b border-neutral-800 px-6 py-3 flex items-center justify-between bg-neutral-900/50">
              <span
                class={`text-xs uppercase tracking-wider font-bold ${
                  currentQuestion()!.type === "hr" ? "text-amber-400" : "text-red-400"
                }`}
              >
                {questionTypeLabel(currentQuestion()!.type)}
              </span>
              <span class="text-xs text-neutral-600">
                Responde con texto o dictado de voz
              </span>
            </div>
            <div class="p-6 space-y-6">
              <h2 class="text-xl font-semibold text-white leading-relaxed">
                {currentQuestion()!.question}
              </h2>

              <QuestionEditor
                key={currentQuestion()!.id}
                value={answerHtml.value}
                listening={listening.value}
                onListeningChange={(v) => (listening.value = v)}
                onChange={(html, text) => {
                  answerHtml.value = html;
                  answerText.value = text;
                }}
              />
            </div>
          </div>

          {error.value && (
            <p class="text-red-400 bg-red-950/50 border border-red-900 rounded-lg py-2 px-4 text-sm">
              {error.value}
            </p>
          )}

          <div class="flex justify-between gap-4 pt-2">
            <button
              type="button"
              onClick={goPrev}
              disabled={currentIndex.value === 0}
              class="rounded-lg px-6 py-3 text-sm font-semibold border border-neutral-700 text-neutral-300 disabled:opacity-30 hover:bg-neutral-900 hover:border-neutral-500 transition"
            >
              ← Anterior
            </button>
            <button
              type="button"
              onClick={goNext}
              class="rounded-lg px-8 py-3 text-sm font-bold bg-red-600 text-white hover:bg-red-700 transition shadow-lg shadow-red-900/20"
            >
              {currentIndex.value === questions.value.length - 1
                ? "Finalizar entrevista"
                : "Siguiente →"}
            </button>
          </div>
        </div>
      )}

      {step.value === "evaluating" && (
        <LoadingScreen
          messages={LOADING_MSGS_EVAL}
          label="Análisis técnico y de recursos humanos en curso"
        />
      )}

      {step.value === "result" && evaluation.value && (
        <div class="space-y-6">
          <div
            class={`rounded-xl p-8 text-center border-2 ${
              isPositiveVerdict(evaluation.value.veredicto)
                ? "bg-neutral-950 border-red-600"
                : "bg-neutral-950 border-neutral-700"
            }`}
          >
            <p class="text-xs uppercase tracking-widest font-bold text-red-500 mb-3">
              Resultado de la entrevista
            </p>
            <h2
              class={`text-5xl font-black mb-2 ${
                isPositiveVerdict(evaluation.value.veredicto)
                  ? "text-white"
                  : "text-neutral-400"
              }`}
            >
              {evaluation.value.veredicto}
            </h2>
            <p class="text-sm text-neutral-400 max-w-lg mx-auto mb-4">
              {isPositiveVerdict(evaluation.value.veredicto)
                ? "El candidato ha demostrado habilidades sólidas y consistentes con las competencias técnicas y profesionales requeridas para el rol."
                : "El candidato no alcanza el nivel mínimo requerido para las competencias técnicas y profesionales evaluadas en esta ocasión."}
            </p>
            <div class="flex justify-center gap-8 mt-4">
              <div>
                <p class="text-3xl font-bold text-white">
                  {evaluation.value.score_general ?? "—"}
                </p>
                <p class="text-xs text-neutral-500 uppercase mt-1">Puntaje general</p>
              </div>
              <div class="w-px bg-neutral-800" />
              <div>
                <p class="text-3xl font-bold text-red-500">
                  {evaluation.value.porcentaje_domino ?? "—"}%
                </p>
                <p class="text-xs text-neutral-500 uppercase mt-1">Dominio técnico</p>
              </div>
            </div>
            {interviewId.value && (
              <p class="text-xs text-neutral-600 mt-4">
                Entrevista #{interviewId.value} · {calibrationLabel}
              </p>
            )}
          </div>

          <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {[
              ["Backend", evaluation.value.score_backend],
              ["Frontend", evaluation.value.score_frontend],
              ["Bases de datos", evaluation.value.score_bases_datos],
              ["API REST", evaluation.value.score_api_rest],
              ["Python", evaluation.value.score_python],
              ["% Dominio", evaluation.value.porcentaje_domino],
            ].filter(([_, score]) => score !== null && score !== undefined)
             .map(([label, score]) => (
              <div
                key={label as string}
                class="rounded-lg bg-neutral-950 border border-neutral-800 p-4 text-center"
              >
                <p class="text-xs text-neutral-500 uppercase tracking-wide">{label}</p>
                <p class="text-2xl font-bold text-white mt-1">{score ?? "—"}</p>
              </div>
            ))}
          </div>

          {[
            ["Fortalezas", evaluation.value.fortalezas],
            ["Debilidades", evaluation.value.debilidades],
            ["Recomendaciones", evaluation.value.recomendaciones],
          ].map(([title, items]) => (
            <div
              key={title as string}
              class="rounded-lg bg-neutral-950 border border-neutral-800 p-5"
            >
              <h3 class="font-bold text-white mb-3 flex items-center gap-2">
                <span class="h-1 w-4 bg-red-600 rounded" />
                {title}
              </h3>
              <ul class="space-y-2">
                {(items as string[] | undefined)?.map((item) => (
                  <li
                    key={item}
                    class="text-neutral-400 text-sm pl-4 border-l border-neutral-800"
                  >
                    {item ? item.charAt(0).toUpperCase() + item.slice(1) : ""}
                  </li>
                )) || <li class="text-neutral-600">—</li>}
              </ul>
            </div>
          ))}

          <div class="flex gap-4 justify-center pt-4">
            <button
              type="button"
              onClick={reset}
              class="rounded-lg px-8 py-3 bg-red-600 text-white font-bold hover:bg-red-700 transition"
            >
              Nueva entrevista
            </button>
            <a
              href="/Entrevista/list"
              class="rounded-lg px-8 py-3 border border-neutral-700 text-neutral-300 font-semibold hover:bg-neutral-900 hover:border-neutral-500 transition"
            >
              Ver historial
            </a>
          </div>
        </div>
      )}
    </div>
  );
}