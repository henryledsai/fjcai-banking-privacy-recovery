# Lựa chọn công nghệ và khả năng tương thích

## Môi trường quan sát

Windows PowerShell, Python trong .venv báo 3.12.0. Metadata khớp requirements.txt cho NumPy 2.3.5, Pandas 2.2.3, SciPy 1.17.0 và scikit-learn 1.8.0. Không thấy FastAPI, Pydantic, Uvicorn, pytest hay jsonschema trong .venv. Node báo v26.13.0. Không có package.json ở gốc nghiên cứu. Chưa build, cài hay kiểm tra tương thích runtime web. Không phụ thuộc các venv Transformer.

| Lựa chọn đề nghị | Lý do | Điều kiện chấp nhận |
|---|---|---|
| Python 3.12 riêng, FastAPI + Pydantic + Uvicorn | Đồng ngôn ngữ với lõi, DTO chặt, sinh OpenAPI | D2 khóa phiên bản sau smoke test Windows, extra forbid, một worker API, tắt reload |
| jsonschema Draft 2020-12 | Kiểm trực tiếp schema C6, tách DTO public | Không resolve mạng, 13 ca đúng và fixture lỗi |
| Pandas/NumPy/sklearn và SciPy như mốc | Giữ hành vi dtype/RNG. protocol import sklearn kể cả khi chỉ bảo vệ | Đưa vào worker D3, kiểm wheel và import offline, giới hạn BLAS 1, không CUDA |
| SQLite và file JSON | Ít ghi, một người dùng, snapshot có hash, không cần server DB | Transaction ngắn, một writer, backup metadata nếu cần, đọc được khi demo tắt |
| Next.js static export + TypeScript strict | Route cố định, client typed, một origin khi demo | E1 thử build bằng Node hiện có, nếu không tương thích chọn Node LTS riêng theo peer dependencies đã kiểm. Không SSR, server actions hay route động cần Node |
| Tailwind CSS + shadcn/ui | Token giao diện và component lưu cục bộ | Kiểm focus, contrast và font tiếng Việt offline. Không dùng CDN |
| Apache ECharts | Heatmap và khoảng sai số tùy biến | Import theo biểu đồ, resize, dispose, bảng thay thế và kiểm null |
| Pytest, Vitest, Playwright | Unit/contract Python, formatter và state TS, luồng trình duyệt | Khóa browser khi đóng gói môi trường QA, không cần test runner trên máy hội đồng |

D2/E1 tạo lockfile riêng sau phê duyệt, lưu hash wheel và lock npm, rà giấy phép, kiểm build sạch và chạy mất mạng. F3 phân phối frontend đã build cùng Python runtime riêng. Mục tiêu kiểm thử trên máy 4 lõi, RAM 8 GiB, trống 3 GiB cho demo, máy build 16 GiB và trống 10 GiB. Đây là ngân sách dự kiến, chưa benchmark hay xác nhận RAM khả dụng.
