# Giả định của NORM-110 (H-06, đặt thư ký hội đồng demo)

Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6), theo yêu cầu NORM-110 và bình luận Lead (patch/seed idempotent, chỉ áp khi có user).

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM110-01 | — | H-06, ASM-NORM104-02 | App không tạo user demo; patch chỉ trỏ `NC Settings.council_secretary` tới `thuky.hd@anbinh.demo` khi user đó đã có và đang bật. Thay phần "không đưa vào patch" của ASM-NORM104-02 theo yêu cầu NORM-110; phần "không tạo tài khoản" giữ nguyên. | `core/demo_council.py` | Quyết định BA |
| ASM-NORM110-02 | — | AMD-007-01 | Chỉ ghi đè khi giá trị hiện tại rỗng hoặc `Administrator`; đã có thư ký khác thì giữ (không phá cấu hình thật của bệnh viện). | `core/demo_council.py::_REPLACEABLE` | Quyết định BA |
| ASM-NORM110-03 | — | H-06 | Dùng patch chạy một lần (đúng mẫu `patches.txt`), không `after_migrate`; site có user muộn thì chạy lại hàm bằng `bench execute` (idempotent). | `patches/set_demo_council_secretary.py` | Quyết định BA |
| ASM-NORM110-04 | — | FR-WF-004, AMD-007-01 | User demo thiếu vai trò NC Council Member thì patch thêm vai trò đó trước khi lưu (yêu cầu NORM-110 "kiểm thuky.hd có role"); chỉ áp cho đúng user được truyền vào. | `core/demo_council.py` | Quyết định BA |
