import { d as define, b as a, u, I as InterviewList, H as Head } from "../server-entry.mjs";
const $$_tpl_1 = ['<div class="min-h-screen bg-gradient-to-br from-slate-100 via-slate-50 to-blue-50">', '<header class="border-b border-slate-200 bg-white/80 backdrop-blur sticky top-0 z-10"><div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between"><span class="font-bold text-slate-800">TM Entrevistas</span><nav class="flex gap-4 text-sm">', "", '</nav></div></header><main class="max-w-6xl mx-auto px-4 py-10 space-y-6"><div><h1 class="text-3xl font-bold text-slate-800">Entrevistas realizadas</h1><p class="text-slate-600 mt-1">Todos los candidatos que completaron una entrevista con su calificación de IA.</p></div>', "</main></div>"];
const list = define.page(function EntrevistaList() {
  return a($$_tpl_1, u(Head, {
    children: u("title", {
      children: "Entrevistas realizadas"
    })
  }), u("a", {
    href: "/",
    class: "text-slate-600 hover:text-slate-900",
    children: "Nueva entrevista"
  }), u("a", {
    href: "/Entrevista/list",
    class: "text-blue-600 font-medium",
    children: "Listado"
  }), u(InterviewList, null));
});
const routeCss = null;
const css = routeCss;
const config = void 0;
const handler = void 0;
const handlers = void 0;
const _freshRoute___Entrevista_list = list;
export {
  config,
  css,
  _freshRoute___Entrevista_list as default,
  handler,
  handlers
};
