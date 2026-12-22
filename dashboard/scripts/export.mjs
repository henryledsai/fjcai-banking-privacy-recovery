import fs from "node:fs";
import path from "node:path";
// Next's Windows export nests segment payloads. Keep flat prefetch URLs portable.
for (const f of fs.readdirSync("out", { recursive: true })) {
  const parts = f.split(path.sep);
  const idx = parts.findIndex((p) => p.startsWith("__next."));
  if (idx < 0 || idx === parts.length - 1 || !f.endsWith(".txt")) continue;
  const alias = path.join(
    "out",
    ...parts.slice(0, idx),
    parts.slice(idx).join("."),
  );
  if (!fs.existsSync(alias)) fs.copyFileSync(path.join("out", f), alias);
}
