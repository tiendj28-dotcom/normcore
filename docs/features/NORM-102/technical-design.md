# NORM-102 — Hồ sơ nén: lấy bản mới nhất theo bản ghi File, mỗi lần tính chỉ một tệp (thiết kế kỹ thuật)

Nguồn: issue NORM-102 (ISSUE-09 [Thấp], tiếp theo YC-08 của NORM-94). Đối chiếu: `srs.md` FR-OUT-009 (đóng gói hồ sơ bằng tác vụ nền), FR-AUD-004 (nhật ký xuất); As-Built FEAT-019 (`normcore/api/export.py`: `export_bundle`, `build_bundle`, `get_export_options`); NORM-94 TD 2.7 (YC-08, `_run_norm_sets`).

Giả định: `docs/decisions/assumptions/NORM-102.md` (ASM-NORM102-01..04). Không có DocType, trường, công thức tính giá mới. Không chạm `docs/golden/`.

## 1. Hiện trạng và nguyên nhân

Hiện trạng (site nghiệm thu): `export_bundle(run="TG-2026-018")` sinh bản ghi File mới tên `ho-so-TG-2026-018619ef9.zip` (đủ 7 bộ định mức, 25 tệp), nhưng `get_export_options` trả `bundle: null` → hộp thoại Xuất hồ sơ (SCR-DSK-028) không hiện link. Tệp cũ `ho-so-TG-2026-018.zip` (bản thiếu bộ định mức, trước NORM-94) vẫn còn.

Nguyên nhân (đã đọc mã Frappe v15.127.1 trên bench dev):

1. `frappe/core/doctype/file/file.py::save_file` gọi `utils.generate_file_name(name, suffix=content_hash[-6:])`: nếu **trên đĩa** đã có `private/files/ho-so-<run>.zip` thì tên tệp mới thành `ho-so-<run><6 ký tự hash>.zip`, và `File.file_name` cũng nhận tên có hậu tố. Tệp trên đĩa còn lại khi bản ghi File cũ không bị xóa (bản ghi gắn khác, bản ghi đã xóa nhưng tệp đĩa dùng chung `content_hash`, hoặc tệp mồ côi sau một lần đóng gói lỗi).
2. `build_bundle` chỉ xóa bản ghi cũ có `file_name` **đúng bằng** `ho-so-<run>.zip`; bản có hậu tố không bao giờ bị xóa → mỗi lần tạo lại có thể thêm một tệp.
3. `get_export_options` tìm bundle theo `file_name` **đúng bằng** `ho-so-<run>.zip`, không `order_by` → bản có hậu tố không được tìm thấy (trả `null`), hoặc trả bản cũ bất kỳ nếu còn nhiều.

## 2. Phạm vi

| Hạng mục | Việc |
| :-- | :-- |
| `normcore/api/export.py` | Hàm `_bundle_records(run)` dùng chung; `build_bundle` thay cách dọn bản cũ; `get_export_options` lấy bản mới nhất qua `_bundle_records` |
| `normcore/patches/norm102_dedupe_bundles.py` | Dọn dữ liệu đã có trên site: mỗi lần tính giữ một bản ghi hồ sơ nén mới nhất |
| Test | `normcore/api/test_export.py` (lớp mới `TestNorm102Bundle`); đổi một assertion cũ đang lọc theo tên chính xác (ASM-NORM102-03) |
| Giao diện | Không đổi (xem `ui-design.md`) |

Không làm: không thêm trường lưu tên File vào NC Costing Run (data-model không có, không cần AMD — ASM-NORM102-01); không đổi nội dung tệp nén, `_bundle_files`, `_run_norm_sets`; không đổi tên tệp trong `FILE_TYPES`; không refactor ngoài các điểm trên.

## 3. Thiết kế

### 3.1 Định danh hồ sơ nén của một lần tính

Hồ sơ nén của lần tính `run` là **bản ghi File** thỏa đồng thời:

- `attached_to_doctype = "NC Costing Run"`, `attached_to_name = run`
- `is_folder = 0`
- `file_name like "ho-so-<run>%.zip"` (khớp cả `ho-so-<run>.zip` lẫn bản Frappe thêm hậu tố)

