# NORM-94 — Sửa lỗi theo biên bản nghiệm thu đợt 1–5 (thiết kế kỹ thuật)

Nguồn: tệp đính kèm NORM-94 "NormCore-Yeu-cau-sua-loi-2026-12-01.docx" (10 yêu cầu sửa mã YC-01..YC-10, 7 hạng mục hạ tầng H-01..H-07, ghi chú cần làm rõ). Đối chiếu: `srs.md` (FR-NORM-001, FR-NORM-015, FR-WF-008, FR-PROC-010, FR-COST-030, FR-BM-006, BR-ADJ-009, FR-PRICE-003..005, FR-OUT-001, 006, 007, 009, FR-NOTI-001, FR-ACC-003, 007, FR-AUD-004, NFR-CMP-001), `test-cases.md` (TC-NORM-01, TC-NORM-08, TC-WF-03, TC-PROC-07, TC-CLS-40, TC-BM-04, TC-PRICE-04..06, TC-NOTI-01, TC-CLS-44, TC-ACC-04), `data-model.md` mục 4, 5, DI-07; As-Built FEAT-007, 008, 012, 013, 019, 026, 028, 030, 037, 039.

Giả định và quyết định: `docs/decisions/assumptions/NORM-94.md` (ASM-NORM94-01..12). Sửa thiết kế: `docs/decisions/amendments/AMD-NORM94-01.md` (quyền in, xuất của NC Auditor). Lỗi tài liệu chỉ đọc: `docs/decisions/defects/DEF-NORM94-01.md` (Frappe v16).

Không có công thức tính giá mới. BR-ADJ-009 đã cài ở `normcore/benchmark/reference.py::adjusted_price` (FEAT-026, ASM-026-08); bản sửa chỉ nối nó vào màn hình và tệp xuất. Không chạm `docs/golden/`.

## 1. Phạm vi

### 1.1 Dev làm trong NORM-94 (một nhánh `feat/NORM-94-sua-loi-nghiem-thu`, một PR, mỗi YC một hoặc vài commit)

| YC | Mức | Hiện trạng trên `origin/develop` (đã khảo sát mã) | Việc còn lại |
| :-- | :-- | :-- | :-- |
| YC-01 | Chặn | `next_version` đã sửa ở PR #96 (`360bf4a`): bỏ `"max(version_no)"`, có test tĩnh `tests/unit/test_query_fields_v16.py`. TC-NORM-01 (`api/test_norm.py`), TC-NORM-08 (`api/test_norm_version.py`) đã có. Form NC Technical Service chưa có nút "Khởi tạo bộ định mức" (SCR-DSK-006, AMD-004). | Nút trên form dịch vụ; mở rộng quét v16 (mục 2.1); xác nhận lại cờ `needs_update` đúng FEAT-013 |
| YC-02 | Chặn | `scope_rules/nc_price_proposal.json` có `child` và `core/permissions.has_permission` đã cho trưởng khoa đọc phiếu có ít nhất một dòng của khoa mình. Nhưng trường `department` của bảng con NC Price Proposal Item, NC Proposal Dept Confirmation không có `ignore_user_permissions`: Frappe kiểm User Permission trên mọi trường Link của bảng con → phiếu nhiều khoa bị chặn. | Đặt `ignore_user_permissions = 1` cho 5 trường Link NC Department ở bảng con (mục 2.2) |
| YC-03 | Cao | `check_content_lock` (before_save) đã khóa nội dung ngoài "Nháp" (DI-07, ASM-007-03). Biên bản báo PUT vẫn qua: chưa rõ đường nào lọt. | Tái hiện bằng test trên các đường ghi (mục 2.3), sửa đường lọt; kiểm cùng quy tắc ở bộ định mức, lần tính giá đã khóa |
| YC-04 | Cao | `_html` của `api/procedure_workflow.py` ghép Letter Head + Print Format; ảnh `/files/...` (logo Letter Head, ảnh trong Text Editor) là đường dẫn tương đối → wkhtmltopdf tải qua `host_name` → lỗi khi `host_name` sai. | Nhúng ảnh nội bộ thành base64 trước khi gọi `get_pdf` (mục 2.4) |
| YC-05 | Trung bình | `Sensitivity.vue::money` dùng `frappe.format(..., Currency)` trả HTML `<div style='text-align: right'>` rồi in bằng `{{ }}`; "Unit price" chỉ có bản dịch ngữ cảnh "NC Item". | Dùng `format_currency` (chuỗi thuần); thêm bản dịch không ngữ cảnh; rà nhãn tiếng Anh còn lại |
| YC-06 | Trung bình | Đã có NC CPI Index, `reference.adjust`, `comparable_prices_bulk` gắn `adjusted`, `stats.summarize(use_adjusted)`, ô chọn "Use CPI-adjusted prices" trên Bàn so sánh giá — nhưng **mặc định tắt**, API mặc định `use_adjusted=0`, bảng tổng không hiện giá gốc cạnh giá hiệu chỉnh, tệp so sánh (FR-OUT-007) không có giá hiệu chỉnh. | Bật mặc định khi có chỉ số của tháng tính giá; trả cả hai bộ thống kê; thêm sheet hiệu chỉnh vào tệp so sánh (mục 2.5) |
| YC-07 | Thấp | `apply_action(..., acknowledged=...)` đã nhận danh sách tên dòng và kiểm phía máy chủ (`benchmark/proposal.py::approve_errors`). Thông báo lỗi nêu mã dịch vụ, số kiểu Anh. | Thêm tham số `acknowledged_rows` (bí danh), nhận cả mã dịch vụ; thông báo nêu tên dịch vụ, số kiểu Việt (mục 2.6) |
| YC-08 | Thấp | `get_export_options`, `_norm_set_for`, `_bundle_files` chỉ lấy `NC Service Cost.norm_set`; bộ định mức cận lâm sàng nằm ở bảng con `test_system_costs` (NC Test System Cost.norm_set). | Gộp cả bộ định mức của bảng con (mục 2.7) |
| YC-09 | Thấp | `exports/annex.py::PARACLINICAL_NOTE` cố định "…theo hệ thống xét nghiệm". | Chọn nhãn theo `NC Technical Service.cls_group` (mục 2.8) |
| YC-10 | Thấp | `core/notify.notify` tạo Notification Log; không đóng thông báo của bước trước. Đường dẫn thiếu cổng là cấu hình `host_name` (H-mục 1.2). | Hàm `notify.close_for_doc` gọi ở mỗi lần chuyển trạng thái quy trình và phương án giá (mục 2.9) |
| H-07 | Trung bình | NC Auditor chỉ có `read` (ASM-132). Chủ dự án quyết 01/12/2026: Kiểm soát được in, xuất. | Bật `print`, `export`, `report` cho NC Auditor trên DocType nghiệp vụ (AMD-NORM94-01, mục 2.10) |
| H-02 (phần mã) | Cao | CI chạy `version-15` (`.github/workflows/ci.yml:89`). | Rà mã với v16 (mục 2.1); mã phải chạy cả v15 và v16 cho đến khi người đổi CI (DEF-NORM94-01) |

