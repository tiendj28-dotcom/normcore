# NORM-95 — PDF quy trình kỹ thuật lộ mã Jinja của Letter Head (thiết kế kỹ thuật)

Nguồn: mô tả issue NORM-95 (ISSUE-02 [Cao], YC-04 biên bản nghiệm thu, ảnh `YC-04_PDF_lo_ma_Jinja.jpg`). Tiếp nối NORM-94 YC-04 (`docs/features/NORM-94/technical-design.md` mục 2.4, ASM-NORM94-06). Đối chiếu: `srs.md` FR-PROC-010, FR-PROC-011, FR-ADM-003; `test-cases.md` TC-PROC-07; `data-model.md` NC Settings; CLAUDE.md mục 3 điều 4 (app không phụ thuộc ERPNext).

Giả định: `docs/decisions/assumptions/NORM-95.md` (ASM-NORM95-01..05). Sửa thiết kế: `docs/decisions/amendments/AMD-NORM95-01.md` (2 trường thông tin đơn vị trong NC Settings). Không có công thức tính giá, không chạm `docs/golden/`.

## 1. Hiện trạng (đã khảo sát `origin/develop` @ b255cce)

`normcore/api/procedure_workflow.py::_html(doc)`:

```python
body = frappe.render_template(fmt.html, {"doc": doc})
head = frappe.db.get_value("Letter Head", {"is_default": 1, "disabled": 0}, "content") or ""
html = f"...<body>{head}{body}</body>..."
return _inline_local_assets(html)
```

- `content` của Letter Head được ghép **thô**, không qua `render_template`. Letter Head mặc định trên site nghiệm thu là của ERPNext (`{% set company_logo = frappe.db.get_value("Company", doc.company, ...) %}`, `{{ doc.company }}`…) → in nguyên mã. Đây là nguyên nhân chính.
- Dù có render, template đó cần `doc.company` và DocType `Company` của ERPNext — NC Clinical Procedure không có `company`, app không phụ thuộc ERPNext (CLAUDE.md mục 3 điều 4).
- `_inline_local_assets` gọi `frappe.log_error(title="PDF quy trình: bỏ tài nguyên không nhúng được", ...)` mỗi khi có URL không nhúng được (logo ERPNext `/assets/erpnext/...`, ảnh ngoài) → Error Log mỗi lần in.
- Lỗi `--print-media-type is not support` là wkhtmltopdf không phải bản patched qt: cấu hình máy chủ (NORM-94 TD mục 1.2), không sửa mã.

## 2. Phạm vi

### 2.1 Dev làm (nhánh `feat/NORM-95-pdf-letterhead-jinja`, một PR)

| # | Việc | Mục |
| :-- | :-- | :-- |
| 1 | Header NormCore dựng từ NC Settings (tên đơn vị, logo), không dùng `Company` | 3.1, 3.2 |
| 2 | Letter Head (khi NC Settings chưa khai đơn vị) phải được render Jinja trong ngữ cảnh an toàn; render lỗi hoặc còn mã template → bỏ, không in mã thô | 3.2 |
| 3 | Lưới an toàn cuối: HTML gửi `get_pdf` không được còn `{%`, `{{`, `{#` | 3.3 |
| 4 | Tài nguyên không nhúng được: ghi log ứng dụng (logger), không tạo Error Log | 3.4 |
| 5 | AMD-NORM95-01: 2 trường mới NC Settings + màn hình SCR-DSK-031 | 3.1, `ui-design.md` |
| 6 | Test tự động: `download_pdf` trả `%PDF` và văn bản PDF không chứa `{%`/`{{`; có số hiệu, phiên bản, số quyết định, ngày hiệu lực, các bước; không phát sinh Error Log | 4 |

### 2.2 Không thuộc Dev — việc vận hành (Lead chuyển người)

| Việc | Ghi chú |
| :-- | :-- |
| Cài wkhtmltopdf 0.12.6 bản "with patched qt" trên máy nghiệm thu, staging, production | Kiểm: `wkhtmltopdf -V` in `0.12.6 (with patched qt)`. Không sửa mã (ASM-NORM95-05) |
| Khai "Tên đơn vị", "Logo đơn vị" trong Tham số vận hành (NC Settings) trên site nghiệm thu sau khi deploy | Dữ liệu site; thiếu thì header chỉ dùng Letter Head đã render được, hoặc không có header |
| (Tuỳ chọn) Tắt hoặc sửa Letter Head mặc định của ERPNext trên site nghiệm thu | Không bắt buộc sau bản sửa: Letter Head không render được bị bỏ |

### 2.3 Không làm

