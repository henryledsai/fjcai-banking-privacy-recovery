"""Prepare an isolated copy of the offline dashboard for GitHub Pages."""
from pathlib import Path
import shutil, sys
root = Path(__file__).resolve().parents[1]
target = Path(sys.argv[1]).resolve()
if target == root or root in target.parents or target in root.parents:
    raise SystemExit("Use a separate staging directory outside the repository.")
if target.exists() and (set(p.name for p in target.iterdir()) - {"node_modules"}):
    raise SystemExit("Use an empty staging directory.")
shutil.copytree(root / 'dashboard', target, dirs_exist_ok=True,
    ignore=shutil.ignore_patterns("node_modules", ".next", "out", "output", ".env*"))
def patch(rel, old, new):
    p=target / rel
    data=p.read_text(encoding="utf-8")
    assert data.count(old)==1, rel
    p.write_text(data.replace(old,new), encoding="utf-8")
patch("next.config.ts",'output: "export",','output: "export",\n  basePath: "/fjcai-banking-privacy-recovery",')
patch("src/app/layout.tsx",'export const metadata = {','''export const metadata = {
  description: "Henry Le · BankPrivacy Lab. Khám phá rủi ro suy luận thuộc tính trên 80.000 bản ghi ngân hàng mô phỏng.",
  openGraph: {
    title: "BankPrivacy Lab · Henry Le",
    description: "Interactive dashboard for banking data privacy research on synthetic records.",
    images: ["https://henryledsai.github.io/assets/bankprivacy/cover.png"],
  },''')
patch("src/features/overview/index.tsx",'<p className="title">{d.title}</p>','''<p className="title">{d.title}</p>
      <div style={{display:"flex",flexWrap:"wrap",gap:"8px 20px",fontSize:"0.875rem",margin:"0 0 1.25rem",fontWeight:600}}>
        <a style={{textDecoration:"underline"}} href="https://henryledsai.github.io/">Henry Le</a>
        <a style={{textDecoration:"underline"}} href="https://henryledsai.github.io/research/bankprivacy/">Giới thiệu nghiên cứu ↗</a>
        <a style={{textDecoration:"underline"}} href="https://henryledsai.github.io/research/bankprivacy/?lang=en" lang="en">English research summary ↗</a>
      </div>''')