### 1.2 Không thuộc Dev — việc của người vận hành (ghi để Lead chuyển người, không làm trong PR)

Agent không có quyền vào máy nghiệm thu `112.213.88.40:8100` và không được chạm staging/production ngoài luồng deploy (CLAUDE.md mục 3 điều 9). Các việc sau là cấu hình site, không sửa mã:

| Mã | Việc | Ghi chú |
| :-- | :-- | :-- |
| H-01 | Tên miền + TLS 1.2+, chuyển hướng HTTP→HTTPS, đổi mật khẩu Administrator, đặt lại `host_name` | NFR-SEC-001 |
| YC-04, YC-10 (phần cấu hình) | `bench --site <site> set-config host_name "<địa chỉ có cổng hoặc https://tên-miền>"`; cài wkhtmltopdf 0.12.6 bản patched qt | Bản sửa mã YC-04 làm PDF quy trình không còn phụ thuộc `host_name` |
| H-02 | Đổi CI sang `version-16`, sửa NFR-CMP-001, CLAUDE.md mục 4 | DEF-NORM94-01 (tệp chỉ đọc). Gỡ ERPNext khỏi site nghiệm thu hoặc xác nhận hook `company_restriction` không ảnh hưởng (CLAUDE.md mục 3 điều 4: app không phụ thuộc ERPNext; mã không cần sửa) |
| H-03 | Email Account gửi đi mặc định | `core/notify._email` đã chịu được thiếu tài khoản (ASM-002-14) |
| H-04 | `System Settings.language = vi` | Đã quyết ASM-NORM86-01 (cấu hình site) |
| H-05 | `number_format = #.###,##`, `date_format = dd-mm-yyyy`, `currency_precision = 0` cho VND | NFR-LOC-001; cấu hình site (ASM-NORM94-10) |
| H-06 | NC Settings `council_secretary = thuky.hd@anbinh.demo` | Dữ liệu site |
| Ghi chú 2 | Xóa TG-2026-001..005 (dữ liệu smoke) trước khi demo | `accounting_import`, `price_category` đã `reqd = 1` trong `nc_costing_run.json`; bản ghi thiếu là do tạo bằng mã bỏ kiểm bắt buộc — không sửa mã (ASM-NORM94-11) |

### 1.3 Không làm

- Sự kiện "Nhập tệp" (ghi chú 1 của biên bản): FR-AUD-004 chỉ đòi nhật ký **xuất** tệp; việc tạo bản ghi khi nhập đã có nhật ký theo FR-AUD-001 (`core/audit.on_doc_change`). Không thêm loại sự kiện mới (ASM-NORM94-12).
- AI, hiệu năng, sao lưu, mẫu TT 21 chính thức: biên bản ghi "chưa kiểm", không có lỗi.
- Không đổi luồng phương án giá (biên bản đã rút lại), không đổi phân bổ chi phí chung (đã rút lại).
- Không refactor ngoài các điểm trên. Phần "đã đạt" ở mục 6 biên bản phải giữ nguyên: toàn bộ test hiện có phải xanh.

## 2. Thiết kế từng yêu cầu

### 2.1 YC-01, H-02 — Khởi tạo bộ định mức, tương thích Frappe v16

