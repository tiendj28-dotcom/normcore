# Giả định của NORM-95 (PDF quy trình lộ mã Jinja của Letter Head)

Tệp theo quy ước ASM-NORM32-02. Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết").

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM95-01 | — | FR-PROC-010, AMD-NORM95-01 | Header PDF quy trình lấy từ NC Settings (`facility_name`, `facility_logo`). Khai ít nhất một trường thì **không** dùng Letter Head. Cả hai trống thì dùng Letter Head mặc định đã render Jinja an toàn; render lỗi hoặc còn mã template thì bỏ header. Không dùng `Company` (CLAUDE.md mục 3 điều 4). Đảo ngược được: xóa hai trường NC Settings. | `api/procedure_workflow.py::_header`, `procedure/printing.py::facility_header` | Quyết định BA (phương án mô tả issue gợi ý) |
| ASM-NORM95-02 | — | FR-PROC-010 | Tài nguyên không nhúng được (tệp mất, URL ngoài) là tình huống bình thường: ghi `frappe.logger("normcore").warning` kèm danh sách URL và tên quy trình, không tạo Error Log. Thay phần "ghi `frappe.log_error` một lần" của NORM-94 TD 2.4. | `api/procedure_workflow.py::_inline_local_assets` | Quyết định BA (yêu cầu issue) |
| ASM-NORM95-03 | — | FR-PROC-010 | Không chặn xuất PDF khi thân có chuỗi `{{`/`{%`: thân đã render; chuỗi đó chỉ có thể đến từ nội dung người dùng nhập. Chỉ header được kiểm và bỏ nếu còn mã. | `procedure/printing.py::has_template_code` | Quyết định BA |
| ASM-NORM95-04 | — | FR-PROC-011 | DOCX không đổi (không dùng Letter Head, không lỗi). Header đơn vị cho DOCX nếu cần là yêu cầu riêng. | — | Quyết định BA (giữ phạm vi) |
| ASM-NORM95-05 | — | — | wkhtmltopdf 0.12.6 bản patched qt là việc vận hành (cùng NORM-94 TD 1.2). Dev ghi `wkhtmltopdf -V` của bench dev vào implementation-log; test PDF không skip khi thiếu. | — | Quyết định BA |
