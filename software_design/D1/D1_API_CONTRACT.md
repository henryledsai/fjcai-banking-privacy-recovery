# REST /api/v1 · đặc tả OpenAPI 3.1 đề nghị

Tài liệu thiết kế, không khởi tạo server. API major độc lập phiên bản nghiên cứu. JSON UTF-8, cùng origin, không CORS. Không có POST inference, upload, URL, file path, huấn luyện hoặc xuất dữ liệu thô.

## Quy ước hợp đồng

Ngoại lệ duy nhất ngoài prefix API là POST /session tại cùng origin để khởi tạo cookie, được liệt kê dưới đây. Đường dẫn còn lại cộng prefix. Hợp đồng không phát tên tệp, chỉ mục dòng khách hàng hoặc khóa nghiên cứu. Tên field ở danh mục chính sách chỉ là metadata.

- H chỉ kiểm Host và loopback. R yêu cầu thêm phiên hợp lệ. W yêu cầu R, Origin chính xác, X-CSRF, Content-Type application/json và Idempotency-Key UUIDv4. Phiên khởi tạo bằng launcher một lần như tài liệu bảo mật. Với GET không có body. POST không nhận query.
- Mọi 2xx bọc {source, version, scope, warnings:string[], data:T}. source enum precomputed_research / live_execution / illustrative_example. version là C6.1.0 cho nghiên cứu hoặc phiên bản app/fixture cho live và minh họa. scope chuỗi bắt buộc. Cấm trường ngoài schema. GET 200, POST tạo hoặc hủy job 202, replay cùng khóa 200. Nguồn runtime và trạng thái job là live_execution, bảng mẫu tĩnh illustrative_example. Không gộp nguồn trong data.
- H lỗi 403 sai Host. R gồm H và 401 hết phiên, 403 sai quyền, 422 sai tham số, 503 snapshot/tài nguyên lỗi. W gồm R và 409 xung đột, 413 quá 2 KiB, 415 sai MIME, 429 đầy hàng đợi. Mọi route có 500 lỗi nội bộ. Lỗi JSON {code:string,message:string,retryable:boolean}, không echo input, traceback hoặc đường dẫn. Tài nguyên phiên khác trả 404. Tắt body validation chi tiết mặc định.
- Q yêu cầu section đúng một tên trong topic theo bảng tích hợp. offset integer ≥0 mặc định 0, limit integer 1..100 mặc định 50. Tùy chọn target, task, model, method, condition, phase, metric, policy là chuỗi 1..96 thuộc tập giá trị thực của cột được phép, seed 42..44, repeat 1..3, fold 1..5, ratio ∈ {1,2,5,10,20}. Chỉ lọc cột có trong section. Khóa lặp, không biết hoặc sai kiểu trả 422. AND bằng chính xác, giữ thứ tự nguồn, lọc trước phân trang. Tập rỗng 200 với total=0. Tùy chọn header X-Research-Version sai trả 409 trên view C6.
- Page = {topic:string,section:string,total:int,offset:int,limit:int,items:PublicRow[]}. PublicRow lấy kiểu, nullable, enum của properties[section].items trong schema tương ứng, chỉ chiếu các khóa đã duyệt bên dưới. Không áp minItems gốc cho page. Tên topic cố định bởi route.

