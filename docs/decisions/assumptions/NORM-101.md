# Giả định của NORM-101 (ISSUE-08, YC-10: thông báo cũ tự đánh dấu đã đọc)

Tệp theo quy ước ASM-NORM32-02. Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết").

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM101-01 | — | FR-NOTI-001, ISSUE-08 | Patch nhận diện thông báo "chờ …" bằng khớp đúng mẫu tiêu đề mà mã hiện hành tạo (bảng TD 2.2) và so với `workflow_state` hiện tại của chứng từ; không dựa vào thời điểm tạo, không dò chữ "chờ" chung. Không khớp thì giữ nguyên (bỏ sót an toàn hơn đóng nhầm). | `core/notify_stale.py`, `patches/close_stale_notifications.py` | Quyết định BA (phương án đơn giản, đảo ngược được: chỉ đổi cờ `read`) |
| ASM-NORM101-02 | — | FR-NOTI-001 | Patch chỉ áp cho NC Clinical Procedure và NC Price Proposal (hai luồng có bước "chờ"). Thông báo kết quả gửi người lập và thông báo ngoài luồng duyệt (bộ định mức cần xác nhận lại, cần rà soát, yêu cầu sửa quy trình, đóng gói hồ sơ) không đổi. | như trên | Quyết định BA |
| ASM-NORM101-03 | — | ISSUE-08 | Thông báo "chờ …" trỏ tới chứng từ không còn tồn tại được đánh dấu đã đọc (không còn việc để xử lý; liên kết hỏng). | `notify_stale.is_stale` | Quyết định BA |
| ASM-NORM101-04 | — | ISSUE-08, ISSUE-01 | `host_name` là cấu hình site (`bench --site <site> set-config host_name ...`), làm cùng ISSUE-01, không thuộc PR. Liên kết thông báo trong ứng dụng là route tương đối của Desk; chỉ liên kết email cần `host_name`. | — (vận hành) | Quyết định BA (As-Built NORM-94 "Việc vận hành") |
| ASM-NORM101-05 | — | FR-NOTI-001 | Phương án giá nhiều khoa: "Xác nhận" mà phương án còn ở "Chờ khoa xác nhận" chỉ đóng thông báo của người vừa xác nhận; chuyển trạng thái thật mới đóng của mọi người nhận (sửa lỗi phụ của NORM-94 `_transition`). Patch cũng đóng "chờ khoa xác nhận" của trưởng khoa đã xác nhận phần mình. | `core/notify.py::close_for_doc(users=)`, `api/price_proposal.py::_transition` | Quyết định BA (bám FR-NOTI-001: người còn phải xử lý vẫn có thông báo) |
