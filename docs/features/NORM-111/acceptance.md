# NORM-111 — Kiểm đầu-cuối YC-02: trưởng khoa xác nhận phương án giá liên khoa

Liên quan: FR-PRICE-004, FR-PRICE-005, FR-ACC-003; TC-PRICE-04..06; NORM-94, NORM-96.
Phạm vi: kiểm bằng Playwright trên staging http://112.213.88.40:8100 (mã develop @ `7936a21`). Không sửa mã sản phẩm, không thêm test. Không dùng Administrator để thao tác nghiệp vụ; Administrator chỉ dùng đặt mật khẩu thử cho 7 tài khoản `@anbinh.demo` và đọc số đếm đối chiếu. Mật khẩu thử không ghi vào repo.
Dữ liệu: phiếu PAG-2026-107 (3 khoa AB-NGOAI, AB-XN, AB-CDHA). Sau kiểm phiếu ở trạng thái "Chờ phê duyệt" (không hoàn lại được).
Không chạy lại bộ test bench trên site sạch: không có thay đổi mã trong lượt này (HEAD = develop).

## Kết quả theo bước

| Bước | Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- | :-- |
| 3a | tk.ngoai mở được phiếu, thấy nút Xác nhận | `01-tkngoai-mo-phieu.png`; tiêu đề phiếu hiện, không "Không có quyền" | Đạt |
| 3a | Hộp thoại chỉ có khoa của mình | `02-tkngoai-hop-thoai.png` (chỉ AB-NGOAI) | Đạt |
| 3a | tk.ngoai gọi `apply_action(proposal, "Xác nhận", department=AB-XN / AB-CDHA)` | HTTP 403 PermissionError "Bạn không phải trưởng khoa của khoa … hoặc khoa này đã xác nhận" (`03-…png`); phiếu không đổi | Đạt |
| 3a | tk.ngoai xác nhận khoa Ngoại | `04-…png`: dòng Ngoại "Đã xác nhận", Trần Thị Ngoại, 04/12/2026 10:19:39, ghi chú đủ; hai khoa kia vẫn "Chờ xác nhận"; trạng thái vẫn "Chờ khoa xác nhận" | Đạt |
| 3a | Xác nhận lại / ghi đè | tk.xn gọi `department=AB-NGOAI` → 403; dòng Ngoại giữ nguyên người, giờ | Đạt |
| 3b | tk.xn mở phiếu, xác nhận khoa mình, khoa khác bị từ chối | `05`, `06`, `07-…png`; gọi AB-NGOAI → 403; dòng XN: Phạm Thu Xét nghiệm 10:20:52; trạng thái vẫn "Chờ khoa xác nhận" | Đạt |
| 3c | tk.cdha tương tự; gọi AB-XN → 403 | `08-…png`; dòng CĐHA: Hoàng Quốc CĐHA 10:21:07 | Đạt |
| 4 | Sau xác nhận thứ ba phiếu sang "Chờ phê duyệt" | `09-…png`; `workflow_state` = "Chờ phê duyệt" | Đạt |
| 4 | giamdoc có thông báo | Notification Log "PAG-2026-107: chờ phê duyệt" cho giamdoc, 10:21:07 (cùng giờ xác nhận thứ ba); giamdoc thấy nút Phê duyệt (`10-giamdoc.png`) | Đạt |
| 4 | Người xác nhận, thời điểm ghi ở `department_confirmations` | Bảng "Xác nhận của khoa" ở `04`, `07`, `09` | Đạt |
| 5 | bs.ngoai mở phiếu bị chặn | "Không có quyền … không có quyền truy cập loại tài liệu" (`11-bsngoai.png`) | Đạt |
| 5 | ktv.xn mở phiếu bị chặn | Như trên (`12-ktvxn.png`) | Đạt |
| 5 | kiemsoat (NC Auditor) mở được, không sửa | `13-kiemsoat.png`: chỉ nút Xuất/Xem; quyền biểu mẫu `read`,`print`; `apply_action` → 417 | Đạt |
| 6 | Ma trận quyền DocType có phạm vi khoa không bị nới | Bảng dưới | Đạt |

## Bước 6 — số bản ghi mỗi vai trò thấy (`/api/resource`, staging)

Tổng (Administrator): AI Norm Suggestion 0, Adjustment Suggestion 4, Clinical Procedure 32, EQA Program 3, Equipment Usage 1, Norm Set 21, Price Proposal 8, Procedure Change Request 1, QC Plan 6, Service Cost 50, Stock Issue Actual 7, Test System 14, Test System Volume 11, Time Study 6, Costing Run 20.

- tk.ngoai: Clinical Procedure 5 (chỉ AB-NGOAI), Norm Set 3 (AB-NGOAI), Service Cost 6, Time Study 6, Price Proposal 3; Costing Run 403.
- tk.xn: Clinical Procedure 4 (AB-XN), Norm Set 3, Service Cost 6, Test System 4, Stock Issue 4; Costing Run 403.
- tk.cdha: Clinical Procedure 2 (AB-CDHA), Norm Set 2, Service Cost 6, Equipment Usage 1; Costing Run 403.
- bs.ngoai / ktv.xn: Clinical Procedure và Norm Set chỉ khoa mình; Price Proposal, Service Cost, Costing Run, Adjustment Suggestion → 403.
- kiemsoat: thấy đủ số tổng (32, 21, 8, 50, 20, …), chỉ đọc.
- Không vai trò khoa nào thấy bản ghi của khoa khác ở DocType có trường `department`.

## Quan sát phụ (không chặn)
- Thông báo giamdoc chỉ gắn Notification Log; chưa kiểm email.
- Phiếu đã ở "Chờ phê duyệt"; muốn lặp lại kiểm cần phiếu mới.

Kết luận: accepted.
