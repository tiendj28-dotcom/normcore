# As-Built NORM-94 — Sửa lỗi theo biên bản nghiệm thu đợt 1–5

Issue NORM-94. Nguồn: tệp đính kèm "NormCore-Yeu-cau-sua-loi-2026-12-01.docx" (YC-01..YC-10, H-01..H-07). Thiết kế: `docs/features/NORM-94/technical-design.md`; nhật ký chạy: `docs/features/NORM-94/implementation-log.md`. Phiên bản app: `normcore.__version__ = "0.0.1"` (không đổi trong PR này). Frappe của bench dev: 15.127.1 (CI vẫn `version-15`, xem DEF-NORM94-01).
Giới hạn: (1) giao diện chưa thao tác bằng trình duyệt, chỉ có test tĩnh và `bench build` đạt; (2) tiêu chí "unit test chạy trong CI trên v16" của YC-01 chỉ đạt khi người đổi CI sang `version-16`.

## Theo từng yêu cầu

### YC-01 — Khởi tạo bộ định mức (chặn)
- Tệp: `normcore/api/norm_sources.py` (`service_norm_sources`, API đọc mới), `normcore/public/js/technical_service_norm.js` (nút "Khởi tạo bộ định mức" nhóm "Bộ định mức" trên form NC Technical Service, dùng `normcore.norm.create`), `normcore/hook_registry/NORM-94.json` (đăng ký JS qua `app_include_js`), `normcore/translations/vi.d/NORM-94.csv`.
- Lý do: `next_version` đã sửa ở PR #96; form dịch vụ chưa có lối vào. API tách khỏi `api/norm.py` vì test FEAT-025/038 (AMD-025-02) đòi `api/norm.py` không đổi so với `origin/develop`.
- Kiểm: `api/test_norm.py::TestYC01NguonKhoiTao`, `api/test_norm_version.py::test_YC01_new_version_co_can_cap_nhat` (cờ `needs_update`, đúng FEAT-013: bộ cũ giữ cờ tới khi bộ mới khóa), `tests/unit/test_norm94_service_button.py`.
- Ảnh hưởng dữ liệu: không.

### H-02 (phần mã) — tương thích Frappe v16
- Tệp: `normcore/tests/unit/test_query_fields_v16.py` (thêm quét `order_by`, `group_by`, khóa `filters`; mã report nằm trong phạm vi quét).
- Kết quả: không có chỗ vi phạm nào trong mã app. Mã chạy cả v15, v16. `.github/`, CLAUDE.md, NFR-CMP-001 vẫn ghi v15 (DEF-NORM94-01, việc của người).
- Kiểm: `pytest normcore/tests/unit/test_query_fields_v16.py`.

### YC-02 — Trưởng khoa mở, xác nhận phương án giá nhiều khoa (chặn)
- Tệp: JSON của 5 bảng con: NC Price Proposal Item, NC Proposal Dept Confirmation, NC Costing Run Department, NC Equipment Allocation, NC Service Department — trường `department` thêm `ignore_user_permissions = 1`.
- Lý do: Frappe kiểm User Permission trên mọi trường Link, kể cả trong bảng con, nên phiếu nhiều khoa bị chặn với trưởng khoa có User Permission áp mọi DocType. Phạm vi khoa của DocType cha giữ nguyên (`core/permissions`, `scope_rules`).
- Kiểm: `api/test_price_proposal.py::TestYC02UserPermission` (đỏ trước khi sửa, xanh sau).
- Ảnh hưởng dữ liệu: không; `bench migrate` tự áp JSON.

### YC-03 — Khóa nội dung quy trình ngoài "Nháp" (cao)
- Tệp: `nc_clinical_procedure.py` (`guard_child_row`), controller NC Procedure Step, NC Procedure Resource, NC Procedure Citation (`validate`).
- Kết quả tái hiện: `frappe.client.save` (đường PUT), `set_value` trên cha, `set_value` trên dòng con đã bị chặn, CSDL không đổi. Đường lọt: lưu độc lập một dòng con (`get_doc(dòng).save()`); đã chặn. Bộ định mức "Đã khóa" và lần tính "Đã khóa" không đường nào lọt.
- Kiểm: `test_content_lock_paths.py::test_TC_WF_03_khoa_noi_dung_qua_moi_duong_ghi`, `api/test_norm94_locks.py`; TC-WF-03, TC-WF-05 hiện có xanh.
- Ghi chú: nếu site nghiệm thu vẫn sửa được qua PUT, nguyên nhân có thể là biên bản gửi trường không tồn tại (Frappe bỏ qua, trả 200) hoặc site chạy bản cũ.

### YC-04 — PDF quy trình không phụ thuộc mạng (cao)
- Tệp: `normcore/procedure/assets.py` (thuần), `api/procedure_workflow.py` (`_inline_local_assets`, `_local_asset`, gọi trong `_html`).
- Lý do: ảnh `/files/...` (Letter Head) là đường dẫn tương đối, wkhtmltopdf tải qua `host_name` nên lỗi khi `host_name` sai. Ảnh nội bộ đổi thành data URI; ảnh không đọc được hoặc ngoài site thành GIF trong suốt (thẻ `img` thiếu `src` làm Frappe lỗi).
- Kiểm: `tests/unit/test_procedure_assets.py`, `api/test_procedure_print.py::TestYC04PdfNhungAnh`.

