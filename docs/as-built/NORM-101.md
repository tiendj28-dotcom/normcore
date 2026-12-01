# As-Built NORM-101 — ISSUE-08 (YC-10): thông báo "chờ …" cũ tự đánh dấu đã đọc

Issue NORM-101. Thiết kế: `docs/features/NORM-101/technical-design.md`; nhật ký chạy: `docs/features/NORM-101/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-101.md`. Không có DocType mới, không đổi công thức, không đổi golden.

## Đã làm
- `normcore/core/notify.py::close_for_doc(ref_doctype, ref_name, users=None)`: thêm `users` để chỉ đóng thông báo của những người chỉ định; `None` giữ nguyên hành vi cũ (mọi người nhận).
- `normcore/api/price_proposal.py::_transition`: khi trạng thái không đổi (một trưởng khoa xác nhận mà còn khoa chưa xác nhận) chỉ đóng thông báo của người thao tác. Trước đó mã đóng luôn thông báo "chờ khoa xác nhận" của khoa chưa xác nhận.
- `normcore/core/notify_stale.py` (thuần Python): `waiting_state` nhận diện đúng mẫu tiêu đề thông báo "chờ …" của quy trình và phương án giá; `is_stale` quyết định thông báo đã cũ.
- Patch `normcore/patches/close_stale_notifications.py` (cuối `[post_model_sync]`): đánh dấu đã đọc thông báo "chờ …" của chứng từ đã qua bước, hoặc không còn; không đổi `modified`; chạy lại đóng 0. Không đụng thông báo kết quả ("đã ban hành", "đã duyệt"…).
- Phần "khi chuyển trạng thái thì đánh dấu đã đọc" cho quy trình đã có từ NORM-94; NORM-101 thêm test hồi quy.

## Kiểm
- `tests/unit/test_notify_stale.py` (phủ 100% `notify_stale`).
- `core/test_notify.py::test_NORM101_close_for_doc_users_chi_dong_cua_nguoi_chi_dinh`.
- `api/test_price_proposal.py::TestNORM101PartialConfirm` (đỏ trước khi sửa).
- `api/test_procedure_workflow.py::TestNORM101BanHanhDongThongBao` (đã xanh trước khi sửa; đồng thời khẳng định `document_type`/`document_name` đúng chứng từ).
- `tests/test_norm101_patch.py`.

## Việc vận hành, ngoài PR
- `host_name` của site: làm cùng ISSUE-01 (liên kết trong ứng dụng là route tương đối, không phụ thuộc; chỉ liên kết trong email cần).
- Tiêu chí 7: sau `bench migrate` trên site nghiệm thu, kiểm tay hộp thư giamdoc@anbinh.demo không còn 10 thông báo đã nêu ở trạng thái chưa đọc, và bấm một thông báo mở đúng chứng từ. Thông báo có tiêu đề khác mẫu hiện hành sẽ không bị đóng (chỉ bỏ sót, không đóng nhầm).
