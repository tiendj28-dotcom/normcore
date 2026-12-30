# AMD-NORM115-03 — Người soạn rút lại quy trình khi trưởng khoa chưa xử lý (G2)

Căn cứ: phiếu AMD-NORM115-01, mã G2 "cho rút lại khi trưởng khoa chưa xử lý"; chủ dự án yêu cầu làm nốt ngày 30/12/2026 (thay phần "Không làm nút Rút lại" của ASM-NORM115-04).

- **Vấn đề**: gửi nhầm thì người soạn phải chờ trưởng khoa từ chối, và lần đó bị tính là một lần bị trả lại.
- **Phương án**: thêm hành động "Rút lại" từ "Chờ trưởng khoa duyệt" về "Nháp" cho người soạn hoặc người đã gửi, có vai trò NC Clinician và quyền sửa quy trình đó. Lý do không bắt buộc. Đi đường hệ thống như "Thu hồi" (ASM-008-02): không thêm transition vào fixture Workflow.
- **Ghi nhận**: sự kiện "Chuyển trạng thái" có `detail` bắt đầu bằng `[Rút lại]`; Nhật ký gọi tên "Rút lại"; không tính vào lịch sử trả lại. Thông báo chờ duyệt của trưởng khoa tự đóng và trưởng khoa nhận một thông báo mới.
- **Tệp sửa**: `docs/data-model.md` mục 5.1, `procedure/approval.py`, `api/procedure_workflow.py`, `core/audit_labels.py`, `BsDraft.vue`.
- **Ảnh hưởng**: không đổi quyền DocType, công thức, `docs/golden/`, giá trị mong đợi của test cũ. Đảo ngược: bỏ `RECALL` khỏi `ACTIONS`.
