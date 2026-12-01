# Giả định của NORM-104 (H-06, thư ký hội đồng)

Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6).

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM104-01 | — | FR-WF-004, AMD-007-01, H-06 | Lỗi H-06 là cấu hình site (`council_secretary = Administrator`), không phải lỗi mã: `_actor_error` đã chỉ cho thư ký thao tác, `_recipients`/`notify` đã bỏ Administrator. Dev chỉ thêm test hồi quy; người vận hành đổi cấu hình theo runbook. | `api/procedure_workflow.py` (không đổi) | Quyết định BA |
| ASM-NORM104-02 | — | H-06 | Không đưa tài khoản `thuky.hd@anbinh.demo` vào fixtures/patch của app: người dùng là dữ liệu site; tài khoản thật do bệnh viện cấp. | — | Quyết định BA |
| ASM-NORM104-03 | — | FR-NOTI-001, ASM-002-04, TC-WF-01 | Giữ thông báo "chờ hội đồng thẩm định" gửi mọi NC Council Member (thư ký là một trong số đó); không thu hẹp về chỉ thư ký vì TC-WF-01 hiện kiểm thành viên khác cũng nhận. | `api/procedure_workflow.py::_recipients` (không đổi) | Quyết định BA |
