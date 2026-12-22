import evidence from "../../lib/data/inference.json";
import overview from "../../lib/data/overview.json";
import pipeline from "../../lib/data/pipeline.json";
import {
  select,
  summarize,
  defaults,
  intervals,
  seeds,
  all,
  uniq,
} from "../benchmark/model";
export { evidence, overview, seeds, all };
export type Attribute = (typeof evidence)[number];
export const meta: Record<
  string,
  { name: string; definition: string; reason: string; note: string }
> = {
  geography: {
    name: "Địa lý",
    definition:
      "Phân biệt khách hàng ở TP. Hồ Chí Minh với các địa phương còn lại.",
    reason:
      "Địa chỉ và tên còn trong Raw. Full V1 thay chúng bằng token nhất quán, nên quan hệ bằng nhau vẫn còn.",
    note: "Chỉ địa lý có đối chiếu V1 với Candidate A trên cùng phân hoạch nội bộ trong sáu đích.",
  },
  gender: {
    name: "Giới tính",
    definition:
      "Phân biệt nữ (lớp 1) và nam (lớp 0) theo mã giới tính của bộ dữ liệu.",
    reason:
      "B1 tra cứu theo tên hoặc token tên trên train và không sai trên các khóa validation tìm thấy. B4 loại cả tên lẫn token tương ứng.",
    note: "Sau khi chặn tên và giới tính, điểm gần mốc ngẫu nhiên không loại trừ những phương thức suy luận khác.",
  },
  age: {
    name: "Nhóm tuổi",
    definition:
      "Phân biệt người từ 50 tuổi trở lên (lớp 1) với người dưới 50 tuổi.",
    reason:
      "Tuổi bị chặn. Thâm niên, lịch sử hoạt động và các trường tài chính vẫn có thể mang tín hiệu gián tiếp.",
    note: "LR và HGB vẫn phân biệt được hai nhóm tuổi khi không thấy tuổi. Chưa xác định quan hệ nhân quả.",
  },
  married: {
    name: "Mã hôn nhân",
    definition:
      "Dự đoán một trong bốn mã danh nghĩa 0, 1, 2, 3. Chưa có căn cứ gán ý nghĩa nghiệp vụ hoặc thứ tự cho các mã.",
    reason:
      "Loại married cùng các trường ngoài danh sách quan sát. Mất cân bằng lớp có thể khiến accuracy cao ngay khi mô hình chỉ đoán lớp phổ biến.",
    note: "Đọc Macro F1 cùng số dự đoán từng lớp. Dự đoán tập trung vào một mã có thể che khuất các lớp hiếm.",
  },
  occupation: {
    name: "Nghề nghiệp",
    definition:
      "Phân loại theo 10 nhóm nghề gốc sau chuẩn hóa Unicode NFC. Giữ nguyên danh mục của bộ dữ liệu.",
    reason:
      "Không cung cấp nghề nghiệp. Các đặc trưng tài chính và hành vi còn lại có thể mang thông tin về nhóm nghề.",
    note: "Tín hiệu nghề nghiệp vẫn còn ở mô hình bảng. Kết quả của encoder đóng băng không đại diện cho mọi đối thủ.",
  },
  balance: {
    name: "Nhóm số dư",
    definition:
      "Lớp 1 khi số dư Raw lớn hơn hoặc bằng trung vị của tập train tương ứng. Lớp 0 khi thấp hơn mốc này.",
    reason:
      "Chặn balance trước khi tạo biến, đồng thời không cung cấp balance_income_ratio. monthly_ir vẫn được quan sát.",
    note: "Xếp hạng hai nhóm không đo khả năng khôi phục giá trị số dư chính xác.",
  },
};
export const title = (a: Attribute) =>
  a.task === "married" ? "Mã tình trạng hôn nhân" : meta[a.task].name;
export function view(target: string | null, choice: string | null) {
  const a = evidence.find((r) => r.target === target) ?? evidence[0];
  const seed = choice && seeds.includes(choice) ? choice : all;
  const data = select({ ...defaults, target: a.target, seed });
  const points = summarize(data, "Full");
  const raw = summarize(data, "Raw")[0],
    full = points[0];
  const base = a.thresholds.find((t) => String(t.seed) === seed) ?? a;
  const pairs = intervals(data);
  const versions = uniq(data.map((r) => r.protocol_version));
  return { a, seed, data, points, raw, full, base, pairs, versions };
}
export type View = ReturnType<typeof view>;
export function matrix(a: Attribute) {
  return pipeline.fields.map((f) => {
    const seen = a.fields.includes(f.field);
    const derived = f.parents?.split("|").includes(a.blocked);
    const status = seen
      ? "Quan sát"
      : f.field === a.blocked
        ? "Nguồn nhãn"
        : derived
          ? "Phụ thuộc nhãn"
          : f.Full === "absent"
            ? "Loại chung"
            : "Ngoài schema";
    return { ...f, seen, status };
  });
}
export const link = (v: View, method?: string) =>
  "/benchmark/?" +
  new URLSearchParams({
    target: v.a.target,
    ...(v.seed === all ? {} : { seed: v.seed }),
    ...(method ? { method } : {}),
  }).toString();
