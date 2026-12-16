# NORM-113 — Thiết kế giao diện

Không có màn hình mới, không đổi bố cục, nút, nhãn hay quyền. Chỉ đổi cách hiển thị số trong bản in quy trình (`technical-design.md` mục 2.2, ASM-NORM113-03, -04).

## Bản in quy trình (Print Format "NC Clinical Procedure Standard", PDF, DOCX)

Áp dụng cho ba đường cùng một ngữ cảnh in: Xem in trên form NC Clinical Procedure, nút In PDF (`download_pdf`), nút Tải DOCX (`download_docx`).

| Bảng | Cột | Trước | Sau (site cài `#.###,##`, NORM-98) |
| :-- | :-- | :-- | :-- |
| Các bước tiến hành (theo giai đoạn) | Phút | `5.0`, `12.0`, `40.0`, `2.5` | `5`, `12`, `40`, `2,5` |
| Nguồn lực | Số lượng | `2.0`, `1.5`, `1500.0` | `2`, `1,5`, `1.500` |
| Cả hai | ô trống (không nhập) | trống | trống (không in `0`, không in `None`) |

Quy tắc:

- Dấu thập phân và dấu nhóm nghìn lấy từ System Settings → Định dạng số. Site đổi sang `#,###.##` thì in `1.5`, `1,500`.
- Số nguyên không in phần lẻ. Tối đa 3 chữ số lẻ, bỏ số 0 thừa (`0,125`; `1,2345` → `1,235`).
- Căn lề ô, phông chữ, độ rộng cột giữ nguyên.

## Phiên bản app

Không có giao diện riêng. Phiên bản hiện ở chỗ Frappe sẵn có: Desk → menu người dùng → "Giới thiệu" (About) và `/api/method/frappe.utils.change_log.get_versions` → `normcore: 0.1.0`.
