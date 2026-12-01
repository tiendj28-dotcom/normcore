# Nghiệm thu NORM-104: Thư ký Hội đồng riêng (H-06)

Commit kiểm: `1ce3720` (nhánh `feat/NORM-104-thu-ky-hoi-dong`, PR #100 vào `develop`). Lỗi do cấu hình site, mã đúng; PR chỉ thêm test hồi quy và hồ sơ.

| Kiểm | Bằng chứng | Kết quả |
|---|---|---|
| Diff chỉ gồm tài liệu `docs/features/NORM-104`, ASM và 1 test mới; không sửa mã sản phẩm, tài liệu chỉ đọc; không xóa/skip/nới test cũ | `git diff origin/develop...HEAD --stat` (6 tệp, +109/−0) | Đạt |
| Thư ký nhận thông báo, Administrator không nhận (TC-WF-01, FR-WF-004, FR-NOTI-001) | `test_H06_thu_ky_rieng_nhan_thong_bao_va_thao_tac` | Đạt |
| Council Member khác và Administrator "Thông qua" bị chặn, trạng thái giữ nguyên | cùng test | Đạt |
| Thư ký "Thông qua" thì sang "Chờ ban hành" | cùng test | Đạt |
| Test module `normcore.api.test_procedure_workflow` chạy qua `with_bench.sh` trên mã `1ce3720` | Ran 12 tests, OK | Đạt |
| CI PR #100 | cả 2 job pass (bench Ran 2276 OK, unit/golden 1318 passed theo Dev/Reviewer) | Đạt |
| `check_conventions.py`, `build_rtm.py docs` | rc=0 | Đạt |

Giới hạn: site sạch `normcore-verify.test` đang bị run khác chiếm, nên chạy module trên `normcore.test` đã migrate; toàn bộ test trên site sạch dựa vào CI. Chưa kiểm bằng trình duyệt. Việc đặt `council_secretary = thuky.hd@anbinh.demo` trên site nghiệm thu là thao tác vận hành (runbook mục 4 của technical-design), ngoài PR; tiêu chí "thông báo đến thư ký" trên site thật chỉ đóng khi người vận hành chạy xong.

Verdict: accepted.
