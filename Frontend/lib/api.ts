const API_BASE = "/api";

export type CalibrationArea =
  | "frontend"
  | "backend"
  | "fullstack"
  | "ciencia_datos"
  | "bases_datos";

export type CalibrationMode = "areas" | "libre";

export const CALIBRATION_AREAS: {
  id: CalibrationArea;
  label: string;
  description: string;
}[] = [
  { id: "frontend",      label: "Frontend",        description: "HTML, CSS, JS, React, UI/UX" },
  { id: "backend",       label: "Backend",          description: "APIs, servidores, Python, Node" },
  { id: "fullstack",     label: "Full Stack",       description: "Desarrollo web completo" },
  { id: "ciencia_datos", label: "Ciencia de Datos", description: "ML, estadística, Python" },
  { id: "bases_datos",   label: "Bases de Datos",   description: "SQL, NoSQL, modelado" },
];

export interface CandidateProfile {
  nombre?: string;
  titulo?: string;
  experiencia?: string;
  años_experiencia?: string | number;
  stack_tecnologico?: string[];
  backend?: string[];
  frontend?: string[];
  bases_datos?: string[];
  resumen?: string;
  [key: string]: unknown;
}

export interface Question {
  id: number;
  question: string;
  type?: "technical" | "hr";
}

export interface Evaluation {
  score_general?: number;
  score_backend?: number;
  score_frontend?: number;
  score_bases_datos?: number;
  score_api_rest?: number;
  score_python?: number;
  porcentaje_domino?: number;
  areas_dominio?: string[];
  areas_mejorar?: string[];
  fortalezas?: string[];
  debilidades?: string[];
  recomendaciones?: string[];
  veredicto?: string;
}

export interface InterviewSummary {
  id: number;
  nombre: string;
  titulo: string;
  score_general: number | null;
  veredicto: string;
  created_at: string | null;
}

export interface CalibrationConfig {
  areas: CalibrationArea[];
  mode: CalibrationMode;
}

// ─── helpers ────────────────────────────────────────────────────────────────

async function parseError(res: Response): Promise<string> {
  const text = await res.text().catch(() => "");
  if (text) {
    try {
      const data = JSON.parse(text) as { error?: string; message?: string };
      return data.error || data.message || text.slice(0, 200);
    } catch {
      return text.slice(0, 200);
    }
  }
  return `Error ${res.status}: ${res.statusText}`;
}

function stripHtml(html: string): string {
  if (!html) return "";
  const tmp = document.createElement("div");
  tmp.innerHTML = html;
  return (tmp.textContent || tmp.innerText || "").trim();
}

function profileToFormData(form: FormData, profile: CandidateProfile) {
  form.append("profile", JSON.stringify(profile));
  if (profile.nombre) form.append("name", String(profile.nombre));
  const exp = profile.años_experiencia ?? profile.experiencia;
  if (exp) form.append("experience", String(exp));
  const skills =
    profile.stack_tecnologico?.join(",") ||
    [...(profile.backend || []), ...(profile.frontend || [])].join(",");
  if (skills) form.append("skills", skills);
}

function calibrationToFormData(form: FormData, calibration: CalibrationConfig) {
  form.append("calibration_areas", JSON.stringify(calibration.areas));
  form.append("calibration_mode", calibration.mode);
}

export function isPdfFile(file: File): boolean {
  return (
    file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf")
  );
}

/**
 * fetch sin timeout propio: el timeout lo gestiona el proxy (10 min).
 * El navegador moderno no tiene timeout por defecto en fetch, así que
 * las requests largas de Ollama esperan correctamente.
 */
async function apiFetch(input: RequestInfo, init?: RequestInit): Promise<Response> {
  const res = await fetch(input, init);
  return res;
}

// ─── API calls ───────────────────────────────────────────────────────────────

/** Paso 1: subir CV (form-data, campo file) */
export async function uploadCv(file: File) {
  const form = new FormData();
  form.append("file", file, file.name);

  const res = await apiFetch(`${API_BASE}/cv/upload`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) throw new Error(await parseError(res));

  return res.json() as Promise<{
    candidate_profile: CandidateProfile;
    cv_text_snippet: string;
    cv_chars: number;
  }>;
}

/** Paso 2: generar preguntas (form-data como Postman) */
export async function generateQuestions(
  profile: CandidateProfile,
  calibration: CalibrationConfig,
) {
  const form = new FormData();
  profileToFormData(form, profile);
  calibrationToFormData(form, calibration);

  const res = await apiFetch(`${API_BASE}/interview/generate`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) throw new Error(await parseError(res));
  const data = await res.json();
  return (data.questions || []) as Question[];
}

/** Paso 3: evaluar respuestas (form-data con q1, q2, ...) */
export async function evaluateInterview(payload: {
  profile: CandidateProfile;
  answers: Record<string, string>;
  questions: Question[];
  cv_filename?: string;
  calibration: CalibrationConfig;
}) {
  const form = new FormData();
  profileToFormData(form, payload.profile);
  calibrationToFormData(form, payload.calibration);
  form.append("questions", JSON.stringify(payload.questions));

  if (payload.cv_filename) {
    form.append("cv_filename", payload.cv_filename);
  }

  for (const [id, answer] of Object.entries(payload.answers)) {
    const text = stripHtml(answer);
    if (text) form.append(`q${id}`, text);
  }

  const res = await apiFetch(`${API_BASE}/interview/evaluate`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) throw new Error(await parseError(res));

  return res.json() as Promise<{
    evaluation: Evaluation;
    interview_id: number;
  }>;
}

export async function listInterviews() {
  const res = await apiFetch(`${API_BASE}/interview/list`);
  if (!res.ok) throw new Error(await parseError(res));
  const data = await res.json();
  return (data.interviews || []) as InterviewSummary[];
}

export function exportInterviewPdf(id: number) {
  window.open(`${API_BASE}/interview/${id}/export`, "_blank");
}