# NORM-94 — Danh sách việc

Thiết kế: `technical-design.md` (TD), `ui-design.md` (UI). Thứ tự theo đợt của biên bản: chặn → cao → trung bình/thấp. Mỗi task một commit `NORM-94 Txx: ...`. Mọi lệnh bench qua `scripts/with_bench.sh '<lệnh>'` (migrate và test trong cùng một lần gọi). Viết test trước, chạy thấy đỏ (hoặc ghi rõ "đã xanh trước khi sửa" nếu hành vi đã đúng), rồi sửa.

**Đợt 1 — chặn**

- [x] T01 YC-02: test `test_TC_PRICE_04_truong_khoa_user_permission_nhieu_khoa`, `test_YC02_quyen_vai_tro_khac`, `test_YC02_cha_van_hep_theo_khoa` (TD 2.2, tiêu chí 5–7; người dùng thật có User Permission NC Department, phiếu 3 khoa); đặt `ignore_user_permissions = 1` cho 5 trường bảng con — done-when: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_price_proposal'` xanh, test mới đỏ trước khi sửa JSON
- [x] T02 YC-01 (a): API `service_norm_sources` + test `test_YC01_service_norm_sources_*` (TD 2.1a, tiêu chí 4) — done-when: `run-tests --module normcore.api.test_norm` xanh
- [x] T03 YC-01 (a): nút "Khởi tạo bộ định mức" trên form NC Technical Service (`technical_service_norm.js`, đăng ký qua `hook_registry/`, bản dịch `vi.d/NORM-94.csv`; UI mục 1) — done-when: `pytest normcore/tests/unit/test_form_buttons_i18n.py` xanh; `bench build --app normcore` không lỗi
- [ ] T04 YC-01 (c): test `test_YC01_new_version_co_can_cap_nhat` (TD 2.1c, tiêu chí 2) — done-when: `run-tests --module normcore.api.test_norm_version` xanh
- [ ] T05 H-02: mở rộng `tests/unit/test_query_fields_v16.py` (order_by, group_by, khóa filters, report) và sửa mọi chỗ vi phạm bằng `frappe.qb`/`order_by+limit` (TD 2.1b, tiêu chí 3); ghi phiên bản Frappe của bench dev vào implementation-log — done-when: `pytest normcore/tests/unit/test_query_fields_v16.py` xanh và `run-tests --app normcore` xanh

**Đợt 2 — cao**

- [ ] T06 YC-03: `test_content_lock_paths.py::test_TC_WF_03_khoa_noi_dung_qua_moi_duong_ghi` cho 3 trạng thái × 4 đường ghi, so CSDL (TD 2.3 bước 1, tiêu chí 9); sửa đường lọt (TD 2.3 bước 2); ghi vào implementation-log đường nào lọt hoặc "không đường nào lọt" kèm đầu ra — done-when: `run-tests --module normcore.nc_procedure.doctype.nc_clinical_procedure.test_content_lock_paths` xanh; TC-WF-05 hiện có xanh
- [ ] T07 YC-03: `test_YC03_bo_dinh_muc_lan_tinh_da_khoa` (TD 2.3 bước 3, tiêu chí 10), sửa nếu lọt — done-when: test xanh
- [ ] T08 YC-04: `_inline_local_assets` + test đơn vị/tích hợp `test_YC04_pdf_nhung_anh_noi_bo` (Letter Head có `<img src="/files/...">`, `host_name` trỏ cổng đóng) (TD 2.4, tiêu chí 12) — done-when: `run-tests --module normcore.api.test_procedure_print` xanh, nội dung trả về bắt đầu `%PDF`
- [ ] T09 H-07: thêm `print`, `export`, `report` cho NC Auditor trên DocType nghiệp vụ (AMD-NORM94-01); cập nhật ma trận khai báo/test so cờ theo ASM-NORM94-08; test `test_H07_auditor_in_xuat` (TD 2.10, tiêu chí 21) — done-when: `python3 scripts/check_conventions.py` 0 lỗi; `run-tests --app normcore` xanh (gồm TC-CLS-44, TC-ACC-04)

**Đợt 3 — trung bình, thấp**

- [ ] T10 YC-05: `Sensitivity.vue` dùng `format_currency` (chuỗi thuần), bản dịch không ngữ cảnh cho "Unit price" và mọi chuỗi `__()` của trang; test `test_YC05_*` trong `tests/unit/test_sensitivity_ui.py` (TD/UI, tiêu chí 13) — done-when: `pytest normcore/tests/unit/test_sensitivity_ui.py` xanh; `bench build --app normcore` không lỗi
- [ ] T11 YC-06: `cpi`, `raw` trong `get_comparison`/`get_service_detail`; test `test_YC06_*` (TD 2.5, tiêu chí 15; số liệu theo TC-BM-04) — done-when: `run-tests --module normcore.api.test_price_compare` xanh; TC-BM-04 hiện có xanh
- [ ] T12 YC-06: Bàn so sánh giá tự bật ô hiệu chỉnh, hiện giá gốc cạnh giá hiệu chỉnh, nhãn tháng chỉ số (UI mục 3) — done-when: `pytest normcore/tests/unit/test_feat_026_ui.py` và test UI price-compare hiện có xanh; `bench build` không lỗi
- [ ] T13 YC-06: sheet "Hiệu chỉnh CPI" trong tệp so sánh; `test_YC06_tep_so_sanh_co_sheet_cpi` (tiêu chí 16) — done-when: `run-tests --module normcore.api.test_price_proposal` xanh
- [ ] T14 YC-07: `acknowledged_rows`, ánh xạ mã dịch vụ, thông báo nêu tên dịch vụ và số kiểu Việt; hộp thoại dùng `acknowledged_rows`; test đơn vị `approve_errors` + `test_YC07_*` (TD 2.6, tiêu chí 17) — done-when: `pytest normcore/tests/unit` và `run-tests --module normcore.api.test_price_proposal` xanh
- [ ] T15 YC-08: `_run_norm_sets` dùng ở 3 chỗ; `test_YC08_*` (TD 2.7, tiêu chí 18) — done-when: `run-tests --module normcore.api.test_export` xanh
- [ ] T16 YC-09: `paraclinical_note(cls_group)`; test đơn vị + `test_YC09_*` (TD 2.8, tiêu chí 19) — done-when: `pytest normcore/tests/unit` xanh; `run-tests --module normcore.api.test_export` xanh
- [ ] T17 YC-10: `notify.close_for_doc` và lời gọi ở quy trình, phương án giá; `test_YC10_*` (TD 2.9, tiêu chí 20) — done-when: `run-tests --module normcore.core.test_notify` và `--module normcore.api.test_procedure_workflow` xanh
- [ ] T18 As-Built `docs/as-built/NORM-94.md`: theo từng YC — tệp/hàm đã sửa, lý do, cách kiểm, ảnh hưởng dữ liệu (biên bản mục 8); danh sách việc vận hành (TD 1.2); phiên bản app — done-when: tệp có đủ 10 YC + H-02, H-07
- [ ] T19 Kiểm toàn bộ — done-when: `python3 docs/golden/golden_engine.py && python3 docs/golden/golden_cls.py && python3 docs/tools/build_rtm.py docs` (0 vấn đề); `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark` xanh, độ phủ ≥ 90%; `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore'` xanh; `python3 scripts/check_conventions.py` 0 lỗi
