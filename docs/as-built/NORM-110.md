# As-Built NORM-110 — Đặt Thư ký Hội đồng demo (H-06)

Issue NORM-110. Thiết kế: `docs/features/NORM-110/technical-design.md`; nhật ký: `implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-110.md`. Liên quan: TC-WF-01, FR-WF-004. Người nghiệm thu: QA (Multica). Không đổi DocType, quyền, công thức, golden.

## Đã xây
- `normcore/core/demo_council.py::ensure_demo_council_secretary`: đặt `NC Settings.council_secretary = thuky.hd@anbinh.demo` khi user tồn tại và đang bật; thêm role NC Council Member nếu thiếu; chỉ thay khi giá trị hiện tại trống hoặc Administrator (thư ký khác giữ nguyên); không tạo user; chạy lại không đổi (idempotent). Trả `status`: set, already_set, no_user, user_disabled, kept_existing.
- `normcore/patches/set_demo_council_secretary.py` khai báo trong `patches.txt`.

## Cách kiểm
- `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.core.test_demo_council'` (8 test); `pytest normcore/tests/unit/test_hook_registry.py`.
- Site sạch (QA): toàn bộ 2396 test đạt; patch trên site không có user demo trả `no_user`, không đổi gì.

## Giới hạn, chưa kiểm được
- Chưa kiểm trên staging và chưa kiểm bằng trình duyệt: đăng nhập `thuky.hd`, "Thông qua" `QT-AB-XN-GLU-AB-XN-v2`, Giám đốc nhận thông báo, Administrator không còn nhận. Patch chỉ chạy khi deploy staging sau merge.

## Việc của người vận hành
Sau merge và deploy staging: kiểm `NC Settings.council_secretary = thuky.hd@anbinh.demo`, rồi chạy kịch bản đăng nhập nêu trên. Nếu site chưa có user `thuky.hd@anbinh.demo`, patch không đổi gì; tạo user bằng bộ demo rồi `bench migrate` hoặc gọi lại hàm.
