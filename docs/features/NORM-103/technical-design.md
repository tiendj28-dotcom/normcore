# NORM-103 — Thời điểm xóa cờ "Cần cập nhật" của bộ định mức cũ (thiết kế kỹ thuật)

Nguồn: issue NORM-103 (ISSUE-10 [Thấp] YC-01 của biên bản nghiệm thu). Đối chiếu: `srs.md` FR-WF-011, FR-NORM-015; `use-cases.md` UC-007 bước 4; `data-model.md` 3.5 (`needs_update` "Đặt bởi FR-WF-011"), DI-03; `architecture.md` mục "vòng lặp NC Benchmark" (dòng 247: vòng lặp khép lại khi "bộ định mức mới được khóa"); `test-cases.md` TC-WF-06, TC-NORM-08; thiết kế và As-Built FEAT-008 (ASM-008-14), FEAT-012 (ASM-012-15), FEAT-013 (ASM-013-06), NORM-94 (mục 2.1c, ASM-NORM94-01, CF-005, DEF-NORM94-01).

Giả định và quyết định: `docs/decisions/assumptions/NORM-103.md` (ASM-NORM103-01..03). Không có công thức tính giá, không chạm `docs/golden/`, không DocType hay trường mới.

## 1. Hiện trạng (đã khảo sát `origin/develop` `b255cce`)

- `api/procedure_workflow.py::_flag_norm_sets` (FEAT-008): khi "Ban hành", đặt `needs_update = 1`, `step_change_note` cho mọi bộ dựa trên phiên bản quy trình cũ hơn, **trừ bộ "Đã thay thế"**.
- `api/norm.py::new_version` (FEAT-012/013): bộ mới `needs_update = 0`, `previous_version` = bộ cũ; bộ cũ không đổi (ASM-013-06).
- `nc_norm_set.py::lock_norm_set` (DI-03): khi khóa bộ mới, bộ "Đã khóa" cũ cùng (dịch vụ, khoa, hệ thống) chuyển "Đã thay thế" — **nhưng `needs_update` của bộ cũ vẫn = 1 mãi mãi**. Không có chỗ nào trong mã gỡ cờ.
- Test hiện có `api/test_norm_version.py::test_YC01_new_version_co_can_cap_nhat` (NORM-94) kiểm bộ cũ giữ cờ sau `new_version` và chuyển "Đã thay thế" sau khi bộ mới khóa, nhưng không kiểm cờ sau khi khóa.

Hệ quả: bộ lọc "Cần cập nhật" của SCR-DSK-013 và nhãn phụ vàng ở danh sách vẫn hiện các bộ đã bị thay thế (không còn việc gì để cập nhật); form bộ đã thay thế vẫn hiện dải "Cần cập nhật".

## 2. Quyết định (trả lời câu hỏi của Lead)

**Cờ "Cần cập nhật" của bộ cũ KHÔNG xóa khi tạo bản mới; xóa khi bản mới được khóa** — đúng lúc bộ cũ chuyển "Đã thay thế" trong `lock_norm_set` (ASM-NORM103-01).

Căn cứ (thứ bậc CLAUDE.md mục 2):
1. FR-WF-011 / UC-007 bước 4: cờ dành cho bộ "**đang** dựa trên phiên bản cũ". Sau khi tạo v2 (Nháp), v1 vẫn là bộ "Đã khóa" đang hiệu lực (DI-03) và vẫn được lần tính giá dùng → vẫn cần cảnh báo. Nên **không** gỡ lúc `new_version` (giữ ASM-013-06 phần này; "Hiện trạng" của issue — v1 còn cờ sau khi tạo v2 — là đúng thiết kế).
2. `architecture.md` dòng 247: vòng "sửa quy trình" chỉ khép lại khi "bộ định mức mới được khóa". `_flag_norm_sets` không gắn cờ cho bộ "Đã thay thế" → bộ thay thế mang cờ = 1 trái với chính quy tắc gắn cờ. Nên gỡ ở thời điểm khóa.
3. Mặc định "đơn giản, đảo ngược được, khớp test": một dòng trong `lock_norm_set`, không trường mới.

