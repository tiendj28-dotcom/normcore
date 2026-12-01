# As-Built NORM-103 — Thời điểm gỡ cờ "Cần cập nhật" của bộ định mức cũ

Issue NORM-103 (ISSUE-10, YC-01). Thiết kế: `docs/features/NORM-103/technical-design.md`; nhật ký: `docs/features/NORM-103/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-103.md`. Frappe của bench dev: 15.127.1.

## Quyết định thời điểm gỡ cờ (TD mục 2, ASM-NORM103-01)
Cờ `needs_update` của bộ cũ **không** xóa khi `new_version`; **xóa khi bộ mới được khóa**, đúng lúc `lock_norm_set` chuyển bộ cũ sang "Đã thay thế". Sau `new_version`, bộ cũ còn "Đã khóa" và đang hiệu lực nên vẫn cần cảnh báo (FR-WF-011, DI-03). `step_change_note` giữ làm lịch sử. Bộ nguồn ở "Nháp" không bị thay thế nên giữ cờ (ASM-NORM103-02).

## Tệp và hàm đã sửa
- `normcore/nc_costing/doctype/nc_norm_set/nc_norm_set.py::lock_norm_set`: `old.needs_update = 0` trước `old.save(...)` của bộ chuyển "Đã thay thế".
- `normcore/patches/clear_replaced_needs_update.py` + `normcore/patches.txt`: gỡ cờ của bộ "Đã thay thế" có sẵn; idempotent.
- Không đổi `new_version`, `create_norm_set`, `_flag_norm_sets`, DocType JSON.

## Test
- Mới: `normcore/api/test_norm103_versioning.py` (9 test: `create_norm_set` tạo mới / `version_no` tăng / từ chối; `new_version` cùng quy trình, từ chối bộ Nháp, giữ cờ bộ cũ; khóa bộ mới gỡ cờ; bộ nguồn Nháp giữ cờ; patch).
- Chặt hơn: `api/test_norm_version.py::test_YC01_new_version_co_can_cap_nhat` thêm assertion `needs_update` của bộ cũ = 0 sau khi khóa bộ mới. Không nới assertion nào.
- Đỏ trước khi sửa: `test_NORM103_khoa_bo_moi_go_co_bo_cu` (`('Đã thay thế', 1) != ('Đã thay thế', 0)`).

## CI trên Frappe v16
Test mới nằm trong `api/test_*.py` nên `ci.yml` tự chạy. Bench dev chỉ có Frappe v15.127.1; chưa chạy được ở v16. Đổi CI sang v16 / self-hosted runner là sửa `.github/`, việc của người theo DEF-NORM94-01 (ASM-NORM103-03). Tiêu chí "xanh trên v16" chỉ đạt khi việc đó xong.