- Không đổi DOCX (`exports/procedure_docx.py`): DOCX không dùng Letter Head, không lỗi (ASM-NORM95-04).
- Không đổi Print Format "NC Clinical Procedure Standard" (nội dung thân giữ nguyên, TC-PROC-07 đang xanh).
- Không đổi bản in xem trên Desk (`/printview`): Frappe tự render Letter Head ở đó, ngoài phạm vi issue.
- Không refactor `procedure/assets.py`, `_local_asset` (NORM-94).

## 3. Thiết kế

### 3.1 NC Settings — thông tin đơn vị (AMD-NORM95-01)

Thêm vào `normcore/nc_core/doctype/nc_settings/nc_settings.json`, mục mới (Section Break) `facility_section` "Thông tin đơn vị", đặt **đầu** form:

| Trường | Nhãn | Kiểu | BB | Mô tả trường |
| :-- | :-- | :-- | :-- | :-- |
| facility_section | Thông tin đơn vị | Section Break | | |
| facility_name | Tên đơn vị | Data | Không | "In ở đầu trang PDF quy trình kỹ thuật" |
| facility_logo | Logo đơn vị | Attach Image | Không | "Ảnh PNG/JPG; in ở đầu trang PDF quy trình kỹ thuật" |

- Quyền giữ nguyên DocType (NC Admin đọc/ghi, NC Auditor đọc). Không đổi `core/settings.DEFAULTS` (hai trường không có mặc định; `settings.get` không dùng cho hai trường này — đọc thẳng `frappe.db.get_single_value`).
- `track_changes` giữ như hiện có.
- Không patch dữ liệu: trường trống trên site cũ là hợp lệ.

### 3.2 Header PDF

Logic thuần mới trong `normcore/procedure/printing.py` (không cần site, test pytest):

```python
JINJA_MARKERS = ("{%", "{{", "{#")

def has_template_code(html: str) -> bool:
    """True nếu chuỗi còn dấu mở khối Jinja."""

def facility_header(name: str | None, logo_url: str | None) -> str:
    """HTML header NormCore: <div class="nc-facility"> logo (img, cao tối đa 60px) + tên đơn vị (đậm, 14px).
    Cả hai trống → "". Tên được escape HTML (html.escape). logo_url giữ nguyên (nơi gọi nhúng base64 sau)."""
```

Trong `api/procedure_workflow.py`, thay đọc Letter Head thô bằng `_header(doc) -> str`:

1. `name, logo = frappe.db.get_single_value("NC Settings", "facility_name"), ...("facility_logo")`. Có ít nhất một → trả `printing.facility_header(name, logo)`. **Không** đọc Letter Head (ASM-NORM95-01).
2. Không có → Letter Head mặc định (`is_default = 1, disabled = 0`):
   - `source = "Image"`: dựng `<img src="{image}">` từ trường `image` (không có Jinja).
   - `source = "HTML"` (hoặc trống): `frappe.render_template(content, {"doc": doc, "letter_head": lh})` trong `try/except Exception`. Ngoại lệ (ví dụ `Company` không có bảng, `doc.company` thiếu) → `""`. Kết quả còn `has_template_code` → `""`.
   - Bỏ Letter Head → ghi `frappe.logger("normcore").info("PDF quy trình: bỏ Letter Head %s: %s", name, lý do)`; không Error Log.
3. Không có gì → `""`.

`_html(doc)` giữ cấu trúc: `head = _header(doc)`; ghép như cũ; rồi `_inline_local_assets(html)` (logo `/files/...` của NC Settings được nhúng base64 bằng cơ chế NORM-94).

### 3.3 Không chặn ở `_pdf_bytes`

Chỉ kiểm `has_template_code` trên **header** (bước 3.2). Không chặn toàn bộ HTML trước `get_pdf`: thân đã qua `render_template` của Print Format, còn nội dung người dùng nhập (Text Editor: đại cương, chỉ định…) có thể chứa hợp lệ chuỗi `{{` và không được làm hỏng việc in (ASM-NORM95-03). Tiêu chí "PDF không còn `{%`, `{{`" vì vậy kiểm trên dữ liệu test không có các chuỗi đó trong trường văn bản.

### 3.4 Tài nguyên không nhúng được

`_inline_local_assets`: thay `frappe.log_error(...)` bằng `frappe.logger("normcore").warning("PDF quy trình %s: bỏ tài nguyên không nhúng được: %s", doc_name, ", ".join(sorted(set(missing))))` — ghi rõ từng URL vào log ứng dụng (`logs/normcore.log`), không tạo Error Log (ASM-NORM95-02). Đổi chữ ký thành `_inline_local_assets(html, doc_name="")` (tham số tùy chọn, lời gọi cũ vẫn chạy).