**a) Nút "Khởi tạo bộ định mức" trên form NC Technical Service (SCR-DSK-006).**
- JS mới `normcore/public/js/technical_service_norm.js`, đăng ký thêm vào `doctype_js["NC Technical Service"]` qua `normcore/hook_registry/` (không sửa dòng FEAT-024 đã có; theo cách đăng ký hook dạng danh sách của NORM-60). Dùng lại `normcore.norm.create(procedure)` của `public/js/norm_create.js` (đã có `create_options`, hộp chọn hệ thống xét nghiệm, mở `norm-grid`).
- API mới (đọc) `normcore.api.norm.service_norm_sources(service)` → `[{procedure, department, department_name, version_no, effective_date}]`: các quy trình `workflow_state = "Đã ban hành"` của dịch vụ mà người dùng **đọc được** (`frappe.get_list` để áp phạm vi khoa) và có quyền `create` NC Norm Set. Không có quyền create NC Norm Set → `[]`.
- Hiển thị nút (nhóm "Định mức") khi danh sách khác rỗng. Một quy trình → gọi thẳng `normcore.norm.create`. Nhiều quy trình (nhiều khoa) → hộp thoại chọn "Khoa · Quy trình · Phiên bản" rồi gọi.
- Máy chủ vẫn kiểm quyền trong `create_norm_set` như cũ; nút chỉ là lối vào.

**b) Rà mã với v16.** Mở rộng `tests/unit/test_query_fields_v16.py` (tệp do PR #96 thêm, không phải test của FEAT cũ):
- quét thêm đối số `order_by`, `group_by` và khóa của `filters` dạng chuỗi có hàm SQL (`max(`, `min(`, `count(`, `sum(`, `avg(`, `ifnull(`, `coalesce(`, `date(`, `year(`, `month(`) trong `get_all/get_list/get_value/get_values/count/db.get_all`; quét cả `normcore/**/report/**/*.py`.
- Mỗi chỗ vi phạm sửa bằng `frappe.qb` (`frappe.query_builder.functions.Max/Count/Sum`) hoặc `order_by=... limit=1`, cùng mẫu PR #96. Kết quả không đổi.
- Grep thêm các API đã đổi ở v16 và ghi vào As-Built (không sửa nếu chạy được cả v15, v16): `frappe.db.get_value(..., as_dict=1)` với hàm SQL; `frappe.get_list(..., fields=["count(*)"])`; đường dẫn cứng `/app/` trong JS (v16 vẫn chuyển hướng `/app` → `/desk`, giữ nguyên).
- **Không** sửa `.github/` (chỉ đọc). Tiêu chí "unit test chạy trong CI trên đúng phiên bản sẽ triển khai" cần người đổi CI (DEF-NORM94-01); Dev ghi phiên bản Frappe của bench dev đã chạy vào implementation-log.

**c) Cờ "Cần cập nhật".** Theo FEAT-013 (ASM-013-06, technical-design FEAT-013 dòng 31, 56): `new_version` tạo bộ mới với `needs_update = 0` và `previous_version` = bộ cũ; bộ cũ **giữ** cờ cho đến khi bộ mới khóa thì chuyển "Đã thay thế" (DI-03). Đây là "đúng theo thiết kế" mà biên bản yêu cầu; Dev thêm một test tích hợp xác nhận cả chuỗi trên dữ liệu có cờ (mục 3, dòng 3).

### 2.2 YC-02 — Trưởng khoa mở, xác nhận phương án giá nhiều khoa

Nguyên nhân (đã xác minh trong JSON): Frappe kiểm User Permission (NC Department) trên mọi trường Link tới NC Department, **kể cả trong bảng con**, ngay cả khi `has_permission` của app cho phép. Phạm vi khoa của normcore nằm ở `core/permissions.py` + `scope_rules/` (đọc trường khoa của bản ghi cha hoặc dòng con qua `child`), nên Link trong bảng con không cần User Permission của Frappe.

Sửa (JSON DocType, thêm `"ignore_user_permissions": 1` cho trường `department`):

| DocType con | Cha | Lý do |
| :-- | :-- | :-- |
| NC Price Proposal Item | NC Price Proposal | YC-02 |
| NC Proposal Dept Confirmation | NC Price Proposal | YC-02 |
| NC Costing Run Department | NC Costing Run | Cùng lỗi tiềm ẩn ("bảng con liên khoa tương tự") |
| NC Equipment Allocation | NC Equipment | Cùng lỗi tiềm ẩn |
| NC Service Department | NC Technical Service | Cùng lỗi tiềm ẩn (dịch vụ: R cho mọi vai trò, ma trận mục 4) |

- Không đổi trường `department` của DocType cha (phạm vi khoa của cha giữ nguyên, kể cả lớp User Permission của Frappe).
- Không đổi `has_permission`, `permission_query_conditions`, `scope_rules`. Đổi JSON sau khi đã lên staging → `bench migrate` tự áp (không cần patch dữ liệu).
- `apply_action` "Xác nhận" đã kiểm đúng khoa (`_my_departments`, tham số `department`), ghi `confirmed_by`, `confirmed_on`, chuyển "Chờ phê duyệt" và báo NC Director khi đủ (FR-PRICE-005). Giữ nguyên; chỉ thêm test với người dùng thật có User Permission.
- Dòng của khoa khác chỉ đọc với trưởng khoa: đã đúng vì NC Department Head không có `write` trên NC Price Proposal (ma trận "R, A (khoa)"); ghi chú chỉ ghi vào dòng xác nhận của khoa mình (`apply_action` dòng 343).