Chi tiết:
- Chỉ gỡ `needs_update` (về 0). **Giữ `step_change_note`** làm lịch sử (form chỉ hiện dải khi `needs_update` = 1, nên không còn hiện). Comment "Info" FEAT-008 giữ nguyên.
- Chỉ áp cho bộ chuyển "Đã thay thế" trong `lock_norm_set`. Bộ nguồn ở "Nháp"/"Đã xác nhận chuyên môn" (FEAT-013 cho tạo phiên bản từ bộ Nháp) không bị thay thế khi khóa bộ khác → **giữ cờ** (nó vẫn dựa trên quy trình cũ) (ASM-NORM103-02).
- Dữ liệu cũ: bộ "Đã thay thế" đang có `needs_update = 1` (site nghiệm thu) gỡ bằng patch một lần (ASM-NORM103-02).

## 3. Thay đổi mã

### 3.1 `normcore/nc_costing/doctype/nc_norm_set/nc_norm_set.py::lock_norm_set`

Trong vòng lặp DI-03, trước `old.save(...)`: `old.needs_update = 0`. Đi qua `save()` (không `db.set_value`) để `track_changes` ghi lịch sử cùng lần chuyển trạng thái. `validate_frozen` cho phép vì `prev.status == LOCKED` và `flags.allow_replace` = True; `needs_update` không thuộc `HEAD_FIELDS`/dòng nên không vướng kiểm khóa nội dung. Nếu Dev thấy validate chặn, dừng và hỏi (không nới kiểm khóa).

### 3.2 Patch dữ liệu `normcore/patches/clear_replaced_needs_update.py`

`frappe.db.sql`/`frappe.qb` cập nhật `tabNC Norm Set` set `needs_update = 0` where `status = 'Đã thay thế'` and `needs_update = 1`; `update_modified` không đổi. Thêm dòng vào `normcore/patches.txt` (cuối mục `[post_model_sync]`). Idempotent.

### 3.3 Không đổi

`new_version`, `_new_version_same_procedure`, `create_norm_set`, `_flag_norm_sets`, JSON DocType, JS form/list.

## 4. Test bổ sung (`create_norm_set` và `new_version`)

Tệp mới `normcore/api/test_norm103_versioning.py` (FrappeTestCase, chạy bằng `bench run-tests`). Dữ liệu dựng như `test_norm_version.py` (kế thừa `TestNormVersion` hoặc dùng lại `RevisionBase` + `flagmod`, không chép số liệu). Tên test bắt đầu `test_NORM103_`.

| # | Hàm | Điều kiện kiểm | FR |
| :-- | :-- | :-- | :-- |
| 1 | `create_norm_set` | Quy trình đã ban hành, dịch vụ không có hệ thống xét nghiệm → trả `name`; bộ "Nháp", `version_no` = 1, `needs_update` = 0, `previous_version` trống, số dòng = số dòng nguồn lực của quy trình | FR-NORM-001 |
| 2 | `create_norm_set` | Đã có một bộ "Đã khóa" cùng (dịch vụ, khoa) → bộ tạo mới có `version_no` = cũ + 1 (đường `next_version`, lỗi v16 cũ của YC-01) | FR-NORM-001, ASM-034-02 |
| 3 | `create_norm_set` | Quy trình "Nháp" → `frappe.ValidationError`; người không có quyền tạo → `frappe.PermissionError` | FR-NORM-001 |
| 4 | `new_version` (cùng quy trình) | Từ bộ "Đã khóa": bộ mới "Nháp", `version_no` + 1, `previous_version` = nguồn, `line_id` giữ nguyên, `needs_update` = 0; bộ nguồn không đổi trạng thái; gọi lần hai trả bộ đang soạn, không tạo thêm; từ bộ "Nháp" → `ValidationError` | FR-NORM-012, ASM-012-09 |
| 5 | `new_version` (quy trình mới) — **cờ** | Sau TC-WF-06 (v1 có `needs_update` = 1): `new_version` → bộ mới `needs_update` = 0; **bộ cũ vẫn `needs_update` = 1, "Đã khóa"** | FR-WF-011, FR-NORM-015, ASM-NORM103-01 |
| 6 | `lock_set` bộ mới — **cờ** | Tiếp ca 5: xác nhận chuyên môn rồi NC Finance `lock_set` bộ mới → bộ mới "Đã khóa", `needs_update` = 0; **bộ cũ "Đã thay thế", `needs_update` = 0, `step_change_note` giữ nguyên chuỗi cũ** | FR-WF-011, DI-03, ASM-NORM103-01 |
| 7 | Bộ nguồn Nháp | Bộ "Nháp" dựa v1 có cờ; `new_version` tạo bộ mới; khóa bộ mới → bộ Nháp nguồn vẫn `needs_update` = 1 | ASM-NORM103-02 |
| 8 | Patch | Bộ "Đã thay thế" có `needs_update` = 1 (đặt bằng `db.set_value`) và bộ "Đã khóa" có cờ → chạy `execute()` → chỉ bộ thay thế về 0; chạy lần hai không lỗi | ASM-NORM103-02 |

