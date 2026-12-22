from reports341 import *
from PIL import Image
import re
def finish():
    assert read(D/'recovery_audit.json')['status']=='passed' and read(C/'audit.json')['official']==360
    complete(dict(married="""Sáu lượt phục hồi bổ sung năm cặp, tất cả đều có CI chứa 0. ViDeBERTa First và Mean có hiệu trung bình dương nhỏ. Các probe vẫn tập trung trung bình 99,824% dự đoán vào mã 1 so với 99,855% trước phục hồi. Recall trung bình của mã 0, 2, 3 lần lượt khoảng 0,146%, 0,034%, 0,018%. OvR AUC trung bình mã 0 khoảng 0,519 dù argmax hiếm khi chọn mã 0. Macro F1 gần LR và HGB, thấp hơn đối chứng ngẫu nhiên. Không suy ra an toàn từ phân loại yếu hoặc gán nghĩa nghiệp vụ cho mã.""",
    occupation="""Bốn cặp mới đều có CI âm, giữ nguyên xu hướng của 20 cặp ban đầu. XLM-R First nay đủ ba seed, giảm trung bình 0,088805, lớn nhất về trị tuyệt đối trong tám cấu hình. Mức giảm của ViDeBERTa Mean là 0,013143. Trên Full, ViDeBERTa gần đối chứng ngẫu nhiên, trong khi mDeBERTa Mean còn đạt 0,274321. LR và HGB vẫn đạt 0,376764 và 0,381093, với hiệu dương nhỏ. Tín hiệu nghề còn có thể bị khai thác và khác nhau theo biểu diễn. Không dùng độ giảm của một họ làm bằng chứng bảo vệ chung.""",
    balance="""Không phục hồi hay chấm lại probe nhóm số dư. Giữ 24 hiệu âm, ba CI chứa 0 thuộc PhoBERT First. Ngoài ViDeBERTa, AUC Full vẫn khoảng 0,864–0,870. LR và HGB cao hơn, lần lượt 0,893318 và 0,896071. Đây là thứ hạng nhóm theo trung vị train. Không diễn giải thành tỷ lệ khôi phục số dư, không đánh giá trực tiếp nhiễu trên trường đã loại. Đối chứng monthly_ir thuộc báo cáo riêng."""))
    note='[B3.4.1 V2](EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md) đã phục hồi 10/10 lượt thiếu. [B3.4 hợp nhất](EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT.md) đạt **144/144** probe, 72 cặp chính và 48 cặp phụ. Toàn dự án đạt **360/360** tổ hợp chính và 180 cặp chính. Giữ riêng 12 ablation. [Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md) chờ phê duyệt.'
    for file in ['PROJECT_SCOPE.md','THESIS_ROADMAP.md']:
        p=Path(file);s=p.read_text(encoding='utf-8-sig')
        if 'EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md' in s:continue
        if file=='PROJECT_SCOPE.md':
            i=s.index('[B3.4](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md)');j=s.index('Phần dưới đây',i)
            s=s[:i]+'[Lượt B3.4 ban đầu](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md) có 134 probe hội tụ. '+note+' '+s[j:]
            s=s.replace('Trạng thái sau B3.4','Trạng thái sau B3.4.1')
        else:
            i=s.index('| B3.4 ·');j=s.index('## Các giai đoạn',i)
            s=s[:i]+'| B3.4 · Lượt gốc | [134/144 probe](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md), 63 cặp | Giữ hồ sơ của 10 lượt không hội tụ. |\n| B3.4.1 · Phục hồi | '+note+' | [Kiểm toán hợp nhất](runs/extended_attribute_b3_4_complete/audit.json) |\n\n'+s[j:]
            s=s[:s.index('**Dừng sau B3.4')]+ '**Dừng sau B3.4.1.** Đã đủ ma trận chính thức. Không cộng lại lượt gốc và lượt V2 vào 144 probe hợp nhất. Chưa triển khai B4.\n'
        p.write_text(s,encoding='utf8')
    docs=[DOC,Path('EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md'),Path('EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT.md'),Path('EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md'),Path('PROJECT_SCOPE.md'),Path('THESIS_ROADMAP.md')]
    for doc in docs:
        text=doc.read_text(encoding='utf-8-sig')
        for link in re.findall(r'\]\(([^)]+)\)',text):assert Path(link).exists(),link
        assert '| nan |' not in text
    assert historical()==locked()['sources']
    v=load(C/'protocol_versions.csv')
    assert len(v)==144 and tuples(v)==set(keys()) and v.original_failed.sum()==10
    assert len(load(C/'summary.csv'))==48
    for part in ['validation','test']:
        paths=v[part+'_file']
        assert paths.nunique()==144 and sum(Path(path).parent.parent==D for path in paths)==10
    assert len(list((C/'figures').glob('*.png')))==33
    for path in (C/'figures').glob('*.png'):
        with Image.open(path) as im:assert round(im.info['dpi'][0])==300;im.verify()
    monitor('complete',valid=10,primary_added=9,secondary_added=9,consolidated=144,project=360,ablation=12)
    for home in [D,C]:
        files=hashes(f for f in home.rglob('*') if f.is_file() and f.name not in ['manifest.json','cpu.lock'])
        src={str(N/'manifest.json'):H}
        if home==C:src.update(hashes([D/'manifest.json']))
        put(home/'manifest.json',dict(utc=now(),status='verified',files=files,sources=src,code=hashes(Path('.').glob('*341.py')),reports=hashes(docs[:4]),guidance_snapshot=hashes(docs[4:])))
        for part in ['files','sources','code','reports','guidance_snapshot']:check(read(home/'manifest.json')[part])
        print(home,len(files),sha(home/'manifest.json'))
if __name__=='__main__':finish()