### 2.3 YC-03 — Khóa nội dung quy trình ngoài "Nháp"

Quy tắc giữ như thiết kế FEAT-007 (FR-WF-008, DI-07, ASM-007-03): **ngoài "Nháp" không sửa nội dung**; chặt hơn đề xuất của biên bản (biên bản cho sửa ở "Chờ trưởng khoa duyệt"; thiết kế hiện hành bắt trưởng khoa "Từ chối" để trả về Nháp). Xem ASM-NORM94-02.

Việc của Dev:
1. **Tái hiện trước, sửa sau.** Viết test tích hợp `test_TC_WF_03_khoa_noi_dung_qua_moi_duong_ghi` (tệp mới `nc_procedure/doctype/nc_clinical_procedure/test_content_lock_paths.py`), người dùng NC Department Head **của khoa chủ trì** có User Permission khoa, quy trình ở từng trạng thái "Chờ hội đồng thẩm định", "Chờ ban hành", "Đã ban hành", đổi thật một giá trị nội dung (ví dụ `steps[0].description`, `overview`) qua từng đường:
   - `frappe.client.save(doc_dict)` (đường của PUT `/api/resource/...` cả v15 lẫn v16: `doc.update(data); doc.save()`); gọi đúng hàm Frappe dùng cho PUT REST (`frappe.api.v1.update_doc` nếu có, không thì `frappe.client.save`).
   - `frappe.client.set_value("NC Clinical Procedure", name, "overview", ...)`.
   - `frappe.client.set_value("<DocType bước>", <tên dòng>, "description", ...)` (ghi trực tiếp dòng con).
   - `frappe.get_doc("<DocType bước>", <tên dòng>).save()` (dòng con tự lưu, không qua cha).
   - Mỗi đường: bị từ chối với `frappe.ValidationError` hoặc `PermissionError`, thông báo tiếng Việt, và **giá trị trong CSDL không đổi** (đọc lại bằng `frappe.db.get_value`). Biên bản có thể đã gửi trường không tồn tại (Frappe bỏ qua và trả 200); test phải so CSDL, không chỉ mã HTTP.
2. Đường nào lọt thì sửa ở đúng đường đó:
   - Dòng con lưu độc lập: thêm `validate` cho DocType con của `CONTENT_TABLES` (`steps`, `resources`, `citations`) đọc trạng thái cha, ngoài "Nháp" thì `frappe.throw(_("Quy trình đang chờ duyệt hoặc đã ban hành, không sửa được"), title=_("Bản ghi đã khóa"))`.
   - Đường lưu cha: chuyển `check_content_lock` từ `before_save` lên đầu `validate` (sau `check_state_transition`) để chạy trước mọi xử lý gán mã; giữ nguyên nội dung hàm.
   - Không đổi `CONTENT_FIELDS` trừ khi test chỉ ra một trường nội dung bị thiếu; nếu thêm thì ghi vào implementation-log.
3. Cùng loại test (một trạng thái khóa, một đường `frappe.client.save` + một đường lưu dòng con) cho NC Norm Set "Đã khóa" (`nc_norm_set.py:177`) và NC Costing Run "Đã khóa" (`nc_costing_run.py:92`). Lọt thì sửa cùng cách.
4. Luồng sửa đổi: `create_revision` vẫn tạo bản nháp v+1 (TC-WF-05 hiện có phải xanh).

### 2.4 YC-04 — PDF quy trình không phụ thuộc mạng

Trong `api/procedure_workflow.py`:
- Hàm mới `_inline_local_assets(html) -> str`: tìm `src="..."` (và `url(...)` trong `style`) trỏ tới tệp nội bộ — đường dẫn bắt đầu `/files/`, `/private/files/`, `/assets/`, hoặc URL tuyệt đối có host trùng `frappe.utils.get_url()` — đọc tệp từ đĩa (`frappe.get_site_path("public", "files", ...)`, `frappe.get_site_path("private", "files", ...)`, `frappe.utils.get_bench_path()/sites/assets/...`), thay bằng `data:<mime>;base64,...`. Tệp không đọc được → bỏ thuộc tính `src` của thẻ đó (không để wkhtmltopdf gọi mạng) và ghi `frappe.log_error` một lần. URL ngoài (host khác) → bỏ, cùng cách.
- `_html(doc)` gọi `_inline_local_assets` trên phần head + body. `_pdf_bytes` giữ `get_pdf(...)`.
- Print Format "NC Clinical Procedure Standard" (`nc_procedure/print_format/nc_clinical_procedure_standard`): rà, không có `<link>`, `<script>`, ảnh tuyệt đối; nếu có thì bỏ (CSS viết trong `<style>`).
- Nội dung PDF không đổi: số hiệu, phiên bản, số quyết định, ngày hiệu lực, các bước, khối chữ ký, chữ "DỰ THẢO" cho bản nháp (TC-PROC-07).

### 2.5 YC-06 — Giá tham chiếu hiệu chỉnh CPI trên Bàn so sánh giá và tệp so sánh

