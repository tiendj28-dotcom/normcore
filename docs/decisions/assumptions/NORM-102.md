# Giả định của NORM-102 (hồ sơ nén mới nhất theo bản ghi File)

Tệp theo quy ước ASM-NORM32-02. Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết").

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM102-01 | — | FR-OUT-009 | Định danh hồ sơ nén là bản ghi File gắn `NC Costing Run`/`run` có `file_name like "ho-so-<run>%.zip"`, mới nhất theo `creation desc, name desc`. Không thêm trường lưu tên File vào NC Costing Run (data-model không có; phương án không cần AMD, đảo ngược được). | `api/export.py::_bundle_records` | Quyết định BA |
| ASM-NORM102-02 | — | FR-OUT-009 | Chèn bản mới trước, xóa các bản cũ sau khi chèn thành công: luôn còn ít nhất một tệp hợp lệ. Chấp nhận tên tệp có hậu tố hash do Frappe thêm khi trùng tên trên đĩa. Không quét xóa tệp mồ côi trên đĩa (không có bản ghi File). | `api/export.py::build_bundle`, `patches/norm102_dedupe_bundles.py` | Quyết định BA |
| ASM-NORM102-03 | — | FR-OUT-009 | BA duyệt: assertion cũ ở `api/test_export.py` (sau nhánh lỗi, `frappe.db.count("File", {"attached_to_name": run, "file_name": f"ho-so-{run}.zip"}) == 1`) được đổi thành `len(api._bundle_records(run)) == 1`. Căn cứ: (a) hệ quả trực tiếp của bản sửa — lọc theo tên chính xác chính là lỗi NORM-102; (b) vẫn so bằng đúng 1 (không `>=`, không skip); (c) ghi dòng này trong As-Built/implementation-log. Không đổi assertion nào khác. | `api/test_export.py` | Quyết định BA |
| ASM-NORM102-04 | — | FR-OUT-009 | Trong mẫu `like`, thoát `%` và `_` của mã lần tính để không khớp nhầm; lọc thêm `attached_to_name = run` nên tiền tố trùng của lần tính khác không ảnh hưởng. | `api/export.py::_bundle_records` | Quyết định BA |
