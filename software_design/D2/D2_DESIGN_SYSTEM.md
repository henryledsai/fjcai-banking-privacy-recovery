# Hệ thống thiết kế BankPrivacy Lab

Giao diện trình bày câu hỏi nghiên cứu qua hai góc nhìn song song. B4 có các phương pháp theo hàng, C5.2 có một điểm cho mỗi cặp fold. Giữ trục và nguồn ngay cạnh hình. Dùng một dải KPI bốn nhóm để dành chiều cao cho đồ thị. Không có banner quảng cáo.

~~~text
Biểu trưng   | Dashboard / trang hiện tại     phiên bản · theme · trình chiếu
Nghiên cứu   | Tổng quan                                      trạng thái C6
Phân tích    | Tên đề tài
Tài liệu     | Mẫu          Pipeline           Phương pháp         Cặp
             | B4 · Raw / Full             C5.2 · địa lý / churn
             | Phát hiện và rủi ro
Chỉ đọc      | Dòng thời gian · giới hạn · nguồn
~~~

## Token

- Logo SVG tự dựng với đường bao khiên và ba nét cột. Inter Variable Latin và tiếng Việt đóng gói qua Fontsource. Số tabular. Tựa 26–34 px, tiêu đề 16–20 px, nội dung 13–14 px, nhãn biểu đồ 12–13 px. Mobile h1 23 px.
- Navy #0C213B cho sidebar, nền #F3F6FA, giấy #FFFFFF, mực #112642, teal #087D76. Dark nền #081423, giấy #112239, chữ #EAF2FC. Amber báo giới hạn. Đỏ đánh dấu số dư có rủi ro. Token CSS ở src/styles/base.css.
- Theme ECharts trong components/charts/theme.ts. Raw #5282DE, Full V1 #0BA99A, V2 #995BDC. LR #397AE0 tròn, HGB #039E91 hình thoi. PhoBERT #BA61AE, ViDeBERTa #BE7311, XLM-R #0D96C0 và mDeBERTa-v3 #7959C0 dành cho mã hóa theo họ. Chỉ dùng một chiều màu trên một biểu đồ. Hiệu V2−V1 mã hóa theo mô hình.
- Khoảng cách 12–24 px. Sidebar thu gọn 76 px, chuyển drawer dưới 961 px. Tablet xếp hai biểu đồ theo chiều dọc. Mobile 2×2 KPI, giảm mật độ tick trục. Trình chiếu ẩn sidebar, Escape thoát.

## Thư viện thành phần

MetricCard ghép số và mẫu số phụ. SectionHeader, ResearchPhaseBadge, MetricBadge, PipelineBadge, ModelBadge và ResearchSource tạo phân cấp. ChartContainer bao ResearchChart với ScientificTooltip và FilterBar. ComparisonTable có vùng cuộn ngang. ScientificNote diễn giải trục, LimitationNotice nêu phạm vi. EmptyState cho trang chưa triển khai và ErrorState cho lỗi render. Trạng thái tải dùng route loading. Nút dùng shadcn/ui và Lucide React. Có focus bàn phím, aria-pressed và bảng thay cho hover. Trạng thái theme trở về sáng sau khi tải lại toàn trang.
