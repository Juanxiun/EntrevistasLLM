import { d as define, b as a, u, a as InterviewWizard, H as Head } from "../server-entry.mjs";
const $$_tpl_1 = ['<div class="min-h-screen bg-gradient-to-br from-slate-100 via-blue-50 to-slate-100">', '<header class="border-b border-slate-200 bg-white/80 backdrop-blur sticky top-0 z-10"><div class="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between"><span class="font-bold text-slate-800">TM Entrevistas</span><nav class="flex gap-4 text-sm">', "", '</nav></div></header><main class="max-w-5xl mx-auto px-4 py-10">', "</main></div>"];
const index = define.page(function Home() {
  return a($$_tpl_1, u(Head, {
    children: u("title", {
      children: "Entrevista Técnica — Ing. Sistemas"
    })
  }), u("a", {
    href: "/",
    class: "text-blue-600 font-medium",
    children: "Nueva entrevista"
  }), u("a", {
    href: "/Entrevista/list",
    class: "text-slate-600 hover:text-slate-900",
    children: "Listado"
  }), u(InterviewWizard, null));
});
const routeCss = null;
const css = routeCss;
const config = void 0;
const handler = void 0;
const handlers = void 0;
const _freshRoute___index = index;
export {
  config,
  css,
  _freshRoute___index as default,
  handler,
  handlers
};
