import { define } from "../utils.ts";

export default define.page(function App({ Component }) {
  return (
    <html lang="es">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>TM Selección — Entrevistas</title>
      </head>
      <body class="antialiased text-neutral-100 bg-black">
        <Component />
      </body>
    </html>
  );
});
