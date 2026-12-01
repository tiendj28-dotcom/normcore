# NORM-97 — Thiết kế giao diện

Một màn hình: **SCR-DSK-026 Bàn so sánh giá** (Desk Page Vue, `normcore/public/js/price_compare/PriceCompare.vue`). Không thêm trang mới. Hợp đồng API: `technical-design.md` mục 4 (`cpi.warning`, `cpi.label`, `cpi.latest_month`, dòng `adjustment_label`).

Chuỗi viết bằng tiếng Anh trong `__()`, bản dịch tiếng Việt ở `normcore/translations/vi.d/NORM-97.csv`. Chuỗi do server trả (`cpi.warning`, `cpi.label`, `adjustment_label`) đã là tiếng Việt, hiển thị nguyên văn (không bọc `__()`).

## 1. Thanh trạng thái chỉ số giá (ngay dưới khối bộ lọc, trên bảng)

| Tình huống | Hiển thị |
| :-- | :-- |
| `data.cpi.available = false` | Khối `div.alert.alert-warning` `role="alert"`: dòng 1 đậm `__("Reference prices are not CPI-adjusted")` (vi: "Giá tham chiếu chưa hiệu chỉnh CPI"); dòng 2 = `data.cpi.warning`. Nếu `frappe.model.can_create("NC CPI Index")`: liên kết `__("Enter price index for {0}", [cpiMonth])` (vi: "Nhập chỉ số giá tháng {0}") tới `/app/nc-cpi-index/new?month=<target_month>`. Khối luôn hiện (không ẩn được) khi thiếu chỉ số. |
| `available = true`, ô "Dùng giá hiệu chỉnh CPI" bật | `div.text-muted` `role="status"` hiển thị `data.cpi.label` (thay chuỗi cũ "Adjusted to CPI of {0} ({1})") |
| `available = true`, ô tắt | `div.text-muted` `role="status"` hiển thị `data.cpi.label` ("Giá gốc, chưa hiệu chỉnh CPI") |

Ô chọn "Dùng giá hiệu chỉnh CPI": giữ hành vi NORM-94 (khóa khi thiếu chỉ số, tự bật lần đầu khi có). Tooltip giữ nguyên; cảnh báo không còn dựa vào tooltip.

## 2. Bảng dịch vụ

- Khi hiển thị giá hiệu chỉnh (`showRaw`): giữ hai cột "Trung vị (hiệu chỉnh)" và "Trung vị (gốc)" (NORM-94). Thêm `title="r.adjustment_label"` cho ô trung vị để rê chuột đọc được nhãn từng dòng; huy hiệu cam số giá thiếu chỉ số giữ nguyên.
- Khi thiếu chỉ số: tiêu đề cột trung vị là "Trung vị" (giá gốc), không có cột "gốc" thừa — như hiện nay.

## 3. Panel chi tiết dịch vụ

- Dưới tiêu đề "Giá tham chiếu": một dòng `text-muted` hiển thị `detail.stats.adjustment_label`.
- Thiếu chỉ số tháng tính giá: cột "Giá hiệu chỉnh" hiện "Thiếu chỉ số giá" như nay; cột "Chỉ số (hiệu lực → tính giá)" hiện chỉ số hiệu lực và "—" cho tháng tính.

## 4. Tệp so sánh (FR-OUT-007)

Không có UI mới. Nút xuất hiện có tạo tệp với dòng "Hiệu chỉnh CPI" ở trang "Thông tin" và ô B1 cảnh báo ở sheet "Hiệu chỉnh CPI" (technical-design mục 5).

## 5. Trạng thái

- Đang tải, lỗi, rỗng, không quyền: giữ như FEAT-028/NORM-94.
- NC Auditor (chỉ đọc): thấy cảnh báo, không thấy liên kết nhập chỉ số (không có quyền tạo).

## 6. Kiểm

- 1366 × 768: khối cảnh báo nằm trong cột nội dung, không đẩy bảng ra ngoài màn hình (một khối ≤ 3 dòng).
- Bàn phím: liên kết "Nhập chỉ số giá tháng …" nhận Tab; khối cảnh báo đọc được bởi trình đọc màn hình (`role="alert"`).
- Tương phản: dùng lớp `alert-warning` chuẩn của Frappe (NFR-USE-004).
- Test tĩnh: mở rộng `normcore/tests/unit/test_norm94_price_compare_ui.py` hoặc thêm `test_norm97_price_compare_ui.py`: có `alert-warning` gắn `cpi.warning`, có `role="alert"`, hiển thị `cpi.label`, `adjustment_label`, chuỗi mới có trong `vi.d/NORM-97.csv`.