### YC-05 — Trang độ nhạy (trung bình)
- Tệp: `public/js/sensitivity/Sensitivity.vue` (`money` dùng `format_currency`), `vi.d/NORM-94.csv` ("Unit price" → "Đơn giá" không ngữ cảnh).
- Kiểm: `tests/unit/test_sensitivity_ui.py::TestYC05`.

### YC-06 — Giá hiệu chỉnh CPI (trung bình)
- Tệp: `api/price_compare.py` (`cpi`, `raw`, `adjusted_missing`), `public/js/price_compare/PriceCompare.vue`, `exports/price_comparison.py` (sheet "Hiệu chỉnh CPI"), `api/price_proposal.py::comparison_data`.
- Không có công thức mới: dùng `benchmark/reference.adjust` (BR-ADJ-009). Mặc định API `use_adjusted=0` giữ nguyên; giao diện tự bật khi có chỉ số của tháng tính giá.
- Kiểm: `api/test_price_compare.py::TestYC06Cpi`, `api/test_price_proposal.py::TestYC06ComparisonCpi`, `tests/unit/test_exports_price_comparison.py`, `tests/unit/test_norm94_price_compare_ui.py`; TC-BM-04 xanh.
- Khác thiết kế: sheet CPI chỉ thêm khi dữ liệu có khóa `cpi` (test đơn vị cũ đòi đúng ba sheet).

### YC-07 — Xác nhận dòng dưới giá thành qua API (thấp)
- Tệp: `api/price_proposal.py` (`acknowledged_rows`, `_ack_names`), `benchmark/proposal.py` (`approve_errors`, `_vn_money`).
- Kiểm: `api/test_price_proposal.py::TestYC07Acknowledged`, `tests/unit/test_price_proposal_logic.py::TestYC07`.
- Khác thiết kế: hộp thoại `nc_price_proposal.js` vẫn gửi `acknowledged` (test FEAT-030 đòi chuỗi này); API nhận cả hai tham số.

### YC-08 — Đủ bộ định mức cận lâm sàng khi xuất hồ sơ (thấp)
- Tệp: `api/export.py` (`_run_norm_sets` dùng ở `get_export_options`, `_norm_set_for`, `_bundle_files`).
- Kiểm: `api/test_export.py::TestYC08NormSetsCls`.

### YC-09 — Nhãn Phụ lục II (thấp)
- Tệp: `exports/annex.py` (`paraclinical_note`, `LAB_NOTE`, `DEVICE_NOTE`; `PARACLINICAL_NOTE` thành nhãn chung), `api/export.py::_annex_data` (đưa `cls_group`).
- Kiểm: `tests/unit/test_exports_annex.py::TestYC09`, `api/test_export.py::test_YC09_phu_luc_ii_nhan_theo_nhom`.

### YC-10 — Thông báo cũ tự đóng (thấp)
- Tệp: `core/notify.py` (`close_for_doc`), lời gọi ở `api/procedure_workflow.py` (`_after_action`, `_withdraw`, `supersede_due`) và `api/price_proposal.py::_transition`.
- Kiểm: `core/test_notify.py::TestYC10CloseForDoc`, `api/test_procedure_workflow.py::TestYC10ThongBaoTuDong`, `api/test_price_proposal.py::TestYC10Notifications`.

### H-07 — NC Auditor được in, xuất (AMD-NORM94-01)
- Tệp: 44 JSON DocType có dòng NC Auditor `read = 1` thêm `print`, `export`, `report` = 1 (trừ hai bảng đơn NC Settings, NC AI Settings). Cờ ghi giữ 0.
- Kiểm: `tests/test_norm94_h07.py::test_H07_auditor_in_xuat` (đỏ khi bỏ cờ của NC Norm Set); TC-CLS-44, TC-ACC-04 xanh, không phải đổi giá trị mong đợi (ASM-NORM94-08 không phải dùng).

## Việc vận hành (không thuộc PR, người làm)
H-01 HTTPS và đổi mật khẩu Administrator; `host_name` có cổng và wkhtmltopdf bản patched qt (YC-04, YC-10); đổi CI sang `version-16` và sửa NFR-CMP-001, CLAUDE.md mục 4 (DEF-NORM94-01); H-03 Email Account gửi đi; H-04 `System Settings.language = vi`; H-05 `number_format = #.###,##`, `date_format = dd-mm-yyyy`, `currency_precision = 0`; H-06 `NC Settings.council_secretary`; xóa TG-2026-001..005; gỡ ERPNext khỏi site nghiệm thu hoặc xác nhận hook `company_restriction` không ảnh hưởng.

## Giả định, quyết định
ASM-NORM94-01..12 (`docs/decisions/assumptions/NORM-94.md`), AMD-NORM94-01, DEF-NORM94-01, CF-005.
