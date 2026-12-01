# Nghiệm thu NORM-103 — cờ "Cần cập nhật" của bộ định mức cũ

Người kiểm: QA (Multica). Commit đã kiểm: `315fb7bf698f4e17ce5b9bf7b7c81cc1b13b4e82` (PR #99). Site sạch `normcore-verify.test`, Frappe 15.127.1.

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| Thời điểm gỡ cờ đúng thiết kế (gỡ khi bộ mới khóa, không gỡ khi `new_version`) | `lock_norm_set`: `old.needs_update = 0`; `test_NORM103_new_version_giu_co_bo_cu`, `test_NORM103_khoa_bo_moi_go_co_bo_cu`; khớp FR-WF-011, DI-03, ASM-NORM103-01; As-Built ghi rõ | Đạt |
| Bộ nguồn Nháp giữ cờ | `test_NORM103_bo_nguon_nhap_giu_co` | Đạt |
| Test cho `create_norm_set` | 3 test `test_NORM103_create_norm_set_*` (tạo mới, version_no tăng, từ chối quy trình Nháp và NC Auditor) | Đạt |
| Test cho `new_version` | 2 test cùng quy trình + giữ cờ bộ cũ (line_id giữ, không tạo trùng, từ chối bộ Nháp) | Đạt |
| Patch dữ liệu cũ, idempotent | `test_NORM103_patch_go_co_bo_thay_the` | Đạt |
| Chạy lại từ đầu trên site sạch | `scripts/with_bench.sh` new-site, install-app, run-tests, drop-site: 2284 test OK | Đạt |
| pytest unit + golden + phủ | 1318 passed, phủ 98% | Đạt |
| golden_engine, golden_cls, build_rtm (VAN DE: 0), check_conventions | chạy lại, thoát 0 | Đạt |
| Diff test | không xóa/skip/nới; chỉ thêm 1 assertion ở `test_norm_version.py` | Đạt |
| Tài liệu chỉ đọc, phạm vi | không đụng srs, test-cases, use-cases, golden, plan, CLAUDE.md, .claude, .autopilot, .github; mã chỉ 1 dòng + patch | Đạt |
| CI PR #99 | cả hai job pass (Frappe v15) | Đạt |
| "CI xanh trên Frappe v16 / self-hosted" | Chưa đạt: cần sửa `.github/`, việc của người (DEF-NORM94-01, ASM-NORM103-03) | Treo, ngoài quyền agent |

## Giới hạn
- Chưa kiểm bằng giao diện: bản sửa chưa có trên staging (site :8100), nên Playwright không thấy được hành vi mới; không có thay đổi giao diện. Hành vi quyền (NC Auditor bị từ chối `create_norm_set`) kiểm bằng test.
- Chưa chạy được trên Frappe v16 (chỉ có bench v15).