| Method và path sau /api/v1 | Request | data và nguồn | Quyền, lỗi thêm |
|---|---|---|---|
| POST /session | {nonce:string base64url 32 byte} trong 60 giây, một lần | 200 {csrf:string,expires_utc:string}, cookie phiên từ launcher, live_execution | H + Origin chính xác, JSON ≤2 KiB, 403/413/415/422/429, ngoại lệ bootstrap không cần phiên trước |
| GET /health | không | {status:ok/degraded} từ runtime | H |
| GET /system | không | {app:string,research:string,offline:boolean,liveReady:boolean,inference:historical_only} từ cấu hình | R |
| GET /overview | Q | Page project_overview | R,409 |
| GET /dataset/metadata | không | PublicRow dataset_overview.dataset duy nhất | R,409 |
| GET /dataset/preview | fixture=demo-prefix-v1, limit 1..10 mặc định 3 | {rows:Preview[]} từ fixture tổng hợp che sẵn, live | R,404 nếu không có fixture |
| GET /pipeline/architecture | Q | Page modular_pipeline_architecture | R,409 |
| POST /pipeline/v1 | Run | Job V1 Full từ worker | W |
| POST /pipeline/v2 | Run | Job Candidate A từ worker | W |
| POST /protection/demo | Run | Job both cùng fixture và seed | W |
| GET /jobs/{handle} | handle UUIDv4 | Job từ SQLite và RAM phiên | R,404,410 |
| POST /jobs/{handle}/cancel | handle UUIDv4, body {} | Job, CAS của JobStore | W,404,409 nếu đã kết thúc |
| GET /inference/results | Q | Page six_attribute_evaluation | R,409 |
| GET /models/comparison | Q + series=b4/frozen bắt buộc | Page v1_benchmark / transformer_comparison tương ứng | R,409 |
| GET /privacy-utility | Q + series=historical/candidate bắt buộc | Page privacy_utility_analysis / v1_vs_v2 | R,409 |
| GET /residual-privacy | Q + series=controlled/direct bắt buộc | Page residual_privacy_assessment / direct_balance_exposure | R,409 |
| GET /operational-cost | Q, section=cost | Page operational_cost | R,409 |
| GET /audit | Q | Page scientific_limitations | R,409 |
| GET /experiments/provenance | Q | Page experiment_provenance | R,409 |
| GET /reports | không | {reports:{title:string,version:string}[]} danh mục 12 báo cáo manifest C6 | R,409 |

## DTO demo

Run = {fixture:"demo-prefix-v1", limit:int 1..10, seed:42/43/44}, cả ba bắt buộc. Preview = {balance:number,monthly_ir:number,credit_sco:number,risk_score:number}, giá trị của bốn trường số trong fixture tổng hợp, không thông tin định danh. Job = {handle:uuid,state:queued/running/succeeded/cancelled/failed/interrupted,adapter_version:string,request:Run,branches:Branch[],error_code:string|null}. Branch = {policy:v1/v2,stages:Stage[],rows:Change[][]}. Stage = {position:int 1..8,status:pending/verified/skipped/failed/unverified,reason:string enum theo catalog}. Catalog ban đầu gồm ok, excluded, no_direct, no_identity, historical_only, invalid_input, transform_error, waiting. Mỗi nhánh có 8 vị trí duy nhất. Chỉ succeeded có rows, mảng ngoài theo thứ tự fixture, tối đa limit. Change = {field:string,action:kept/excluded/tokenized/noised/derived/date,before:number|null,after:number|null}. Field theo release đã duyệt, bỏ tên khóa định danh khỏi danh sách trả về. Chỉ bốn trường Preview và ba dẫn xuất được hiện số. Trường khác chỉ có action và null, tên/địa chỉ không bao giờ có giá trị. Trạng thái bước 8 chỉ xác nhận bảng demo. Không có payload điểm số trong Job.

## Ví dụ tra cứu

GET /api/v1/privacy-utility?series=candidate&section=ci&task=geography&model=LR&metric=auc trả dòng C5.2 V1 0,5786634 và V2 0,5324167. Hiển thị Δ theo cột delta gốc. GET /api/v1/residual-privacy?series=controlled&section=primary&task=balance&method=HGB mở kết quả riêng. Không tạo phép trừ giữa hai endpoint.

~~~yaml
openapi: 3.1.0
info: {title: BankPrivacy Lab, version: 1.0.0}
servers: [{url: /api/v1}]
paths:
  /health:
    get:
      operationId: health
      security: []
      responses:
        '200':
          description: Trạng thái cục bộ
          content:
            application/json:
              schema:
                type: object
                additionalProperties: false
                required: [source, version, scope, warnings, data]
                properties:
                  source: {const: live_execution}
                  version: {type: string}
                  scope: {type: string}
                  warnings: {type: array, items: {type: string}}
                  data:
                    type: object
                    additionalProperties: false
                    required: [status]
                    properties:
                      status: {enum: [ok, degraded]}
        default:
          description: Lỗi đã lọc
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Error'}
components:
  securitySchemes:
    session: {type: apiKey, in: cookie, name: lab_session}
    csrf: {type: apiKey, in: header, name: X-CSRF}
  schemas:
    Error:
      type: object
      additionalProperties: false
      required: [code, message, retryable]
      properties:
        code: {type: string}
        message: {type: string}
        retryable: {type: boolean}