Tên tệp không còn là khóa định danh; khóa là bản ghi File gắn với lần tính. Lọc `attached_to_name = run` loại trừ lần tính khác có tiền tố trùng (ví dụ `TG-2026-0181`).

Hàm mới (module nội bộ, không whitelist):

```python
BUNDLE_PREFIX = "ho-so-{run}"   # suy từ FILE_TYPES["bundle"][1], không viết lại chuỗi ở nơi khác

def _bundle_records(run) -> list[dict]:
    """Mọi bản ghi File hồ sơ nén của lần tính, mới nhất trước."""
    return frappe.get_all(
        "File",
        filters={
            "attached_to_doctype": RUN,
            "attached_to_name": run,
            "is_folder": 0,
            "file_name": ["like", f"{_bundle_prefix(run)}%.zip"],
        },
        fields=["name", "file_name", "file_url", "creation"],
        order_by="creation desc, name desc",
    )
```

- `_bundle_prefix(run)` = phần trước `.zip` của `FILE_TYPES["bundle"][1].format(run=run)`. Trước khi ghép vào mẫu `like`, thoát `\`, `%`, `_` trong mã lần tính bằng `\` (ASM-NORM102-04).
- `order_by` không có hàm SQL → qua được `tests/unit/test_query_fields_v16.py` (v15 và v16).
- Gọi với quyền hệ thống (`frappe.get_all` bỏ qua quyền): quyền đã kiểm ở hàm gọi (`_locked_run`, `_can_read`) như hiện nay.

### 3.2 `build_bundle(run, user)` — thứ tự mới

1. `_locked_run(run)`; sinh `content` như cũ.
2. Ghi nhận `old = [r.name for r in _bundle_records(run)]` **trước** khi chèn.
3. Chèn bản ghi File mới (như cũ: `file_name = "ho-so-<run>.zip"`, `is_private = 1`, gắn lần tính). Frappe có thể thêm hậu tố — chấp nhận (ASM-NORM102-02).
4. Xóa mọi bản ghi trong `old` (`frappe.delete_doc("File", n, ignore_permissions=True, force=True)`). Frappe tự xóa tệp trên đĩa khi không bản ghi khác dùng chung `content_hash` (`File._delete_file_on_disk`).
5. Nhật ký, thông báo, `publish_realtime(... file_url = f.file_url)`, `_commit()` như cũ.

Lý do chèn trước, xóa sau: nếu bước 3 lỗi (hết đĩa, quyền ghi) thì bản cũ vẫn còn nguyên — người dùng luôn có ít nhất một tệp hợp lệ. Nhánh `except` giữ nguyên (rollback ngoài test, Error Log, thông báo lỗi); không xóa gì khi lỗi.

Kết quả: sau mỗi lần tạo lại thành công, `len(_bundle_records(run)) == 1` và đó là bản vừa chèn.

### 3.3 `get_export_options` — khối bundle

Thay truy vấn theo tên chính xác bằng:

```python
recs = _bundle_records(run)
out["bundle"] = {"file_url": recs[0].file_url, "creation": recs[0].creation} if recs else None
```

Giữ nguyên điều kiện bao ngoài (`run and enabled and run_readable`) và hình dạng kết quả `{file_url, creation}` mà `export_dialog.js` đang dùng. Các trường hợp khác (`service_cost` không đọc được lần tính, lần tính chưa khóa) vẫn `bundle = None`.

### 3.4 Patch dọn dữ liệu cũ

`normcore/patches/norm102_dedupe_bundles.py::execute()`, thêm một dòng cuối `normcore/patches.txt` (`normcore.patches.norm102_dedupe_bundles`):

1. Lấy các `attached_to_name` có File thỏa mẫu 3.1 (gắn NC Costing Run, `file_name like "ho-so-%.zip"`).
2. Mỗi lần tính: `recs = _bundle_records(run)`; giữ `recs[0]`, `delete_doc` các bản còn lại (`ignore_permissions=True, force=True`).
3. Idempotent: chạy lại không đổi gì. Không đụng tệp không khớp mẫu, không đụng File của DocType khác.

Không quét xóa tệp mồ côi trên đĩa không có bản ghi File (ASM-NORM102-02: tệp mồ côi không hiện trong hệ thống, không ảnh hưởng link; xóa đĩa theo mẫu tên là thao tác khó đảo ngược).

Lưu ý dữ liệu TG-2026-018 trên site nghiệm thu: bản ghi mới nhất là bản 25 tệp có hậu tố → patch giữ bản này, xóa `ho-so-TG-2026-018.zip`. Nếu bản thiếu bộ định mức là bản mới nhất ở lần tính nào đó, người dùng bấm "Đóng gói" lại để có bản đủ.

## 4. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | Test | FR |
| :-- | :-- | :-- | :-- |
| 1 | Lần tính có bản ghi `ho-so-<run>.zip` (cũ) và bản có hậu tố `ho-so-<run>abc123.zip` (mới hơn, `creation` lớn hơn) → `get_export_options(run)["bundle"]["file_url"]` = `file_url` của bản có hậu tố | `test_NORM102_options_lay_ban_moi_nhat` | FR-OUT-009 |
| 2 | Tệp `private/files/ho-so-<run>.zip` đã có trên đĩa (Frappe buộc thêm hậu tố) → sau `build_bundle`, `get_export_options` trả đúng `file_url` của bản vừa tạo (bằng giá trị `build_bundle` trả về) và khác `null` | `test_NORM102_tao_lai_khi_trung_ten_tren_dia` | FR-OUT-009 |
| 3 | Gọi `build_bundle` hai lần liên tiếp → `len(_bundle_records(run)) == 1`, bản còn lại là bản của lần 2; bản ghi File của lần 1 không còn (`frappe.db.exists` = None) | `test_NORM102_chi_con_mot_tep_moi_lan_tinh` | FR-OUT-009 |
| 4 | Đã có bản hợp lệ, lần đóng gói sau lỗi (mock `ANNEX_BUILDERS` ném lỗi) → bản cũ vẫn còn, `len(_bundle_records(run)) == 1`, `get_export_options` trả bản cũ | `test_NORM102_loi_giu_ban_cu` | FR-OUT-009 |
| 5 | File hồ sơ nén của lần tính khác (`TG-…-0181` hoặc lần tính khác bất kỳ) và File khác gắn lần tính (`PL-II-<run>.xlsx`) không bị `build_bundle` xóa, không được `get_export_options` trả | `test_NORM102_khong_dung_tep_khac` | FR-OUT-009 |
| 6 | Patch: lần tính có 3 bản ghi hồ sơ nén → sau `execute()` còn đúng 1 (bản `creation` lớn nhất); chạy lại `execute()` không đổi; File không khớp mẫu còn nguyên | `test_NORM102_patch_don_ban_cu` | FR-OUT-009 |
| 7 | Hành vi cũ giữ nguyên: test FEAT-019 (`test_export.py`), NORM-94 YC-08 (`TestYC08NormSetsCls`) xanh; nhật ký "Hồ sơ nén" vẫn đúng 1 sự kiện mỗi lần đóng gói thành công | test hiện có | FR-OUT-009, FR-AUD-004 |
| 8 | Quét v16: `pytest normcore/tests/unit/test_query_fields_v16.py` xanh | test hiện có | NFR-CMP-001 |

Ghi chú test: trong cùng một test, `creation` của hai bản ghi có thể trùng giây; test đặt `creation` của bản cũ lùi lại bằng `frappe.db.set_value("File", name, "creation", ..., update_modified=False)` để thứ tự xác định. Tiêu chí 2 tạo tệp đĩa giả bằng `frappe.utils.file_manager`/ghi trực tiếp vào `get_files_path(..., is_private=1)` và xóa ở `tearDown` (tệp đĩa không theo rollback).

## 5. Giả định và rủi ro

- ASM-NORM102-01..04 ở `docs/decisions/assumptions/NORM-102.md`.
- Rủi ro: tên tệp tải về có thể mang hậu tố hash (`ho-so-<run>619ef9.zip`). Chấp nhận (ASM-NORM102-02); nội dung và `thong-tin-xuat.txt` trong tệp nén vẫn ghi đúng lần tính.
- Rủi ro: patch xóa bản ghi File trên site nghiệm thu. Chỉ xóa bản trùng của cùng lần tính, giữ bản mới nhất; người dùng tạo lại được bất cứ lúc nào bằng nút "Đóng gói".