Không tính mới: dùng `reference.adjust` / `adjusted_price` (BR-ADJ-009, ASM-026-08, làm tròn `Decimal` 2 chữ số `ROUND_HALF_UP`); tháng đích = tháng của `costing_date` của lần tính (như FEAT-028 đang dùng trong `comparable_prices_bulk`).

API `normcore.api.price_compare`:
- `get_comparison(run, ..., use_adjusted=0)`: **giữ mặc định 0** (các test FEAT-028, FEAT-030 hiện có không truyền tham số; ASM-NORM94-03). Bổ sung vào kết quả:
  - `cpi`: `{"available": bool, "target_month": "YYYY-MM", "index_target": float|None}` — `available` = có NC CPI Index > 0 cho tháng đích.
  - Khi `use_adjusted = 1`: mỗi dòng thêm `raw` = kết quả `stats.summarize(..., use_adjusted=False)` trên cùng tập giá (min, median, max, deviation_pct của giá gốc), và giữ `adjusted_missing` như hiện có. Thống kê chính (min/median/max/deviation_pct) là của giá hiệu chỉnh.
- `get_service_detail`: thêm `cpi` như trên; bảng giá chi tiết đã có cột giá hiệu chỉnh (PriceCompare.vue:150), thêm `index_effective`, `index_target` vào mỗi giá để hiển thị.
- `generate_suggestions` không đổi.

Tệp so sánh (FR-OUT-007, `price_proposal.comparison_data` / `exports/price_comparison.build_workbook`):
- `comparison_data(..., use_adjusted=None)`: `None` → tự bật khi `cpi.available`. Sheet hiện có giữ nguyên cột (không làm vỡ test FEAT-030). Thêm **sheet mới** "Hiệu chỉnh CPI": dòng đầu "Chỉ số giá tháng {MM/YYYY}: {index}", rồi theo dịch vụ: Mã · Tên · Trung vị giá gốc · Trung vị giá hiệu chỉnh · Thấp nhất/Cao nhất hiệu chỉnh · Số giá thiếu chỉ số. Không có CPI tháng đích → sheet có một dòng "Chưa có chỉ số giá của tháng tính giá; dùng giá gốc".
- Kiểm với TC-BM-04 (200.000 ở chỉ số 100, tháng tính 104 → 208.000) và ví dụ biên bản AB-XN-CRE (36.000 × 106,34 / 102,26).

### 2.6 YC-07 — Xác nhận dòng dưới giá thành qua API

`normcore.api.price_proposal.apply_action(proposal, action, reason=None, acknowledged=None, department=None, note=None, acknowledged_rows=None)`:
- `acknowledged_rows` là bí danh của `acknowledged` (JSON list hoặc list); hai tham số cùng có thì hợp lại. Mỗi phần tử là **tên dòng** (`NC Price Proposal Item.name`) **hoặc mã dịch vụ** (`technical_service`) của dòng; ánh xạ về tên dòng trước khi gọi `logic.approve_errors`.
- Hộp thoại phê duyệt (`nc_price_proposal.js`) gửi `acknowledged_rows` (cùng API, không logic riêng ở client).
- Thông báo thiếu xác nhận (`benchmark/proposal.py::approve_errors`): nêu "Dòng {mã} · {tên dịch vụ}: giá đề xuất {x} thấp hơn giá thành toàn bộ {y}, Giám đốc cần xác nhận riêng dòng này"; số theo kiểu Việt (dấu chấm nghìn, dấu phẩy thập phân). Tên dịch vụ: `api` truyền thêm `service_name` vào `items` (hàm thuần không gọi frappe). Hàm định dạng số: dùng hàm định dạng tiền Việt sẵn có trong `normcore/exports/` nếu có, không có thì viết `_vn_money(d)` trong `benchmark/proposal.py` (thuần, có test đơn vị).
- Kiểm thử: test hiện có dùng `acknowledged` phải xanh nguyên.

### 2.7 YC-08 — Đủ bộ định mức cận lâm sàng trong "Xuất hồ sơ"

`api/export.py`: hàm mới `_run_norm_sets(run) -> list[dict]` = hợp (giữ thứ tự, không trùng) của
1. `NC Service Cost.norm_set` của lần tính, và
2. `NC Test System Cost.norm_set` (bảng con `test_system_costs`, `parenttype = "NC Service Cost"`, `parent in` các NC Service Cost của lần tính); kèm `service_code`, `department` của dịch vụ cha và `test_system`.

Dùng ở ba chỗ: `get_export_options` (danh sách `norm_sets`), `_norm_set_for` (kiểm bộ thuộc lần tính: thay `frappe.db.exists(COST, {..., "norm_set": name})` bằng kiểm trong `_run_norm_sets`), `_bundle_files` (tệp nén "Toàn bộ hồ sơ"). Lọc quyền đọc từng bộ như hiện có.

### 2.8 YC-09 — Nhãn Phụ lục II theo loại dịch vụ cận lâm sàng

`exports/annex.py`: thay hằng `PARACLINICAL_NOTE` bằng hàm thuần `paraclinical_note(cls_group) -> str`:

| `cls_group` | Nhãn |
| :-- | :-- |
| Hóa sinh, Miễn dịch, Huyết học, Vi sinh, Giải phẫu bệnh | "Bình quân gia quyền theo hệ thống xét nghiệm" |
| Chẩn đoán hình ảnh, Thăm dò chức năng | "Bình quân gia quyền theo hệ thống thiết bị" |
| Khác, trống | "Bình quân gia quyền theo hệ thống xét nghiệm/thiết bị" |

`cls_group` lấy từ NC Technical Service của dịch vụ (dữ liệu dịch vụ đưa vào ngữ cảnh Phụ lục ở `api/export.py::_service_row`). Giữ tên hằng cũ làm giá trị nhãn xét nghiệm nếu test hiện có import nó.

### 2.9 YC-10 — Thông báo cũ tự đóng

`core/notify.py`: hàm mới `close_for_doc(ref_doctype, ref_name, keep_after=None) -> int`: đặt `read = 1` cho mọi Notification Log `type = "Alert"`, `document_type`, `document_name` khớp, `read = 0` (dùng `frappe.db.set_value` theo danh sách tên, không xóa). Trả số bản ghi đã đóng.

Gọi ở đầu mỗi lần chuyển trạng thái, **trước** khi tạo thông báo mới:
- `api/procedure_workflow.py` — mọi hành động của `apply_action`, `withdraw`, `publish` và tác vụ hiệu lực ngày đến hạn (bản cũ chuyển "Đã thay thế": đóng thông báo của bản cũ).
- `api/price_proposal.py::_transition`.

Không đổi người nhận, tiêu đề, chống trùng của `notify` (TC-NOTI-01, TC-WF-01 hiện có phải xanh). Đường dẫn trong thông báo trong ứng dụng là route tương đối của Desk (không phụ thuộc cổng); đường dẫn email dùng `get_url()` → cần `host_name` (mục 1.2).

### 2.10 H-07 — NC Auditor được in, xuất (AMD-NORM94-01)

- Mọi DocType nghiệp vụ có dòng NC Auditor `read = 1` (DocType `NC ` không phải bảng con, trừ NC Settings và DocType cấu hình AI nếu ma trận để R): thêm `print = 1`, `export = 1`, `report = 1` ở permlevel 0. Giữ `write/create/delete/submit/cancel/amend/import/share/set_user_permissions = 0` và không gán NC Auditor vào Workflow (`readonly.WRITE_PTYPES`, NC-06 của `check_conventions.py` không đổi).
- Sửa trong DocType JSON (là fixtures của app), không sửa tay trên site. Nếu có ma trận quyền khai ở `scripts/conventions/perm_matrix/` hoặc test so cờ quyền chính xác (TC-ACC-04, TC-CLS-44): cập nhật đúng cờ mới theo AMD-NORM94-01, giữ so khớp đủ (xem ASM-NORM94-08: điều kiện đổi giá trị mong đợi đã được BA duyệt trước).
- Hộp thoại "Xuất hồ sơ": `api/export.py` và `procedure_workflow.download_pdf/download_docx` đã kiểm bằng quyền `read` → NC Auditor dùng được; mỗi lần xuất đã ghi "Xuất tệp" (`audit.log_export`). Dev xác nhận bằng test: NC Auditor xuất được Phụ lục II, giải trình PDF, bộ định mức xlsx/pdf, PDF/DOCX quy trình, và Export danh sách (`frappe.desk.reportview.export_query`) không còn 403; vẫn bị từ chối mọi thao tác ghi (TC-CLS-44).

