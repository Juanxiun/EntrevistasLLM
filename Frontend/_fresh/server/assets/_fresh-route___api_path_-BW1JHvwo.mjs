import { d as define } from "../server-entry.mjs";
const FLASK_API_URL = Deno.env.get("FLASK_API_URL") ?? "http://127.0.0.1:5001";
async function proxyToFlask(request, apiPath) {
  const incomingUrl = new URL(request.url);
  const targetUrl = `${FLASK_API_URL}/api/${apiPath}${incomingUrl.search}`;
  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.delete("connection");
  const hasBody = request.method !== "GET" && request.method !== "HEAD";
  const response = await fetch(targetUrl, {
    method: request.method,
    headers,
    body: hasBody ? await request.arrayBuffer() : void 0
  });
  const responseHeaders = new Headers(response.headers);
  responseHeaders.delete("transfer-encoding");
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers: responseHeaders
  });
}
const handler$1 = define.handlers(async (ctx) => {
  const rawPath = ctx.params.path;
  const apiPath = Array.isArray(rawPath) ? rawPath.join("/") : rawPath ?? "";
  return await proxyToFlask(ctx.req, apiPath);
});
const routeCss = null;
const css = routeCss;
const config = void 0;
const handler = handler$1;
const handlers = void 0;
const _freshRoute___api_path_ = void 0;
export {
  config,
  css,
  _freshRoute___api_path_ as default,
  handler,
  handlers
};
