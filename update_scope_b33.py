from pathlib import Path
for f in ['PROJECT_SCOPE.md','THESIS_ROADMAP.md']:
    p=Path(f)
    raw=p.read_bytes();s=raw.decode('utf-8')
    if f.startswith('PROJECT'):
        s=s.replace('Trạng thái sau B3.2','Trạng thái sau B3.3').replace('Đã có 180 tổ hợp','Trước B3.3 đã có 180 tổ hợp').replace('Chưa có kết quả test cho ba đích này.', '[B3.3](EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md) đã chấm và kiểm toán 36 tổ hợp chính thức trên test, đạt **216/360 tổ hợp chính và 108 cặp Raw–Full**.').replace('Đích đã duyệt pilot','Đích đã đánh giá')
        i=s.index('[Đối chứng monthly_ir]');j=s.index('Phần dưới đây',i)
        s=s[:i]+'''[Đối chứng monthly_ir](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md) dùng 11 trường, có 12 lượt test riêng. Không cộng đối chứng hay validation vào ma trận chính. [Giao thức B3.3](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md) khóa 2.000 lần bootstrap phân tầng ghép cặp. CI mô tả riêng từng cặp. [144 probe B3.4](EXTENDED_ATTRIBUTE_B3_4_TRANSFORMER_PLAN.md) chờ duyệt. Không triển khai B3.4 hoặc B4 trước phê duyệt. '''+s[j:]
    else:
        i=s.index('| B3.3 ·');j=s.index('## Các giai đoạn',i)
        s=s[:i]+'''| B3.3 · LR/HGB | [Hoàn tất 36/36 chính](EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md) và [12/12 đối chứng](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md) | [Kiểm toán đạt](runs/extended_attribute_b3_3_official/audit.json) cho 48 pipeline, 768.000 dòng dự đoán, 18 + 12 + 6 cặp và 12 hiệu phụ. |
| B3.4 · Frozen Probe | [Kế hoạch chờ duyệt](EXTENDED_ATTRIBUTE_B3_4_TRANSFORMER_PLAN.md) | 144 probe và 72 cặp. Dùng biểu diễn mới cho ba schema, kiểm tra tài nguyên và khóa giao thức trước khi chạy. |

'''+s[j:]
        s=s[:s.index('**Dừng sau B3.2')]+'''**Dừng sau B3.3.** Đã có 180 + 36 = 216/360 tổ hợp chính (60%) và 90 + 18 = 108 cặp chính. Giữ riêng 12 lượt ablation chính thức. Không tính pilot validation. B3.4 và B4 chưa triển khai.
'''
    p.write_bytes(s.replace('\r\n','\n').replace('\n','\r\n' if b'\r\n' in raw else '\n').encode('utf8'))
