# NORM-104 — Thiết kế giao diện

Không có màn hình mới hay đổi giao diện. Dùng màn hình sẵn có:

- Cài đặt Normcore (NC Settings), trường "Thư ký hội đồng" (FEAT-007, AMD-007-01) — người vận hành đặt theo runbook `technical-design.md` mục 4.
- Form NC Clinical Procedure: nút "Thông qua"/"Từ chối" ở "Chờ hội đồng thẩm định" chỉ hiện cho thư ký (theo `_available_actions`, FEAT-007).
- Chuông thông báo của Frappe: "<mã quy trình>: chờ hội đồng thẩm định".

Thông báo lỗi giữ nguyên: "Thư ký hội đồng phải là người dùng có vai trò NC Council Member"; "Chỉ thư ký hội đồng được thông qua hoặc từ chối ở cấp hội đồng".