## 3. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR / YC | Test (tên đề xuất) |
| :-: | :-- | :-- | :-- | :-- |
| 1 | Khởi tạo bộ định mức từ quy trình đã ban hành 6 dòng nguồn lực → bộ nháp 6 dòng, mỗi dòng mang mã bước, mã dòng gốc; `version_no` tự tăng | TC-NORM-01 | FR-NORM-001 / YC-01 | `api/test_norm.py::test_TC_NORM_01_*` (đã có, phải xanh) |
| 2 | `new_version` trên bộ có `needs_update = 1` tạo v+1 với `needs_update = 0`, `previous_version` = bộ cũ; dòng mang sang đúng TC-NORM-08 | TC-NORM-08 | FR-NORM-015 / YC-01 | `api/test_norm_version.py::test_TC_NORM_08_*` (đã có) + `test_YC01_new_version_co_can_cap_nhat` |
| 3 | Không còn hàm SQL dạng chuỗi trong `fields`, `pluck`, `order_by`, `group_by`, khóa `filters` của truy vấn ORM ở mã app | — | NFR-CMP-001 (H-02) / YC-01 | `tests/unit/test_query_fields_v16.py` (mở rộng) |
| 4 | Form dịch vụ có quy trình đã ban hành đọc được + quyền create NC Norm Set → có nút "Khởi tạo bộ định mức"; `service_norm_sources` trả đúng danh sách theo phạm vi khoa; NC Auditor, NC Clinician khoa khác → `[]` | — | FR-NORM-001, SCR-DSK-006 / YC-01 | `api/test_norm.py::test_YC01_service_norm_sources_*`, `tests/unit/test_form_buttons_i18n.py` (nút có `__()` và bản dịch) |
| 5 | Phương án có dòng của 3 khoa: từng trưởng khoa (có User Permission khoa) mở được phiếu (`has_permission` + `frappe.get_doc` + `get_proposal`), xác nhận được khoa mình; xác nhận khoa khác → PermissionError. Sau khoa thứ nhất, thứ hai: "Chờ khoa xác nhận"; sau khoa thứ ba: "Chờ phê duyệt", NC Director có thông báo | TC-PRICE-04 | FR-PRICE-004, 005, FR-ACC-003 / YC-02 | `api/test_price_proposal.py::test_TC_PRICE_04_truong_khoa_user_permission_nhieu_khoa` |
| 6 | Cùng phiếu: NC Clinician không đọc được; NC Auditor đọc được, mọi `apply_action` bị từ chối; NC Finance đọc/ghi như cũ; trưởng khoa của khoa không có dòng nào không thấy phiếu trong danh sách và không mở được | TC-PRICE-04 | FR-ACC-003, FR-ACC-007 / YC-02 | `test_YC02_quyen_vai_tro_khac` |
| 7 | Phạm vi khoa của DocType khác không nới: trưởng khoa vẫn không đọc được NC Norm Set, NC Clinical Procedure, NC Equipment của khoa khác; ma trận quyền FEAT-001/039 xanh | TC-ACC-04 | FR-ACC-003 / YC-02 | test quyền hiện có + `test_YC02_cha_van_hep_theo_khoa` |
| 8 | Phê duyệt (TC-PRICE-05, 06) vẫn đúng sau bản sửa | TC-PRICE-05, TC-PRICE-06 | FR-PRICE-006..008 | test đã có, phải xanh |
| 9 | Quy trình "Chờ hội đồng thẩm định", "Chờ ban hành", "Đã ban hành": sửa nội dung bằng trưởng khoa khoa chủ trì qua mọi đường ở mục 2.3 → bị từ chối, thông báo tiếng Việt, CSDL không đổi | TC-WF-03 | FR-WF-008, DI-07 / YC-03 | `test_content_lock_paths.py::test_TC_WF_03_khoa_noi_dung_qua_moi_duong_ghi` |
| 10 | Bộ định mức "Đã khóa" và lần tính giá "Đã khóa" không sửa được qua `frappe.client.save` và qua lưu dòng con | — | DI-06, FR-COST (khóa) / YC-03 | `test_YC03_bo_dinh_muc_lan_tinh_da_khoa` |
| 11 | `create_revision` vẫn tạo bản v+1 đúng mã bước | TC-WF-05 | FR-WF-009 / YC-03 | test đã có |
| 12 | `download_pdf` của quy trình Nháp và Đã ban hành trả nội dung bắt đầu `%PDF`, kể cả khi Letter Head mặc định có `<img src="/files/logo.png">` và `host_name` trỏ cổng không mở; HTML đưa vào `get_pdf` không còn `src` tới `/files/`, `/assets/` | TC-PROC-07 | FR-PROC-010 / YC-04 | `api/test_procedure_print.py::test_TC_PROC_07_pdf_*` (đã có) + `test_YC04_pdf_nhung_anh_noi_bo`; đơn vị `_inline_local_assets` |
| 13 | Trang độ nhạy: cột Gốc, Thử, Chênh lệch là chuỗi thuần, không có thẻ HTML; nhãn "Unit price" ra "Đơn giá"; giá thử khác giá gốc, lần tính gốc không đổi | TC-CLS-40 | FR-COST-030 / YC-05 | `tests/unit/test_sensitivity_ui.py::test_YC05_*` (quét `Sensitivity.vue` không dùng `frappe.format(` cho tiền; mọi `__()` có bản dịch không ngữ cảnh) + `api/test_costing_sensitivity.py` (đã có) |
| 14 | Giá 200.000 chỉ số 100, tháng tính 104 → 208.000 | TC-BM-04 | FR-BM-006, BR-ADJ-009 / YC-06 | test đã có của FEAT-026, phải xanh |
| 15 | `get_comparison(run, use_adjusted=1)`: trung vị là của giá hiệu chỉnh, `raw.median` là của giá gốc, `cpi.target_month`, `cpi.index_target` đúng; thiếu chỉ số → dùng giá gốc và `adjusted_missing` > 0; `use_adjusted` không truyền → kết quả như cũ | TC-BM-04 | FR-BM-006, FR-ADJ-002 / YC-06 | `api/test_price_compare.py::test_YC06_*` |
| 16 | Tệp so sánh có sheet "Hiệu chỉnh CPI" với tháng chỉ số và trung vị gốc/hiệu chỉnh; sheet cũ giữ nguyên | — | FR-OUT-007 / YC-06 | `api/test_price_proposal.py::test_YC06_tep_so_sanh_co_sheet_cpi` |
| 17 | `apply_action("Phê duyệt", acknowledged_rows=[...])` với đủ dòng dưới giá thành (tên dòng hoặc mã dịch vụ) → phê duyệt được; thiếu dòng → lỗi nêu mã và tên dịch vụ, số kiểu Việt; `acknowledged` cũ vẫn chạy | — | FR-PRICE-003 / YC-07 | `test_YC07_*`; đơn vị `approve_errors` |
| 18 | Lần tính có dịch vụ lâm sàng và cận lâm sàng: `get_export_options` liệt kê đủ bộ định mức (của dịch vụ và của hệ thống xét nghiệm); `export_file("norm_set_xlsx", run, norm_set=<bộ cận lâm sàng>)` qua kiểm "thuộc lần tính"; tệp nén có đủ | — | FR-OUT-006, FR-OUT-009 / YC-08 | `api/test_export.py::test_YC08_*` |
| 19 | Phụ lục II: dịch vụ Hóa sinh → "…hệ thống xét nghiệm"; dịch vụ Chẩn đoán hình ảnh → "…hệ thống thiết bị" | — | FR-OUT-001 / YC-09 | đơn vị `paraclinical_note` + `test_YC09_*` |
| 20 | Gửi duyệt quy trình → trưởng khoa có thông báo kèm liên kết; sau khi trưởng khoa duyệt, thông báo "chờ trưởng khoa" của bản ghi đó `read = 1`; ban hành xong, thông báo "chờ ban hành" của giám đốc `read = 1`; bản cũ chuyển "Đã thay thế" thì thông báo của bản cũ `read = 1` | TC-NOTI-01, TC-WF-01 | FR-NOTI-001, 003 / YC-10 | `core/test_notify.py::test_YC10_*` + test đã có |
| 21 | NC Auditor: có `print`, `export`, `report` trên DocType nghiệp vụ; xuất danh sách (export_query) được; xuất Phụ lục, giải trình, bộ định mức, PDF/DOCX quy trình được và mỗi lần có sự kiện "Xuất tệp"; mọi thao tác ghi, xóa, duyệt vẫn bị từ chối; `read_only_violations()` rỗng | TC-CLS-44, TC-ACC-04 | FR-ACC-007, FR-AUD-004 / H-07 | `tests/test_feat_039.py` (đã có) + `test_H07_auditor_in_xuat` |
| 22 | Toàn bộ: pytest unit + golden, `bench run-tests --app normcore`, `check_conventions.py`, golden_engine/golden_cls, `build_rtm.py` 0 vấn đề | — | CLAUDE.md mục 8 | Task cuối |