### 3.5 Kiểm quyền, API

Không đổi: `download_pdf(procedure)` vẫn `_check_print` (read), `audit.log_export("PDF", ...)` (FR-AUD-004). Không API mới.

## 4. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | Test | TC / FR |
| :-- | :-- | :-- | :-- |
| 1 | Letter Head mặc định HTML chứa mã kiểu ERPNext (`{% set company_logo = frappe.db.get_value("Company", doc.company, "company_logo") %}{{ doc.company }}`), NC Settings trống: `download_pdf` cho quy trình **Nháp** và **Đã ban hành** trả nội dung bắt đầu `%PDF`; văn bản PDF (pypdf `extract_text`) không chứa `{%`, `{{`; `wf._html(doc)` không chứa `{%`, `{{` | `test_procedure_print.py::TestNorm95Header::test_NORM95_letterhead_jinja_khong_lo_ma` | TC-PROC-07, FR-PROC-010 |
| 2 | NC Settings có `facility_name = "Bệnh viện Thử N95"`, `facility_logo = /files/n95_logo.png`: `_html` chứa tên đơn vị và `data:image/png;base64,`; **không** chứa nội dung Letter Head mặc định (kể cả khi Letter Head mặc định tồn tại); văn bản PDF chứa "N95" | `test_NORM95_header_tu_nc_settings` | FR-PROC-010, AMD-NORM95-01 |
| 3 | Văn bản PDF bản Đã ban hành chứa số hiệu (`c.number`), phiên bản, số quyết định, ngày hiệu lực dd/mm/yyyy, mã các bước (`step_id`) — cùng giá trị `get_print_context` dùng cho DOCX | `test_NORM95_pdf_du_noi_dung_nhu_docx` | TC-PROC-07, FR-PROC-011 |
| 4 | Số bản ghi Error Log trước và sau `download_pdf` bằng nhau, trong cả hai trường hợp 1 và 2, kể cả khi HTML có ảnh `/files/khong-co.png` | `test_NORM95_khong_ghi_error_log` | FR-PROC-010 |
| 5 | Letter Head render được, không Jinja lỗi (ví dụ `<b>{{ letter_head.letter_head_name }}</b>`), NC Settings trống → header là kết quả render (`n95-lh`), không còn `{{` | `test_NORM95_letterhead_render_duoc` | FR-PROC-010 |
| 6 | Test NORM-94 `test_YC04_pdf_nhung_anh_noi_bo` (Letter Head HTML không Jinja, có ảnh `/files/`) vẫn xanh, không sửa | `TestYC04PdfNhungAnh` | ASM-NORM94-06 |
| 7 | Hàm thuần: `has_template_code` đúng với `{%`, `{{`, `{#`, chuỗi rỗng, `None`; `facility_header` escape `<script>` trong tên, trả `""` khi cả hai trống, chỉ tên, chỉ logo | `normcore/tests/unit/test_procedure_printing_header.py` | FR-PROC-010 |
| 8 | NC Settings có `facility_name` (Data), `facility_logo` (Attach Image) trong mục "Thông tin đơn vị", nhãn tiếng Việt; NC Auditor chỉ đọc | `pytest normcore/tests/unit` (quét JSON) + `check_conventions.py` 0 lỗi | AMD-NORM95-01, FR-ADM-003 |
| 9 | Toàn bộ test hiện có xanh (gồm TC-PROC-07) | `run-tests --app normcore` | — |

Ghi chú test PDF: wkhtmltopdf nhúng font, `pypdf` trích chữ có dấu có thể lệch dạng Unicode; so khớp dùng giá trị ASCII (số hiệu, số quyết định, `step_id`, "N95") và `unicodedata.normalize("NFC", ...)` khi cần. Test kiểm Error Log đếm `frappe.db.count("Error Log")`. Nếu bench dev thiếu wkhtmltopdf thì test PDF **phải fail**, không skip (CLAUDE.md mục 3).

## 5. Rủi ro

- Letter Head của người dùng có Jinja hợp lệ dùng biến lạ: bị bỏ (không lộ mã) thay vì lỗi 500 — chấp nhận, đơn vị khai NC Settings để có header chuẩn.
- `frappe.render_template` trên Letter Head chạy Jinja do System Manager soạn — cùng mức tin cậy Frappe dùng khi in trên Desk.
- wkhtmltopdf không patched qt trên máy nghiệm thu vẫn có thể lỗi định dạng; việc vận hành mục 2.2.
