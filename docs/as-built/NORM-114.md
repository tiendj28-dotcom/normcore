# As-Built NORM-114 — Giao diện Normcore theo vai trò (`/nc`)

Issue NORM-114, PR #122. Thiết kế: `docs/features/NORM-114/technical-design.md`, `ui-design.md`; nhật ký: `implementation-log.md`; sửa thiết kế: AMD-NORM114-01; giả định: `docs/decisions/assumptions/NORM-114.md` (ASM-NORM114-01..15). Không FR/TC mới; không đổi DocType, quyền, workflow, công thức, golden. Người nghiệm thu: QA (Multica).

## Đã thêm
- Bề mặt web thứ hai `/nc` (không sửa Desk `/app`): `normcore/www/nc.html`, `nc.py` (khách chuyển `/login?redirect-to=/nc`, boot, CSRF).
- API chỉ đọc `normcore/api/nc_portal.py::get_boot`; bảng vai `normcore/core/nc_personas.py` (12 vai trên `/nc` ↔ vai trò NC).
- Ứng dụng Vue `normcore/public/js/nc_app/**` (bundle riêng, CSS dưới `#nc-app`), 61 mã màn hình; client chỉ định dạng, mọi số tiền lấy từ API hiện có. Hành động ghi chưa làm trên `/nc` có nút "Mở trên Desk" (ASM-NORM114-14).
- Bản dịch `normcore/translations/vi.d/NORM-114.csv`.
- Test: `test_norm114_personas.py`, `test_norm114_no_override.py` (unit), `test_norm114_portal.py`, `test_norm114_seed_guard.py` (site).
- `normcore/tests/ui_seed.py`: dữ liệu thử cho site `.test` (có `_guard()`), không được `run-tests` nạp (ASM-NORM114-15).

## Cách kiểm
- `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm114_portal'`; `pytest normcore/tests/unit/test_norm114_*.py`.
- Dựng site thử: tạo site `*.test`, `from normcore.tests.ui_seed import run; run()` trong `bench console`; tài khoản `ui.<vai>@normcore.test`.

## Giới hạn
- Hành động ghi chưa có trên `/nc` mở bằng "Mở trên Desk"; danh sách ở `implementation-log.md` mục "Việc tiếp theo".
- Chưa đo tương phản màu trong trình duyệt; chưa nạp tệp Excel thật; `qt.vt` chỉ hiện vai của người dùng.
- `PriceProposal.vue` ghi `apply_from` bằng `frappe.client.set_value`, chưa có trong bảng "Đường ghi" của `ui-design.md`.
- Nghiệm thu QA: bộ test đầy đủ trên site sạch không chạy hết ở bench dev (quá chậm); dùng CI cùng commit và bộ con trên site sạch (xem `acceptance.md`).
