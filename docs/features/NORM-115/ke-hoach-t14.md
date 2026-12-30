# NORM-115 — Kế hoạch T14: đưa việc còn lại của bốn vai lên `/nc`

**Đã làm ngày 30/12/2026** theo `docs/decisions/amendments/AMD-NORM115-04.md`: một form chung thay cho từng form riêng, làm trong một đợt. Bảng dưới là hiện trạng trước khi làm. Quyền ghi giữ nguyên theo ma trận `docs/data-model.md` mục 4; `/nc` không mở thêm quyền. Trước đó bốn vai xem danh sách trên `/nc` và mở Desk để sửa (liên kết ở `nc_app/screens.js::DESK`).

"API sẵn có" gồm hàm trong `normcore/api/` và `frappe.client` (`get`, `insert`, `save`), vốn đã kiểm quyền DocType và chạy `validate` của controller.

## 1. Việc theo vai

| Vai | Màn hình | Việc còn ở Desk | DocType | API sẵn có | Cần thêm |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Kỹ thuật viên trưởng | `xn.ht` | Thêm, sửa hệ thống xét nghiệm | NC Test System | `frappe.client` | Form |
| Kỹ thuật viên trưởng | `xn.cl` | Sửa kế hoạch chất lượng, dòng nội kiểm, dòng hiệu chuẩn | NC QC Plan (2 bảng con) | `qc_plan.list_plans`, `estimate_tests`, `missing_iqc_warning`; `frappe.client` | Form có bảng con |
| Kỹ thuật viên trưởng | `xn.nk` | Sửa chương trình ngoại kiểm, tỷ lệ chia dịch vụ | NC EQA Program, NC EQA Service | `qc_plan.eqa_summary`; `frappe.client` | Form có bảng con |
| Quản lý nguồn lực | `nl.mh` | Thêm, sửa mặt hàng; thêm và xác minh đơn giá | NC Item, NC Item Price | `item.get_effective_prices`, `verify_price`, `get_equivalent_items`; `frappe.client` | Form |
| Quản lý nguồn lực | `nl.tb` | Thêm, sửa thiết bị, linh kiện, tỷ lệ theo khoa; phòng | NC Equipment (2 bảng con), NC Room | `equipment.get_indicative_rate(s)`, `get_room_rate`; `frappe.client` | Form có bảng con |
| Quản lý nguồn lực | `nl.hs` | Thêm hồ sơ tuân thủ, đính kèm tệp, kiểm ngay | NC Equipment Compliance | `compliance.run_compliance_check`; `nc_app/upload.js::uploadPrivate`; `frappe.client` | Form |
| Quản lý văn bản | `vb.ax` | Xác nhận, sửa, bỏ ánh xạ hướng dẫn | NC Guideline Mapping | `library.get_mappings`, `suggest_mappings`, `confirm_mappings`, `confirm_exact`, `save_mapping`, `remove_mapping` | Màn danh sách có chọn nhiều |
| Quản lý văn bản | `vb.tv` | Thêm văn bản, khai báo thay thế, lập chỉ mục lại | NC Legal Document | `library.declare_supersession`, `get_supersessions`, `reindex`, `get_sections`; `uploadPrivate`; `frappe.client` | Form, theo dõi tiến độ |
| Quản lý văn bản | `vb.dm` | Gán khoa cho dịch vụ | NC Technical Service | `frappe.client` | Form nhỏ |
| Quản trị | `qt.nd` | Gán, bỏ gán khoa cho người dùng | User Permission | `access.assign_department`, `unassign_department`, `list_department_users` | Màn danh sách |
| Quản trị | `qt.mau` | Sửa mẫu định mức | NC Norm Template | `frappe.client` | Form có bảng con |
| Quản trị | `qt.ai` | Thử kết nối AI, phiên bản mẫu lệnh mới | NC AI Settings, NC Prompt Template | `ai.test_connection`, `get_ai_status`, `new_prompt_version` | Nút và form |
| Quản trị | `qt.ts` | Sửa tham số vận hành | NC Settings | `frappe.client` | Form |

## 2. Giữ ở Desk

> Hết hiệu lực từ ngày 30/12/2026: các việc này đã có trên `/nc` (AMD-NORM115-05).

Tạo người dùng, đặt mật khẩu, ma trận quyền, khóa API: việc hiếm, nhạy cảm, Frappe đã có màn hình và nhật ký.

## 3. Thứ tự đề xuất

1. **Ánh xạ hướng dẫn, gán khoa cho người dùng**: đủ API, chỉ thêm màn hình; ánh xạ là nguồn của AI soạn dự thảo.
2. **Đơn giá và mặt hàng, hồ sơ tuân thủ**: thiếu đơn giá là cảnh báo gặp nhiều nhất khi khóa bộ định mức.
3. **Một form chung có bảng con**, dùng cho kế hoạch chất lượng, hệ thống xét nghiệm, ngoại kiểm, thiết bị, mẫu định mức.
4. **Văn bản và thay thế, tham số vận hành, AI**.

Mỗi bước là một issue riêng. Xong khi: vai đúng quyền làm trọn việc trên `/nc`; vai không có quyền và NC Auditor bị từ chối, có test; bỏ liên kết Desk tương ứng ở `screens.js`.
