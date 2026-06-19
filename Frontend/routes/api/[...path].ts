import { define } from "../../utils.ts";
import { proxyToFlask } from "../../lib/flaskProxy.ts";

export const handler = define.handlers(async (ctx) => {
  const rawPath = ctx.params.path;
  const apiPath = Array.isArray(rawPath) ? rawPath.join("/") : (rawPath ?? "");
  return await proxyToFlask(ctx.req, apiPath);
});