## 4. Tệp sẽ sửa

- `normcore/api/norm.py` (thêm `service_norm_sources`), `normcore/public/js/technical_service_norm.js` (mới), `normcore/hook_registry/` (đăng ký doctype_js), `normcore/tests/unit/test_query_fields_v16.py`, các tệp có truy vấn vi phạm do test này chỉ ra.
- JSON: `nc_price_proposal_item.json`, `nc_proposal_dept_confirmation.json`, `nc_costing_run_department.json`, `nc_equipment_allocation.json`, `nc_service_department.json`.
- `normcore/nc_procedure/doctype/nc_clinical_procedure/nc_clinical_procedure.py` và controller DocType con của bước/nguồn lực/trích dẫn (nếu test chỉ ra đường lọt); tương tự `nc_norm_set.py`, `nc_costing_run.py` (chỉ khi lọt).
- `normcore/api/procedure_workflow.py` (`_inline_local_assets`, `close_for_doc`), `normcore/nc_procedure/print_format/nc_clinical_procedure_standard/*.json` (nếu có tài nguyên ngoài).
- `normcore/public/js/sensitivity/Sensitivity.vue`, `normcore/translations/vi.d/NORM-94.csv` (mới).
- `normcore/api/price_compare.py`, `normcore/public/js/price_compare/PriceCompare.vue`, `normcore/api/price_proposal.py`, `normcore/exports/price_comparison.py`, `normcore/benchmark/proposal.py`, `normcore/nc_benchmark/doctype/nc_price_proposal/nc_price_proposal.js`.
- `normcore/api/export.py`, `normcore/exports/annex.py`.
- `normcore/core/notify.py`.
- DocType JSON có quyền NC Auditor (H-07); `scripts/conventions/perm_matrix/NORM-94.*` nếu cách khai ma trận cần.
- `docs/data-model.md` mục 4 (đã sửa trong thiết kế này theo AMD-NORM94-01).

## 5. Rủi ro

- **YC-02** — `ignore_user_permissions` trên bảng con bỏ lớp kiểm User Permission của Frappe ở các dòng đó. An toàn vì phạm vi khoa của cha do `core/permissions` quyết; tiêu chí 7 bắt kiểm lại. Không đặt cờ này ở trường của DocType cha.
- **YC-03** — Chưa biết đường lọt; nếu mọi đường đều đã chặn trên bench dev, Dev ghi kết quả test (CSDL không đổi) vào implementation-log và As-Built, nêu khả năng biên bản gửi trường không tồn tại hoặc site nghiệm thu chạy bản cũ; vẫn giữ test mới làm hồi quy.
- **YC-04** — Nhúng base64 làm HTML lớn hơn; chỉ áp cho PDF quy trình.
- **H-02** — CI vẫn v15 tới khi người đổi `.github` (DEF-NORM94-01); quét tĩnh là lưới an toàn duy nhất cho lỗi chỉ có ở v16.
- **H-07** — Tăng quyền đọc ra ngoài (in, xuất) cho NC Auditor: đúng quyết định chủ dự án, vẫn ghi nhật ký xuất (FR-AUD-004).
