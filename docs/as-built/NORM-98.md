# As-Built NORM-98 — Định dạng số, tiền, ngày theo Việt Nam (YC-05 + H-05)

Issue NORM-98. Thiết kế: `docs/features/NORM-98/technical-design.md`; nhật ký chạy: `docs/features/NORM-98/implementation-log.md`. Frappe của bench dev: 15.127.1 (đã đối chiếu chữ ký `frappe.form.formatters.Currency(value, docfield, options, doc)` trong `frappe/public/js/frappe/form/formatters.js`). Phiên bản app `normcore.__version__` không đổi.
Giới hạn: giao diện chưa thao tác bằng trình duyệt trong PR này (chỉ test tĩnh và `bench build` đạt); QA kiểm trình duyệt theo tiêu chí 8–10 của thiết kế.

## Cấu hình đã đặt (bằng mã, không sửa tay)
- `normcore/core/locale_vn.py::apply()` — gọi từ patch `normcore.patches.set_vn_locale` (site đang chạy) và `after_install` (qua `hook_registry/NORM-98.json`).
- System Settings: `number_format = #.###,##`, `date_format = dd/mm/yyyy` (CF-006: issue ghi `dd-mm-yyyy`, SRS NFR-LOC-001 ghi `dd/mm/yyyy`; chọn SRS), `currency = VND`, `currency_precision` trống, `use_number_format_from_currency = 0`.
- Currency VND: `enabled = 1`, `symbol = "đ"`, `symbol_on_right = 1`, `number_format = #.###`.

## Tệp đã sửa
- Mới: `normcore/core/locale_vn.py`, `normcore/patches/set_vn_locale.py`, `normcore/public/js/nc_format.js`, `normcore/hook_registry/NORM-98.json`; test `core/test_locale_vn.py`, `tests/unit/test_norm98_format_ui.py`, `tests/unit/test_norm98_export_money.py`.
- Sửa: `patches.txt`; `public/js/sensitivity/Sensitivity.vue`, `price_compare/PriceCompare.vue` (hết `frappe.format` trả HTML in ra chữ), `procedure_editor/ProcedureCompare.vue`; `nc_service_cost.js`, `nc_costing_run.js` (bỏ `toLocaleString`); `exports/annex.py`, `exports/price_comparison.py` (`MONEY_FMT = "#,##0"`).
- Form, danh sách, báo cáo có trường Currency không sửa JS: tự đúng nhờ bộ bọc `frappe.form.formatters.Currency` trong `nc_format.js`.

## Lý do giữ độ chính xác lưu (ASM-NORM98-02)
31 trường Currency không đặt `precision` lấy độ chính xác từ `currency_precision`, trống thì từ số chữ số lẻ của `number_format` (2). Đặt `currency_precision = 0` hoặc bật `use_number_format_from_currency` sẽ làm tròn các trường đó về đồng khi nhập và lệch golden `r2`. Vì vậy chỉ đổi phần hiển thị: tiền hiện không phần lẻ nhờ `nc_format.js`; ô nhập vẫn nhận hai chữ số lẻ. Test `test_NORM98_do_chinh_xac_luu_giu_2` khóa việc này. Golden, `normcore/costing/`, `normcore/benchmark/` không đổi.

## Việc vận hành
- Site đã đặt tay `currency_precision = 0` theo NORM-94 H-05: patch đưa về trống. Giá trị tiền đã nhập trong thời gian đó (nếu có) bị làm tròn về đồng và không tự sửa; người vận hành cần rà.
- Hiển thị không phần lẻ nên tổng các dòng hiển thị có thể lệch 1 đồng so với tổng hiển thị; giá trị lưu và Excel không lệch.
- Excel dùng mã `#,##0` (trung lập): dấu nghìn hiện theo ngôn ngữ máy người xem (máy tiếng Việt: `1.970`).
- Bảng giải trình PDF, thông báo dưới giá thành giữ hai chữ số lẻ (ASM-NORM98-05).
