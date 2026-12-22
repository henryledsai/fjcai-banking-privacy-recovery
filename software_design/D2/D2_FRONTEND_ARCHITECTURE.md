# Kiến trúc frontend

~~~mermaid
flowchart LR
 C[C6 chỉ đọc] --> H[SHA-256 + Ajv 2020]
 E[Bản sao evidence khi giải nén] --> H
 H --> A[Kiểm khóa và đối chiếu khoa học]
 A --> D[overview.json thu gọn]
 D --> N[Next.js App Router]
 N --> O[Static export out]
 O --> L[Node trên loopback]
 L --> B[Trình duyệt và ECharts SVG]
~~~

- dashboard/scripts/import.mjs đọc, kiểm chứng và sao chép đầu vào vào evidence ngoài static root. research.mjs chiếu dữ liệu. src/lib/data/overview.json là đầu ra sinh lại, không chỉnh tay.
- src/app/layout và components/layout/shell giữ trạng thái menu, theme và trình chiếu trong phiên giao diện. Next Link chuyển trang. [section]/page.tsx tạo sáu route tĩnh bằng generateStaticParams. error và loading là biên trạng thái. Lỗi build fail closed trước khi phát hành.
- src/features/overview/index kết hợp báo cáo và KPI, plots giữ lựa chọn series. components/charts chỉ nạp Bar, Scatter, Tooltip, Grid, MarkLine, MarkArea và SVG. ResizeObserver theo container, dispose khi đổi option, theme hoặc unmount. Không có truy vấn từ xa.
- src/lib/formatting và components/research, tables, ui tách định dạng, thành phần khoa học, bảng và Button. TypeScript strict cho React. Script Node ESM được kiểm bằng ESLint, Vitest và assertion runtime.
- Next.js 16.5.3, React 19.3.1, Tailwind 4.3.5, ECharts 6.1.0, Ajv 8.20.0. Phụ thuộc chính xác trong package.json và package-lock.json. shadcn/ui Button từ registry new-york-v4 với Radix Slot cục bộ. Không cần KaTeX cho nội dung D2. Không CDN khi chạy.
- scripts/export.mjs bổ sung alias tệp payload Next trong out cho URL prefetch phẳng trên Windows. scripts/serve.mjs chỉ phục vụ GET/HEAD trong out, kiểm Host, đường dẫn thực và bind 127.0.0.1. Không có API. Không phục vụ thư mục dashboard hoặc gốc dự án.

Khi bổ sung trang, giữ bảng dữ liệu sau projection nhỏ, không import toàn bộ evidence vào client. Tái dùng layout và chart theme. Bản export được tạo tại gốc origin, không mở qua file:// hoặc đặt dưới đường dẫn con.
