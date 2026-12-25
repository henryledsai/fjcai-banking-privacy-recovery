# BankPrivacy Lab

**Henry Le** · Applied machine learning · Banking data privacy

[Read the study](https://henryledsai.github.io/research/bankprivacy/?lang=en) · [Tiếng Việt](https://henryledsai.github.io/research/bankprivacy/) · [Open the dashboard](https://henryledsai.github.io/fjcai-banking-privacy-recovery/) · [Research report](../runs/final_research_c6/reports/C6_FINAL_RESEARCH_REPORT.md)

[![Geographic inference ROC-AUC fell in all 15 HGB folds. The orange dots show V1 and the green diamonds show Candidate A.](https://henryledsai.github.io/assets/bankprivacy/cover.png)](https://henryledsai.github.io/research/bankprivacy/?lang=en#results)

**If I hide a customer's balance, what can a model still infer?** In a controlled test on synthetic records, HistGradientBoosting (HGB) distinguished two balance groups with **0.935 ROC-AUC** even after I removed both the balance and a related ratio. The target was a group defined by the training median. The score measures ranking performance and says nothing about how accurately a model could estimate an individual amount.

## How I designed the study

I built an eight-module pipeline and evaluated six sensitive attributes on a synthetic banking dataset with 80,000 rows and 26 source columns. I assumed the recipient knew the release policy and had labeled examples from the same source.

- **Benchmark** — 10 methods × 6 targets × 2 conditions × 3 seeds gave [360 configurations and 180 matched comparisons](../runs/final_research_c6/data/v1_360.csv). I compared logistic regression, HGB and linear probes on frozen PhoBERT, ViDeBERTa, XLM-R and mDeBERTa-v3 representations.
- **Release policy** — Candidate A removes name, address, age, gender, marital status code and occupation. I compared A with V1 on 41,010 development records in three repeats of five folds per model.
- **Residual risk** — I checked what remained directly visible and what a model could infer when source fields were withheld. The [18-feature balance test](../runs/final_research_c6/data/c53_lineage.csv) is separate from the 20-feature churn analysis.

## What changed after removing six fields?

| Internal comparison | V1 ROC-AUC | Candidate A ROC-AUC |
| --- | ---: | ---: |
| Geographic origin · Logistic regression | 0.5787 | 0.5324 |
| Geographic origin · HGB | 0.5752 | 0.5260 |
| Retrospective churn · Logistic regression | 0.8559 | 0.8561 |
| Retrospective churn · HGB | 0.8523 | 0.8528 |

Geographic inference AUC fell in [all 30 paired comparisons](../runs/final_research_c6/data/c52_fold_summary.csv). Small changes in mean churn AUC did not establish equivalence. With separate thresholds, HGB produced an average of [172 more false positives and 46 fewer false negatives](../runs/final_research_c6/data/c52_transitions_mean.csv) per 41,010 records.

## Explore the evidence

[![BankPrivacy Lab dashboard showing model comparisons and paired changes in ROC-AUC](https://henryledsai.github.io/assets/bankprivacy/dashboard.png)](https://henryledsai.github.io/fjcai-banking-privacy-recovery/)

- [Compare models](https://henryledsai.github.io/fjcai-banking-privacy-recovery/benchmark/) or [explore the privacy–utility trade-off](https://henryledsai.github.io/fjcai-banking-privacy-recovery/privacy-utility/).
- Check [attribute-level estimates](../runs/final_research_c6/data/c53_primary.csv), the [evidence registry](../runs/final_research_c6/data/evidence_registry.csv) and the [claims audit](../runs/final_research_c6/reports/C6_SCIENTIFIC_CLAIMS_AUDIT.md).
- Review the [C6.1.0 research freeze](../RESEARCH_FREEZE.md), [original project documentation](../README.md) and [web build instructions](../web-release/README.md).

These are internal results on synthetic data. The data generator remains unverified. The intervals condition on fixed models and thresholds. The study provides no independent validation on real bank customers or formal differential privacy guarantee.

## Tóm tắt tiếng Việt

Tôi nghiên cứu khả năng suy luận thông tin nhạy cảm khi chia sẻ dữ liệu ngân hàng mô phỏng. Việc bỏ thêm sáu trường làm giảm khả năng suy luận nguồn gốc địa lý trong cả 30 cặp đánh giá nội bộ. Trong một thử nghiệm riêng, mô hình vẫn nhận ra tín hiệu mạnh về nhóm số dư sau khi ẩn hai trường liên quan. Vì vậy, khi đánh giá một phương án chia sẻ dữ liệu, tôi kiểm tra cả những gì người nhận đọc được trực tiếp lẫn những gì họ có thể suy ra.

[Henry Le](https://henryledsai.github.io/) · [Báo cáo tiếng Việt](../runs/final_research_c6/reports/C6_FINAL_RESEARCH_REPORT.md) · [Dashboard 7 màn hình](https://henryledsai.github.io/fjcai-banking-privacy-recovery/)
