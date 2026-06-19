import { useEffect, useRef } from "preact/hooks";
import { useSignal } from "@preact/signals";

interface QuestionEditorProps {
  value: string;
  onChange: (html: string, text: string) => void;
  placeholder?: string;
}

interface QuillInstance {
  root: { innerHTML: string };
  on: (event: string, handler: () => void) => void;
  getText: () => string;
  setText: (text: string) => void;
  getLength: () => number;
  insertText: (index: number, text: string) => void;
  deleteText: (index: number, length: number) => void;
}

interface SpeechRecognitionResultItem {
  isFinal: boolean;
  0: { transcript: string };
}

interface SpeechRecognitionEvent {
  resultIndex: number;
  results: ArrayLike<SpeechRecognitionResultItem>;
}

interface SpeechRecognitionInstance {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: SpeechRecognitionEvent) => void) | null;
  onerror: ((event: { error?: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type SpeechRecognitionCtor = new () => SpeechRecognitionInstance;

interface SpeechWindow extends Window {
  SpeechRecognition?: SpeechRecognitionCtor;
  webkitSpeechRecognition?: SpeechRecognitionCtor;
}

interface QuestionEditorFullProps extends QuestionEditorProps {
  listening: boolean;
  onListeningChange: (listening: boolean) => void;
}

export default function QuestionEditor({
  value,
  onChange,
  placeholder = "Escribe tu respuesta o usa el micrófono para dictar...",
  listening,
  onListeningChange,
}: QuestionEditorFullProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const quillRef = useRef<QuillInstance | null>(null);
  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null);
  const onChangeRef = useRef(onChange);
  const baseTextRef = useRef("");
  const finalTranscriptRef = useRef("");
  const liveTranscript = useSignal("");
  const speechError = useSignal("");

  useEffect(() => {
    onChangeRef.current = onChange;
  }, [onChange]);

  useEffect(() => {
    if (typeof document === "undefined" || !containerRef.current || quillRef.current) {
      return;
    }

    let cancelled = false;

    const initQuill = async () => {
      const { default: Quill } = await import("quill");

      if (cancelled || !containerRef.current || quillRef.current) return;

      const quill = new Quill(containerRef.current, {
        theme: "snow",
        placeholder,
        modules: {
          toolbar: [
            ["bold", "italic", "underline"],
            [{ list: "ordered" }, { list: "bullet" }],
            ["code-block"],
            ["clean"],
          ],
        },
      }) as QuillInstance;

      quill.on("text-change", () => {
        const text = quill.getText().trim();
        onChangeRef.current(quill.root.innerHTML, text);
        if (!listening) {
          baseTextRef.current = text ? `${text} ` : "";
        }
      });

      if (value) {
        quill.root.innerHTML = value;
        baseTextRef.current = quill.getText().trim() ? `${quill.getText().trim()} ` : "";
      }

      quillRef.current = quill;
    };

    initQuill();

    return () => {
      cancelled = true;
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      quillRef.current = null;
    };
  }, []);

  useEffect(() => {
    const quill = quillRef.current;
    if (!quill) return;
    const currentText = quill.getText().trim();
    if (currentText === "" && value) {
      quill.root.innerHTML = value;
      baseTextRef.current = quill.getText().trim() ? `${quill.getText().trim()} ` : "";
    }
  }, [value]);

  const updateEditorText = (displayText: string) => {
    const quill = quillRef.current;
    if (!quill) return;
    quill.setText(displayText);
    onChangeRef.current(quill.root.innerHTML, displayText.trim());
  };

  const toggleListening = () => {
    if (typeof window === "undefined") return;

    const win = globalThis as unknown as SpeechWindow;
    const SpeechRecognition = win.SpeechRecognition || win.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      speechError.value =
        "Tu navegador no soporta reconocimiento de voz. Usa Chrome o Edge.";
      return;
    }

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      recognitionRef.current = null;
      onListeningChange(false);
      liveTranscript.value = "";
      return;
    }

    speechError.value = "";
    const quill = quillRef.current;
    const existing = quill?.getText().trim() || "";
    baseTextRef.current = existing ? `${existing} ` : "";
    finalTranscriptRef.current = "";
    liveTranscript.value = "";

    const recognition = new SpeechRecognition();
    recognition.lang = "es-ES";
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onresult = (event: SpeechRecognitionEvent) => {
      let interim = "";

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i];
        const transcript = result[0].transcript;
        if (result.isFinal) {
          finalTranscriptRef.current += `${transcript} `;
        } else {
          interim += transcript;
        }
      }

      liveTranscript.value = interim;
      const display = `${baseTextRef.current}${finalTranscriptRef.current}${interim}`.trim();
      updateEditorText(display);
    };

    recognition.onerror = (event) => {
      if (event.error !== "aborted" && event.error !== "no-speech") {
        speechError.value = `Error de micrófono: ${event.error || "desconocido"}`;
      }
      onListeningChange(false);
      liveTranscript.value = "";
    };

    recognition.onend = () => {
      if (finalTranscriptRef.current) {
        baseTextRef.current = `${baseTextRef.current}${finalTranscriptRef.current}`.trim();
        if (baseTextRef.current) baseTextRef.current += " ";
      }
      finalTranscriptRef.current = "";
      liveTranscript.value = "";
      onListeningChange(false);
      recognitionRef.current = null;
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
      onListeningChange(true);
    } catch {
      speechError.value = "No se pudo iniciar el micrófono. Verifica los permisos.";
    }
  };

  return (
    <div class="space-y-4">
      <div class="rounded-lg border border-neutral-700 bg-neutral-900 overflow-hidden">
        <div ref={containerRef} class="min-h-[200px] quill-dark" />
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={toggleListening}
          class={`inline-flex items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold transition-all ${
            listening
              ? "bg-red-600 text-white hover:bg-red-700 ring-2 ring-red-400 ring-offset-2 ring-offset-black animate-pulse"
              : "bg-white text-black border border-neutral-300 hover:border-red-600 hover:text-red-600"
          }`}
        >
          <span class={`text-lg ${listening ? "animate-bounce" : ""}`}>
            {listening ? "⏹" : "🎤"}
          </span>
          {listening ? "Detener dictado" : "Dictar respuesta"}
        </button>

        {listening && (
          <span class="inline-flex items-center gap-2 text-sm text-red-400 font-medium">
            <span class="h-2 w-2 rounded-full bg-red-500 animate-ping" />
            Escuchando...
          </span>
        )}
      </div>

      {(listening || liveTranscript.value) && (
        <div class="rounded-lg border border-red-900/50 bg-neutral-950 p-4 space-y-2">
          <p class="text-xs font-semibold uppercase tracking-wider text-red-500">
            Transcripción en vivo
          </p>
          <p class="text-sm text-neutral-200 leading-relaxed min-h-[2.5rem]">
            {liveTranscript.value || (
              <span class="text-neutral-500 italic">Habla ahora, tu voz aparecerá aquí...</span>
            )}
          </p>
        </div>
      )}

      {speechError.value && (
        <p class="text-sm text-red-400 bg-red-950/50 border border-red-900 rounded-lg px-4 py-2">
          {speechError.value}
        </p>
      )}
    </div>
  );
}
