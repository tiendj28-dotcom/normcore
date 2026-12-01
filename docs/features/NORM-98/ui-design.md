# NORM-98 — Thiết kế giao diện (định dạng số, tiền, ngày)

Không có màn hình mới, không đổi bố cục, nút, luồng, quyền của màn hình nào. Chỉ đổi **chuỗi hiển thị** số, tiền, ngày (NFR-LOC-001, `design.md` dòng 68) trên các màn hình đã có. Không có nhãn mới nên không thêm bản dịch. Thiết kế kỹ thuật: `technical-design.md` (TD) mục 3.

## 1. Quy ước hiển thị chung (mọi màn hình Desk)

| Loại | Dạng | Ví dụ | Cơ chế |
| :-- | :-- | :-- | :-- |
| Tiền VND (hiển thị) | Dấu chấm nghìn, không phần lẻ, ` đ` bên phải | `1.970 đ`, `-12.500 đ` | System Settings `#.###,##` + Currency VND (`đ`, bên phải, `#.###`) + `normcore.fmt.money` / bộ bọc `formatters.Currency` (TD 3.1, 3.3) |
| Tiền khi đang nhập (ô Currency) | Đủ hai chữ số lẻ, dấu phẩy thập phân | `1.970,39` | Frappe `ControlCurrency` theo `#.###,##` (không đổi độ chính xác, ASM-NORM98-02) |
| Số, hệ số, phần trăm | Dấu chấm nghìn, dấu phẩy thập phân, số chữ số do màn hình quyết như hiện nay | `6.000`, `0,123456`, `0,00%` | `normcore.fmt.num(v, digits)` → `format_number` |
| Ngày | `dd/mm/yyyy` | `01/12/2026` | System Settings `date_format` + `normcore.fmt.date` → `frappe.datetime.str_to_user` (CF-006) |
| Trống | `—` (trang Vue), ô trống (form) | | như hiện nay |

Căn phải cho cột số, tiền giữ lớp `text-right` đã có. Không in thẻ HTML ra chữ: trong `{{ }}` của Vue chỉ dùng hàm trả chuỗi thuần (`normcore.fmt.*`, `format_currency`), không dùng `frappe.format(…)`.

## 2. Màn hình bị ảnh hưởng

| Màn hình | Loại | Đổi gì | Kiểm |
| :-- | :-- | :-- | :-- |
| SCR-DSK-040 Phân tích độ nhạy (`sensitivity`) | Desk Page Vue | Cột Gốc, Thử, Chênh lệch, Chi phí trực tiếp gốc/thử: `1.970 đ`; Qbn, sản lượng, đơn giá mua, k, %: `normcore.fmt.num` với số chữ số như hiện nay (0, 2, 6) | TD tiêu chí 8 |
| SCR-DSK-026 Bàn so sánh giá (`price-compare`) | Desk Page Vue | Mọi cột tiền (giá tính toán, min/trung vị/max, giá gốc, giá kịch bản, chênh lệch, giá tham chiếu): chuỗi thuần `x.xxx đ`, hết thẻ `<div style=…>` in ra chữ; ngày hiệu lực `dd/mm/yyyy`; nhãn `aria-label` của thanh dải giá cũng dùng chuỗi thuần | TD tiêu chí 9 |
| So sánh phiên bản quy trình (`procedure-editor`, `ProcedureCompare.vue`) | Desk Page Vue | Ô số định mức: `normcore.fmt.num(v)` giữ đủ phần lẻ thực | TD 3.4 |
| SCR-DSK-023 Bảng giải trình dịch vụ (form NC Service Cost), form NC Costing Run | Form chuẩn + HTML | Tiền trong khối HTML `x.xxx đ` (qua bộ bọc formatter); số lượng `normcore.fmt.num` | TD tiêu chí 10 |
| Form, lưới con, danh sách, báo cáo có trường Currency (NC Price Proposal, NC Equipment, NC Accounting Import, NC Reconciliation, NC Physical Reconciliation, NC Benchmark Price…) | Form/List/Report chuẩn | Tiền `x.xxx đ` không phần lẻ; ngày `dd/mm/yyyy`. Không sửa JS của các màn hình này | TD tiêu chí 10 (QA chụp ảnh ít nhất NC Service Cost, NC Price Proposal, danh sách NC Benchmark Price) |
| Phụ lục I–V, tệp so sánh giá (Excel) | Tệp xuất | Cột tiền mã `#,##0` (không phần lẻ), ngày `dd/mm/yyyy` như cũ | TD tiêu chí 11 |

## 3. Trạng thái, quyền, khả dụng

- Rỗng, đang tải, lỗi, không có quyền, chỉ đọc (NC Auditor), trạng thái workflow: không đổi so với thiết kế FEAT gốc của từng màn hình.
- `nc_format.js` nạp toàn Desk; nếu Currency VND không có `number_format` (người quản trị xóa) thì tiền hiện hai chữ số lẻ theo Frappe — không lỗi (ASM-NORM98-03).
- 1366 × 768: chuỗi tiền ngắn hơn (bỏ `,xx`) nên cột không rộng thêm. Bàn phím, tương phản: không đổi (NFR-USE-004).