~~~

Đây là đoạn mẫu OpenAPI. Bảng operation và DTO là hợp đồng cho toàn bộ route. D2 sinh spec máy đọc cho phần đã triển khai, dùng security [session] cho R và cùng một security requirement chứa session và csrf cho W. Phân biệt biến thể Page bằng topic/section với oneOf, không cho generic dict đi thẳng ra trình duyệt.

## Danh sách khóa công khai dự kiến

Bảng dưới là danh sách đóng theo C6.1.0. Kiểm thêm giá trị chuỗi cho đường dẫn, digest, token và nội dung trái phạm vi. Từ chối toàn bộ response nếu phát hiện rò rỉ. Không tự mở rộng theo schema mới.

| Topic.section | Khóa được chiếu |
|---|---|
| dataset_overview.dataset | rows, fields, missing, duplicates, unique_ids, geo_positive, churn_positive, names, addresses, synthetic, excluded_test_union, eligible, train, inner, outer |
| direct_balance_exposure.folds | repeat, fold, median_train, mae, median_ae, rmse, zeros, mean_relative, spearman, pearson, retained, low_high, high_low, low_high_given_low, high_low_given_high, n_up, n_down, ae_q50, rel_q50, ae_q90, rel_q90, ae_q95, rel_q95, ae_q99, rel_q99 |
| direct_balance_exposure.distance | repeat, fold, band, left, right, n, up, down, rate |
| direct_balance_exposure.statistics | task, method, metric, reference, valid, lo, hi, mean, std, median, min, max, count |
| experiment_provenance.registry | phase, unit, population, task, method, seed, repeat, fold, condition, metric, value, protocol, fit_condition |
| experiment_provenance.inventory | phase, successful_new_fits, configs, reuse, scope |
| experiment_provenance.splits | repeat, fold |
| modular_pipeline_architecture.modules | position, module, candidate |
| modular_pipeline_architecture.release | field, provenance, parents, Full, G1, G2, V2 |
| modular_pipeline_architecture.controlled | field, sources, transform, provenance, controlled_18, V2_20 |
| operational_cost.cost | model, policy, ratio, V1, V2, delta, V1_1000, V2_1000, delta_1000, lo, hi, reduced, fraction, break_even |
| privacy_utility_analysis.test | model, seed, raw_auc_privacy, full_auc_privacy, delta_auc_privacy, raw_auc_utility, full_auc_utility, delta_auc_utility, privacy_lower_95, privacy_upper_95 |
| privacy_utility_analysis.components | task, model, contrast, left, right, delta_roc_auc_mean, delta_roc_auc_std, delta_ap_mean, delta_ap_std, delta_pr_auc_mean, delta_pr_auc_std, delta_brier_mean, delta_brier_std, delta_log_loss_mean, delta_log_loss_std, delta_threshold_mean, delta_threshold_std, delta_accuracy_mean, delta_accuracy_std, delta_precision_mean, delta_precision_std, delta_recall_mean, delta_recall_std, delta_f1_mean, delta_f1_std, delta_balanced_accuracy_mean, delta_balanced_accuracy_std, delta_tn_mean, delta_tn_std, delta_fp_mean, delta_fp_std, delta_fn_mean, delta_fn_std, delta_tp_mean, delta_tp_std, delta_predicted_positive_rate_mean, delta_predicted_positive_rate_std |
| privacy_utility_analysis.diagnostic | task, model, config, roc_auc_mean, roc_auc_std, ap_mean, ap_std, balanced_accuracy_mean, balanced_accuracy_std, f1_mean, f1_std, recall_mean, recall_std, precision_mean, precision_std, brier_mean, brier_std, log_loss_mean, log_loss_std, fp_mean, fp_std, fn_mean, fn_std, threshold_mean, threshold_std, delta_roc_auc_mean, delta_roc_auc_std, delta_ap_mean, delta_ap_std, delta_balanced_accuracy_mean, delta_balanced_accuracy_std, delta_f1_mean, delta_f1_std, delta_recall_mean, delta_recall_std, delta_precision_mean, delta_precision_std, delta_brier_mean, delta_brier_std, delta_log_loss_mean, delta_log_loss_std, delta_fp_mean, delta_fp_std, delta_fn_mean, delta_fn_std, delta_threshold_mean, delta_threshold_std |
| project_overview.overview | title, version, architecture, modules, benchmark, pairs, ablation, matched, reference_cells, independent_confirmation |
| project_overview.inventory | phase, successful_new_fits, configs, reuse, scope |
| residual_privacy_assessment.primary | task, method, metric, reference, valid, lo, hi, mean, std, median, min, max, count |
| residual_privacy_assessment.secondary | task, method, accuracy, balanced_accuracy, ap, macro_auc_ovr, brier, ece, majority_share, predicted_classes, log_loss |
| residual_privacy_assessment.classes | task, method, label, support, predicted, share, precision, recall, f1, auc |
| residual_privacy_assessment.proxy | task, fields, train_keys, pure_train_keys, matched, coverage, correct, pure_matched, pure_correct, supported, deterministic, matched_accuracy, pure_precision |
| scientific_limitations.claims | claim, source, protocol, metric, support, limitation, allowed, avoid |
| scientific_limitations.flagged_intervals | task, method, metric, reference, valid, lo, hi, mean, std, median, min, max, count |
| six_attribute_evaluation.scores | target, method, condition, family, pooling, method_type, primary_metric, bootstrap_repetitions, mean, std, min, max, n_seeds, rank, majority, random_train_prior, reference, gap, below_reference |
| six_attribute_evaluation.paired | target, method, family, pooling, method_type, primary_metric, bootstrap_repetitions, mean_delta, sd_delta, min_delta, max_delta, n_seeds, negative_ci, positive_ci, includes_zero |
| six_attribute_evaluation.schemas | target, position, field |
| transformer_comparison.scores | target, method, condition, family, pooling, method_type, primary_metric, bootstrap_repetitions, mean, std, min, max, n_seeds, rank, majority, random_train_prior, reference, gap, below_reference |
| transformer_comparison.contrasts | target, condition, metric, comparison, left_mean, right_mean, difference, n_seeds |
| transformer_comparison.forward | family, forward_s, representations, peak_ram_mib, reserved_mib |
| v1_benchmark.results | target, method, condition, seed, family, pooling, method_type, source_phase, protocol_version, feature_schema, target_definition, primary_metric, score, audit_status, recovered, max_iter, n_iter, fit_seconds, bootstrap_repetitions, threshold, accuracy, precision, recall, f1, balanced_accuracy, roc_auc, ap, pr_auc, brier, tn, fp, fn, tp, predicted_positive_rate, probability_std, log_loss, distinct_probabilities, prevalence, p1_q0, p1_q5, p1_q25, p1_q50, p1_q75, p1_q95, p1_q100, macro_precision, macro_recall, macro_f1, weighted_f1, auc_ovr_macro, collapse, missing_predictions, max_probability_variance |
| v1_benchmark.pairs | target, method, seed, delta, lower, upper, ci_class, bootstrap_method, Full, Raw, family, pooling, method_type, primary_metric, bootstrap_repetitions, Raw_version, Full_version, recomputed_delta, recovery_pair |
| v1_benchmark.ablation | model, condition, without_mean, without_sd, with_minus_without, difference_sd, n_seeds, with_mean |
| v1_vs_v2.validation | model, config, privacy_mean, privacy_std, utility_mean, utility_std, delta_privacy_mean, delta_privacy_std, delta_utility_mean, delta_utility_std, n_seeds |
| v1_vs_v2.outer | repeat, fold, task, model, V1, V2, delta, churn, geography, pareto |
| v1_vs_v2.ci | task, model, metric, policy, ratio, valid, V1, V1_lo, V1_hi, V2, V2_lo, V2_hi, delta, delta_lo, delta_hi |
| v1_vs_v2.transitions | model, task, policy, y0_00, y0_01, y0_10, y0_11, y1_00, y1_01, y1_10, y1_11, changed, up, down, correct_to_wrong, wrong_to_correct, delta_fp, delta_fn |
| v1_vs_v2.pareto | model, favorable, tradeoff, n |
| v1_vs_v2.comparability | task, model, historical, historical_schema, historical_score, target, metric, old_bootstrap, current_split, current_fields, current_bootstrap, historical_population, current_population, threshold, historical_bootstrap, comparison, contrast, reason, current_score, selected_stage |
