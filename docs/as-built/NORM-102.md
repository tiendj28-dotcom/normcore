# As-Built NORM-102 — Hồ sơ nén lấy bản mới nhất theo bản ghi File

Issue NORM-102 (ISSUE-09, tiếp theo YC-08 của NORM-94). Thiết kế: `docs/features/NORM-102/technical-design.md`; nhật ký: `docs/features/NORM-102/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-102.md`.

## Nguyên nhân
Khi trên đĩa đã có `private/files/ho-so-<run>.zip`, Frappe (`File.save_file`) thêm hậu tố hash vào `file_name` của bản ghi mới. `build_bundle` chỉ xóa bản có tên đúng và `get_export_options` chỉ tìm theo tên đúng, nên bản mới không được tìm thấy (`bundle = null`) và bản cũ không bị xóa.

## Hàm đã sửa (`normcore/api/export.py`)
- `_bundle_prefix`, `_bundle_records(run)`: bản ghi File gắn `NC Costing Run`/`run`, `file_name like "ho-so-<run>%.zip"`, sắp `creation desc, name desc` (thoát ký tự đại diện của LIKE).
- `build_bundle`: chèn bản mới trước, xóa mọi bản cũ sau; đóng gói lỗi thì bản cũ còn nguyên.
- `get_export_options`: lấy `_bundle_records(run)[0]`, giữ dạng `{file_url, creation}`.
- Giao diện SCR-DSK-028 không đổi.

## Ảnh hưởng dữ liệu
Patch `normcore/patches/norm102_dedupe_bundles.py` (idempotent): mỗi lần tính giữ bản hồ sơ nén mới nhất, xóa các bản trùng. Không đụng File khác.

## ASM-NORM102-03 (Quyết định BA: chọn B)
Assertion cũ của `test_ho_so_nen_chay_nen_va_loi` (đếm File theo tên đúng `== 1`) giữ nguyên văn; thêm ngay dưới `len(_bundle_records(run)) == 1`. Test xóa tệp mồ côi `private/files/ho-so-<run>.zip` (không File nào trỏ tới) trước lần đóng gói đầu để không chập chờn trên bench dùng chung.

## Cách kiểm
`scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_export'` (gồm 6 test `test_NORM102_*`); `pytest normcore/tests/unit/test_query_fields_v16.py`.

## Nghiệm thu
Người nghiệm thu: QA (Multica). Site sạch: 2309 test OK; pytest 1324 passed, phủ 98%. Giới hạn: chưa kiểm bằng trình duyệt trên staging (chưa merge); điểm phụ `if n1 != recs[0].name:` trong `test_NORM102_chi_con_mot_tep_moi_lan_tinh` không chặn.
