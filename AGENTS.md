# Thesis guidance for Codex

## D6 · BankPrivacy Lab — Interactive Research Dashboard

Quyết định hiện hành ngày 22/12/2026 thay thế kế hoạch backend và live demo trong D1. Chỉ phát triển frontend tĩnh tại [dashboard](dashboard/), đọc dữ liệu tổng hợp C6.1.0 đã kiểm toán. Bảo toàn Research Freeze và tài liệu D1. Không triển khai FastAPI, SQLite, xác thực, upload, pipeline live, suy luận live, huấn luyện, Transformer, GPU, cloud hoặc V3. BankPrivacy Lab v1.0.0 hoàn thiện bảy màn hình. D6 bổ sung [Phương pháp và kiểm toán](software_design/D6/D6_METHODOLOGY_AND_AUDIT_REPORT.md), chỉ mục bằng chứng dùng chung và [gói portable](software_design/BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip). Xem [báo cáo D6](software_design/D6/D6_FINAL_IMPLEMENTATION_REPORT.md). Dừng chờ nghiệm thu tại D6. Chưa chuyển sang Phase E, chưa viết báo cáo tốt nghiệp hoặc tạo slide.

Đọc [phạm vi](software_design/D2/D2_DASHBOARD_SCOPE_REVISION.md) và [hướng dẫn Windows](software_design/D6/D6_WINDOWS_DEPLOYMENT_GUIDE.md). Mở bản offline bằng ` .\dashboard\Start-Dashboard.ps1 `. Các quy trình thực nghiệm phía dưới là lịch sử.

## C6.1.0 research freeze

Read [RESEARCH_FREEZE.md](RESEARCH_FREEZE.md) first. The approved architecture is an eight-module Modular Pipeline. The instructions below describe historical protocols. Preserve all research artifacts and use [C6](runs/final_research_c6/READ_ME.md) for aggregate evidence. Keep B4, C4 validation, C5.2 outer folds and C5.3 reused results distinct. Never fit, rescore test, run Transformers or create embeddings on startup. Reopening requires explicit approval and a new version. The D2 dashboard decision above supersedes historical Phase D proposals.

Read [PROJECT_SCOPE.md](PROJECT_SCOPE.md), [THESIS_ROADMAP.md](THESIS_ROADMAP.md) and [README.md](README.md) before starting. Follow the paper “A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation”. The architecture is a modular pipeline. Historical repository names, references and this instruction filename do not imply an agent architecture. Do not add autonomous agents, orchestration or inter-agent messaging.

Keep the manuscript, historical reports and audited runs intact. For documentation and analysis, use saved artifacts without changing experimental code, retraining or searching machine history. RECOVERY.md records reconstruction assumptions. Its recovery steps are not startup instructions.

## Paper and LR/HGB reconstruction

- Use the pinned synthetic benchmark of 80,000 rows × 26 columns. The geographic label is TP. Hồ Chí Minh versus other, with 40,148 positives. Churn is a separate retrospective task with 14,400 positives.
- Keep the eight modules and their order: input validation/fingerprinting, column-based PII policy, consistent 128-bit tokenization of names/addresses, column-prefixed SHA-256 and identity exclusion, multiplicative Gaussian noise with sigma 0.01 on balance/monthly_ir/credit_sco/risk_score, feature engineering, model evaluation, reporting.
- Exclude both targets and identity keys in every condition. Preserve disjoint 48,000/16,000/16,000 train/validation/test splits per seed. Use seeds 42, 43 and 44, stratify jointly, and share partitions across conditions.
- Fit preprocessing on train. Fit logistic regression and histogram gradient boosting separately for each task and distinct representation. Choose the threshold on validation balanced accuracy, then score test. Preserve nine conditions, four equivalent aliases, 60 fits, 108 metric rows and 200 class-stratified paired bootstrap samples per geographic model and seed.
- Treat paper_reference/ as published evidence. Record the origin of any recovered config or outputs, and label reconstruction assumptions. Use published test results for after-the-fact comparison. Keep source artifacts intact and save new runs under runs/.

## Thesis extension

- XGBoost belongs to the earlier repository. The paper lists four encoders as future work. The thesis already has audited geographic Raw/Full results for PhoBERT, ViDeBERTa, XLM-R and mDeBERTa-v3 with frozen encoders and First/Mean linear probes. Use the V2 protocol for mDeBERTa-v3.
- Distinguish paper_reference/, runs/final_reconstruction/ and runs/transformer_comparison_final/. Six families yield ten geographic methods, 60 scores and 30 paired comparisons. Use only LR/HGB for paired privacy and retrospective churn analysis. Preserve uncertainty and avoid claims of guaranteed anonymity.
