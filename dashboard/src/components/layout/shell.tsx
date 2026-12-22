"use client";
import { useState, useEffect, createContext } from "react";
import { usePathname } from "next/navigation";
import {
  EvidenceProvider,
  EvidenceButton,
} from "@/features/methodology/evidence";
import Link from "next/link";
import {
  LayoutDashboard,
  Workflow,
  ChartColumnBig,
  ScanSearch,
  Scale,
  ShieldAlert,
  BookOpenText,
  PanelLeft,
  Sun,
  Moon,
  Maximize,
  Minimize,
  DatabaseZap,
  ChevronRight,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { links } from "@/lib/navigation";
import data from "@/lib/data/overview.json";
const icons = [
  LayoutDashboard,
  Workflow,
  ChartColumnBig,
  ScanSearch,
  Scale,
  ShieldAlert,
  BookOpenText,
];
export const Presentation = createContext(false);
export const Theme = createContext(false);
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname().split("/")[1];
  const [dark, setDark] = useState(false),
    [small, collapse] = useState(false),
    [present, show] = useState(false),
    [open, menu] = useState(false);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !document.querySelector("dialog[open]")) {
        show(false);
        menu(false);
      }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, []);
  return (
    <Presentation.Provider value={present}>
      <Theme.Provider value={dark}>
        <div
          className={[
            "shell",
            dark ? "dark" : "",
            present ? "present" : "",
            small ? "compact" : "",
            open ? "open" : "",
          ].join(" ")}
        >
          {open && (
            <button
              aria-label="Đóng menu"
              className="shade"
              onClick={() => menu(false)}
            />
          )}
          <aside>
            <Link href="/" className="brand" onClick={() => menu(false)}>
              <svg
                width="36"
                height="40"
                viewBox="0 0 36 40"
                fill="none"
                aria-hidden
              >
                <path
                  d="M18 2 33 8v12q0 10-15 18Q3 30 3 20V8Z"
                  stroke="#4be3cc"
                  strokeWidth="2.6"
                />
                <path
                  d="m9 15 9-5 9 5M11 18v6m7-6v10m7-10v6"
                  stroke="white"
                  strokeWidth="3"
                  strokeLinecap="round"
                />
              </svg>
              <span>
                BankPrivacy <b>Lab</b>
              </span>
            </Link>
            <nav aria-label="Các màn hình">
              {links.map(([route, name], i) => {
                const Icon = icons[i];
                return (
                  <div key={route}>
                    {[0, 2, 6].includes(i) && (
                      <small>
                        {i === 0
                          ? "Nghiên cứu"
                          : i === 2
                            ? "Phân tích"
                            : "Tài liệu"}
                      </small>
                    )}
                    <Link
                      title={name}
                      aria-label={name}
                      href={"/" + route + (route ? "/" : "")}
                      aria-current={route === path ? "page" : undefined}
                      onClick={() => menu(false)}
                    >
                      <Icon size={19} />
                      <span>{name}</span>
                    </Link>
                  </div>
                );
              })}
            </nav>
            <footer>
              <DatabaseZap size={20} />
              <span>
                Dữ liệu tổng hợp<small>v1.0.0 · Chỉ đọc</small>
              </span>
            </footer>
          </aside>
          <EvidenceProvider>
            <a className="skip6" href="#content">
              Đến nội dung
            </a>
            <main>
              <header>
                <Button
                  variant="ghost"
                  size="icon"
                  aria-label="Điều hướng"
                  onClick={() =>
                    window.matchMedia("(max-width: 960px)").matches
                      ? menu(!open)
                      : collapse(!small)
                  }
                >
                  <PanelLeft />
                </Button>
                <div className="crumb">
                  Dashboard <ChevronRight size={15} />
                  <strong>{links.find((l) => l[0] === path)?.[1]}</strong>
                </div>
                <span className="version">{data.version}</span>
                <EvidenceButton />
                <Button
                  title={dark ? "Chế độ sáng" : "Chế độ tối"}
                  variant="ghost"
                  size="icon"
                  aria-label="Đổi giao diện"
                  onClick={() => setDark(!dark)}
                >
                  {dark ? <Sun /> : <Moon />}
                </Button>
                <Button
                  variant="ghost"
                  className="mode"
                  aria-label="Trình chiếu"
                  aria-pressed={present}
                  onClick={() => {
                    menu(false);
                    show(!present);
                  }}
                >
                  {present ? <Minimize /> : <Maximize />}
                  <span>{present ? "Thoát trình chiếu" : "Trình chiếu"}</span>
                </Button>
              </header>
              <div className="page" id="content" tabIndex={-1}>
                {children}
              </div>
            </main>
          </EvidenceProvider>
        </div>
      </Theme.Provider>
    </Presentation.Provider>
  );
}