Sửa test cũ: `api/test_norm_version.py::test_YC01_new_version_co_can_cap_nhat` thêm một assertion cuối `needs_update` của `self.src` = 0 (chặt hơn, không nới; dòng chú thích "giữ cờ tới khi bộ mới khóa" vẫn đúng). Không assertion cũ nào đổi giá trị mong đợi.

Phải đỏ trước khi sửa: ca 6 (và assertion thêm ở test YC01), ca 8. Các ca còn lại có thể xanh ngay (ghi "đã xanh trước khi sửa" vào implementation-log).

## 5. CI trên Frappe v16 (ASM-NORM103-03)

Test mới nằm trong `normcore/api/test_*.py` nên `bench run-tests --app normcore` của `ci.yml` tự chạy, không cần cấu hình thêm. Việc **đổi CI sang Frappe v16 / self-hosted runner** là sửa `.github/workflows/ci.yml` — thư mục chỉ đọc với mọi agent (CLAUDE.md mục 3); đã ghi ở DEF-NORM94-01 (CF-005), người làm. Trong NORM-103: Dev chạy test trên bench dev (ghi phiên bản Frappe thực tế vào implementation-log); nếu có bench/site v16 thì chạy thêm ở đó và ghi lệnh + kết quả. Mã viết không dùng API chỉ có ở v15 hoặc v16 (ASM-NORM94-01); `pytest normcore/tests/unit/test_query_fields_v16.py` phải xanh.

## 6. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC / FR | Test |
| :-- | :-- | :-- | :-- |
| 1 | Sau `new_version`, bộ cũ vẫn `needs_update` = 1, bộ mới = 0 | TC-NORM-08 (bối cảnh TC-WF-06) / FR-WF-011, FR-NORM-015 | `test_NORM103_new_version_giu_co_bo_cu` |
| 2 | Khóa bộ mới: bộ cũ "Đã thay thế" và `needs_update` = 0; `step_change_note` giữ | FR-WF-011, DI-03 | `test_NORM103_khoa_bo_moi_go_co_bo_cu`, `test_YC01_new_version_co_can_cap_nhat` |
| 3 | Bộ nguồn Nháp giữ cờ khi khóa bộ khác | FR-WF-011 | `test_NORM103_bo_nguon_nhap_giu_co` |
| 4 | `create_norm_set`: tạo đúng, `version_no` tăng, từ chối quy trình Nháp và người không quyền | FR-NORM-001 | `test_NORM103_create_norm_set_*` |
| 5 | `new_version` cùng quy trình: đúng trạng thái, phiên bản, `line_id`, không tạo trùng | FR-NORM-012 | `test_NORM103_new_version_cung_quy_trinh_*` |
| 6 | Patch gỡ cờ chỉ bộ "Đã thay thế", idempotent | — | `test_NORM103_patch_go_co_bo_thay_the` |
| 7 | Toàn bộ test xanh trên bench dev; CI (`ci.yml`) chạy các test này | NFR-CMP-001 | `run-tests --app normcore` |
| 8 | As-Built `docs/as-built/NORM-103.md` ghi rõ quyết định thời điểm gỡ cờ (mục 2) | — | — |

## 7. Rủi ro

- Validate của NC Norm Set chặn đổi `needs_update` trên bộ "Đã khóa" đang chuyển "Đã thay thế": theo mã hiện tại thì không (mục 3.1). Nếu có, dừng hỏi BA, không nới kiểm.
- CI v16 chưa có: tiêu chí "xanh trên v16" của issue phụ thuộc DEF-NORM94-01 (người sửa `ci.yml`). NORM-103 không chặn vì việc đó.
