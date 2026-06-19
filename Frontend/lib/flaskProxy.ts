const FLASK_API_URL = "http://127.0.0.1:5001";

const TIMEOUT_MS = 10 * 60 * 1000;

export async function proxyToFlask(request: Request, apiPath: string): Promise<Response> {
  const incomingUrl = new URL(request.url);
  const targetUrl = `${FLASK_API_URL}/api/${apiPath}${incomingUrl.search}`;

  const headers = new Headers();
  for (const [key, value] of request.headers.entries()) {
    const lower = key.toLowerCase();
    if (
      lower === "host" ||
      lower === "connection" ||
      lower === "keep-alive" ||
      lower === "proxy-connection" ||
      lower === "transfer-encoding" ||
      lower === "te" ||
      lower === "trailer" ||
      lower === "upgrade" ||
      lower === "content-length"
    ) {
      continue;
    }
    headers.set(key, value);
  }

  const hasBody = request.method !== "GET" && request.method !== "HEAD";

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), TIMEOUT_MS);

  try {
    const body = hasBody ? await request.arrayBuffer() : undefined;

    if (body !== undefined && body.byteLength > 0) {
      headers.set("content-length", body.byteLength.toString());
    } else {
      headers.delete("content-length");
    }

    const response = await fetch(targetUrl, {
      method: request.method,
      headers,
      body: body && body.byteLength > 0 ? body : undefined,
      signal: controller.signal,
    });

    const responseHeaders = new Headers();
    for (const [key, value] of response.headers.entries()) {
      const lower = key.toLowerCase();
      // Omitir hop-by-hop en la respuesta también
      if (lower === "transfer-encoding" || lower === "connection") continue;
      responseHeaders.set(key, value);
    }

    return new Response(response.body, {
      status: response.status,
      statusText: response.statusText,
      headers: responseHeaders,
    });
  } catch (err) {
    clearTimeout(timeoutId);
    if (err instanceof Error && err.name === "AbortError") {
      return new Response(
        JSON.stringify({ error: "El servidor LLM tardó demasiado. Intenta con un CV más corto o reinicia Ollama." }),
        { status: 504, headers: { "Content-Type": "application/json" } },
      );
    }
    return new Response(
      JSON.stringify({ error: `Error de proxy: ${err instanceof Error ? err.message : String(err)}` }),
      { status: 502, headers: { "Content-Type": "application/json" } },
    );
  } finally {
    clearTimeout(timeoutId);
  }
}