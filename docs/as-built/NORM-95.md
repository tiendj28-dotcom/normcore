# As-Built NORM-95 — PDF quy trình lộ mã Jinja của Letter Head (YC-04)

Issue NORM-95. Thiết kế: `docs/features/NORM-95/technical-design.md`; nhật ký: `docs/features/NORM-95/implementation-log.md`. AMD-NORM95-01, ASM-NORM95-01..05.

## Tệp sửa
- `normcore/procedure/printing.py`: `has_template_code`, `facility_header` (thuần Python, escape HTML).
- `normcore/api/procedure_workflow.py`: `_header(doc)` thay cho ghép Letter Head thô trong `_html`. Thứ tự: Tên/Logo đơn vị trong NC Settings → Letter Head mặc định render bằng `frappe.render_template` (lỗi hoặc còn `{%`/`{{`/`{#` thì bỏ, ghi logger `normcore`) → không header. `_inline_local_assets(html, doc_name="")` ghi `frappe.logger("normcore").warning` kèm từng URL, không còn `frappe.log_error`.
- `normcore/nc_core/doctype/nc_settings/nc_settings.json`: mục "Thông tin đơn vị", trường `facility_name` (Data), `facility_logo` (Attach Image).
- Test: `normcore/tests/unit/test_procedure_printing_header.py`, `normcore/api/test_procedure_print.py::TestNorm95Header` (5 test, trích chữ PDF bằng pypdf).

## Lý do
`_html` ghép `content` của Letter Head thô nên mã Jinja của ERPNext (tham chiếu `Company`) in nguyên văn; app không phụ thuộc ERPNext. Letter Head nguồn Image: Frappe lưu sẵn HTML vào `content` nên dùng chung đường render.

## Kiểm
`scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_procedure_print'` (11 test xanh, gồm TC-PROC-07 và `TestYC04PdfNhungAnh` không sửa).

## Việc vận hành (không làm bằng mã)
1. Cài wkhtmltopdf 0.12.6 bản "with patched qt" trên máy nghiệm thu, staging, production (kiểm `wkhtmltopdf -V` phải có "with patched qt"). Bench dev hiện báo `0.12.6`, không có chữ "with patched qt" trong dòng phiên bản.
2. Khai "Tên đơn vị", "Logo đơn vị" ở Tham số vận hành (NC Settings) trên site nghiệm thu sau deploy.
3. Cảnh báo "bỏ tài nguyên không nhúng được" nay nằm ở `logs/normcore.log`, không ở Error Log.

## Giới hạn
Không đổi DOCX, Print Format, bản in trên Desk. Chuỗi `{{` do người dùng gõ trong trường văn bản vẫn in nguyên (ASM-NORM95-03).
