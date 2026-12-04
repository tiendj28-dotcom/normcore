# Nghiệm thu NORM-110 — Đặt Thư ký Hội đồng demo (H-06)

Commit kiểm: `a7b67f0d587d975c309cd16a011a7e6256a525cf` (PR #110). Kiểm trên site sạch `normcore-verify.test` qua scripts/with_bench.sh.

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| Chạy toàn bộ test trên site sạch | `run-tests --app normcore`: Ran 2396 tests, OK (1248 s) | Đạt |
| Patch idempotent, chỉ áp khi có user, thêm role NC Council Member, giữ thư ký thật, bỏ qua user bị khóa | 8 test `test_NORM110_*` trong normcore/core/test_demo_council.py nằm trong lần chạy trên, đạt; assertion kiểm đúng giá trị council_secretary | Đạt |
| Site không có user demo thì không đổi | `bench execute ...set_demo_council_secretary.execute` trên site sạch: `{'status': 'no_user'}` | Đạt |
| Patch khai báo trong patches.txt | test_hook_registry::TestNorm110 đạt | Đạt |
| Diff test: không xóa/skip/nới | Chỉ thêm test; sửa duy nhất test_hook_registry.py là thêm lớp mới | Đạt |
| Phạm vi, tài liệu chỉ đọc | 10 tệp, chỉ docs/features/NORM-110, ASM, patch, module, test; không chạm tài liệu chỉ đọc | Đạt |
| check_conventions.py, CI PR | check_conventions chạy được; CI hai job xanh | Đạt |
| Staging: council_secretary = thuky.hd@anbinh.demo; đăng nhập thuky.hd "Thông qua" QT-AB-XN-GLU-AB-XN-v2; Giám đốc nhận thông báo; Administrator không nhận | Chưa kiểm được: patch chỉ chạy khi deploy staging sau merge, nên chưa có trên staging | Hoãn sau merge |

Ghi chú: pytest không cài trên máy QA nên unit/golden pytest dựa vào CI xanh (job "Tài liệu, golden, unit test").
