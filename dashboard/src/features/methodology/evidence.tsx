"use client";
import {
  createContext,
  useState,
  useRef,
  useEffect,
  useContext,
  type ReactNode,
} from "react";
import { BookOpenCheck, X } from "lucide-react";
import catalog from "@/lib/data/catalog.json";
import { number } from "@/lib/formatting";
import { Button } from "@/components/ui/button";
const openRecord = createContext<((id: string) => void) | null>(null);
export function Cite({ id, children }: { id: string; children: ReactNode }) {
  const open = useContext(openRecord);
  return (
    <button
      type="button"
      className="cite6"
      data-record={id}
      title="Xem bằng chứng"
      onClick={() => open?.(id)}
    >
      {children}
    </button>
  );
}
export function EvidenceProvider({ children }: { children: ReactNode }) {
  const [id, set] = useState("");
  return (
    <openRecord.Provider value={set}>
      {children}
      {id && <Evidence id={id} close={() => set("")} />}
    </openRecord.Provider>
  );
}
export function EvidenceButton() {
  const open = useContext(openRecord);
  return (
    <Button
      variant="ghost"
      title="Tra cứu bằng chứng"
      aria-label="Tra cứu bằng chứng"
      onClick={() => open?.("rows")}
      className="evLaunch"
    >
      <BookOpenCheck />
      <span>Bằng chứng</span>
    </Button>
  );
}
const val = (s: string) =>
  Number.isFinite(Number(s))
    ? number(Number(s), Number.isInteger(Number(s)) ? 0 : 9)
    : s;
const title = (x: (typeof catalog)[number]) =>
  [x.phase, x.target, x.method || x.model, x.condition, x.metric, x.sample]
    .filter(Boolean)
    .join(" · ");
function Evidence({ id, close }: { id: string; close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [query, search] = useState(""),
    [key, pick] = useState(id);
  const matches = catalog.filter((x) =>
    query
      .trim()
      .toLowerCase()
      .split(/\s+/)
      .every((t) =>
        (title(x) + " " + x.file + " " + x.key).toLowerCase().includes(t),
      ),
  );
  const x =
    matches.find((r) => r.id === key) ?? (query ? matches[0] : undefined);
  useEffect(() => {
    const el = ref.current!;
    if (!el.open) el.showModal();
  }, []);
  return (
    <dialog className="ev6" ref={ref} aria-labelledby="evTitle" onClose={close}>
      <div className="evHead">
        <h2 id="evTitle">Bằng chứng nghiên cứu</h2>
        <button
          aria-label="Đóng bằng chứng"
          onClick={() => ref.current?.close()}
        >
          <X />
        </button>
      </div>
      <label>
        Tìm theo đích, mô hình, chỉ số hoặc tệp
        <input
          type="text"
          inputMode="search"
          value={query}
          onChange={(e) => search(e.target.value)}
          placeholder="Ví dụ: balance HGB"
        />
      </label>
      <label>
        Bản ghi · {matches.length} / {catalog.length}
        <select
          disabled={!matches.length}
          value={x?.id ?? ""}
          onChange={(e) => pick(e.target.value)}
        >
          {matches.map((r) => (
            <option key={r.id} value={r.id}>
              {title(r)}
            </option>
          ))}
        </select>
      </label>
      {!x ? (
        <p role="status">Không tìm thấy. Hãy thử ít từ khóa hơn.</p>
      ) : (
        <>
          <div className="evValue">
            <span>
              {x.phase} · {x.metric}
            </span>
            <h2>{val(x.value)}</h2>
            {x.ci && <p>CI 95% · {x.ci.split("|").map(val).join(" đến ")}</p>}
          </div>
          <dl>
            {[
              ["Phạm vi", x.scope],
              ["Đích", x.target],
              ["Mô hình", x.model],
              ["Phương pháp", x.method || x.model],
              ["Pooling", x.pool],
              ["Điều kiện", x.condition],
              ["Seed / fold", x.sample],
              ["Giao thức", x.protocol],
              [
                "Bootstrap",
                x.bootstrap
                  ? number(x.bootstrap) + " lượt"
                  : "Không có CI riêng",
              ],
              ["Nguồn", x.file + ".json"],
              ["Khóa", x.key],
              ["Giá trị gốc", x.value],
              ["SHA-256", x.hash],
            ].map(([a, b]) => (
              <div key={a}>
                <dt>{a}</dt>
                <dd>{b || "Không áp dụng"}</dd>
              </div>
            ))}
          </dl>
          <p>
            JSON trong evidence/dashboard · Đã kiểm SHA-256 và schema khi dựng
            bản phát hành.
          </p>
          {x.origin && (
            <p>
              Tham chiếu manifest lịch sử · Tệp ngoài gói
              <br />
              {x.origin}
            </p>
          )}
          <p>
            Dữ liệu từng dòng, trọng số và chỉ mục phân hoạch không có trong
            gói.
          </p>
          <div className="notice">
            {x.note} Dữ liệu tổng hợp. PASS_WITH_LIMITATIONS.
          </div>
        </>
      )}
    </dialog>
  );
}
