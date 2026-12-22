import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
const mime = {
  ".html": "text/html; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".js": "text/javascript",
  ".css": "text/css",
  ".woff2": "font/woff2",
  ".json": "application/json",
  ".svg": "image/svg+xml",
};
export function serve(port) {
  const root = fs.realpathSync("out");
  const server = http.createServer((req, res) => {
    try {
      if (
        ![
          "127.0.0.1:" + server.address().port,
          "localhost:" + server.address().port,
        ].includes(req.headers.host)
      )
        throw Error();
      let name = decodeURIComponent(
        new URL(req.url, "http://localhost").pathname,
      );
      if (name.endsWith("/")) name += "index.html";
      if (/[:\\]/.test(name) || !["GET", "HEAD"].includes(req.method))
        throw Error();
      const file = fs.realpathSync(path.join(root, name));
      if (!file.startsWith(root + path.sep) || !fs.statSync(file).isFile())
        throw Error();
      res.writeHead(200, {
        "Content-Type": mime[path.extname(file)] || "application/octet-stream",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
      });
      fs.createReadStream(file).pipe(res);
    } catch {
      res.writeHead(404);
      res.end();
    }
  });
  return server.listen(port, "127.0.0.1");
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = Number(process.argv[2] || 4173);
  serve(port).on("listening", () =>
    console.log("http://127.0.0.1:" + port + "/"),
  );
}
