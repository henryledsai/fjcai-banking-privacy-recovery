import fs from "node:fs";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";
import Ajv from "ajv/dist/2020.js";
import { adapt } from "./research.mjs";

const original = "../runs/final_research_c6";
const local = "evidence";
const root = fs.existsSync(original) ? original : local;
const copy = new Map();
function read(file, hash, csv = false) {
  const bytes = fs.readFileSync(root + "/" + file);
  assert.equal(
    createHash("sha256").update(bytes).digest("hex"),
    hash,
    file + ": SHA-256 mismatch",
  );
  copy.set(file, bytes);
  if (csv) {
    const text = bytes.toString().trim();
    assert(!text.includes('"'));
    const [first, ...lines] = text.split(/\r?\n/);
    const keys = first.split(",");
    return lines.map((line) => {
      const values = line.split(",");
      assert.equal(keys.length, values.length);
      return Object.fromEntries(keys.map((key, i) => [key, values[i]]));
    });
  }
  return JSON.parse(bytes.toString(), (k, v) => {
    if (typeof v === "number") assert(Number.isFinite(v), k);
    return v;
  });
}
const { version, files } = read(
  "manifest.json",
  "b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3",
);
assert.equal(version, "C6.1.0");
const get = (file) => read(file, files[file]);
const audit = get("audit/audit.json");
assert.equal(audit.version, version);
assert.equal(audit.status, "PASS_WITH_LIMITATIONS");
const ajv = new Ajv({ strict: true, allowUnionTypes: true });
const data = {};
for (const file of Object.keys(files).filter((f) =>
  /^dashboard\/\w+\.json$/.test(f),
)) {
  const schema = get(file.replace(".json", ".schema.json"));
  const value = get(file);
  const validate = ajv.compile(schema);
  assert(validate(value), file + " " + ajv.errorsText(validate.errors));
  assert.equal(value.version, version);
  assert.equal(file, "dashboard/" + value.topic + ".json");
  assert(value.scope.trim());
  data[value.topic] = value;
}
assert.equal(Object.keys(data).length, 13);
import { project } from "./project.mjs";
import { inference } from "./inference.mjs";
import { explore } from "./d5.mjs";
import { auditIndex } from "./audit.mjs";
const projected = {
  ...auditIndex(data, files),
  ...explore(data, (name) => {
    const file = "data/" + name + ".csv";
    return read(file, files[file], true);
  }),
  ...project(data),
  inference: inference(data, root, copy),
};
const result = {
  ...adapt(data, audit),
  v1Fields: projected.pipeline.counts[0],
};
if (root !== local)
  for (const [name, bytes] of copy) {
    fs.mkdirSync(local + "/" + name.split("/").slice(0, -1).join("/"), {
      recursive: true,
    });
    fs.writeFileSync(local + "/" + name, bytes);
  }
fs.mkdirSync("src/lib/data", { recursive: true });
for (const [name, value] of Object.entries(projected))
  fs.writeFileSync(
    "src/lib/data/" + name + ".json",
    JSON.stringify(value) + "\n",
  );
fs.writeFileSync(
  "src/lib/data/overview.json",
  JSON.stringify(result, null, 2) + "\n",
);
console.log(
  "C6.1.0 • 13/13 verified • " +
    result.combinations +
    " B4 • " +
    result.pairs +
    " pairs",
);
