# NORM-96 — Thiết kế giao diện

**Không có màn hình mới, không sửa màn hình.** NORM-96 chỉ bổ sung test tự động và kịch bản kiểm tay cho luồng đã có.

Màn hình liên quan (giữ nguyên, để QA đối chiếu khi kiểm tay — `technical-design.md` mục 5):

| Màn hình | Hiện thực | Điểm cần thấy khi kiểm |
| :-- | :-- | :-- |
| Form NC Price Proposal (FEAT-030, `nc_price_proposal.js`) | Form Desk chuẩn + khối HTML "Xác nhận của khoa" (`pp_confirm_html`) | Mỗi khoa một dòng: nhãn "Đã xác nhận"/"Chờ xác nhận", tên người, thời điểm (định dạng ngày theo cấu hình site) |
| Hộp thoại "Xác nhận" (`pp_confirm_dialog`) | Dialog Frappe | Chỉ liệt kê khoa trong `my_departments` của người đăng nhập; mỗi khoa được chọn gọi `apply_action(action="Xác nhận", department=<khoa>, note)` |
| Nút hành động | `get_proposal().actions` | Trưởng khoa có khoa chưa xác nhận: "Xác nhận", "Từ chối". Kiểm soát, Tài chính, Giám đốc ở "Chờ khoa xác nhận": không có "Xác nhận" |
| Không có quyền | Trang lỗi quyền chuẩn của Desk | Bác sĩ, KTV mở đường dẫn phiếu: "Không đủ quyền"; danh sách không có phiếu |

Không có task giao diện trong `tasks.md`.
