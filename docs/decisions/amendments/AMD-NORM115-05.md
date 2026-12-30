# AMD-NORM115-05 — `/nc` làm được mọi việc của Desk, không còn dẫn sang Desk (T61)

Căn cứ: chủ dự án yêu cầu ngày 30/12/2026: bỏ mọi chữ và liên kết "Mở trên trang quản trị"; `/nc` phải đủ chức năng như giao diện Frappe, chỉ khác giao diện; dữ liệu nhập ở bên nào thì bên kia dùng được.

- **Thay thế**: mục "Giữ ở Desk" của AMD-NORM115-04 và mục 2 của `ke-hoach-t14.md` (tạo người dùng, mật khẩu, ma trận quyền, khóa AI, logo, thêm dịch vụ kỹ thuật); mục 4.7 của `technical-design.md` (liên kết dựng từ `desk_base`).
- **Phương án**:
  - Xóa `desk.js`, `DESK` trong `screens.js`, khóa `desk_base` của `nc_portal.get_boot`. Hàm `nc_personas.desk_base` và test của nó giữ nguyên, không còn nơi gọi.
  - `api/nc_form.py::FORMS` mở thêm 22 loại dữ liệu; thêm khóa khi đã dùng (`frozen`), xóa (`delete_record`), trường mật khẩu không bao giờ trả về trình duyệt.
  - `api/nc_users.py`: tài khoản, vai trò, mật khẩu, ma trận quyền.
  - Màn mới hoặc bổ sung: danh mục dùng chung, đối soát, tạo và sửa đầu vào lần tính, phân tích độ nhạy, giải trình từng dòng, giá tham chiếu, ghi kết quả phê duyệt giá, trích dẫn, kiểm nhất quán, yêu cầu sửa quy trình, gợi ý AI cho định mức, tìm nội dung văn bản, nhật ký AI.
  - Email thông báo mở `/normcore/home?mo=<loại>:<mã>` thay cho `/app/...`.
- **Quyền**: không đổi ma trận `docs/data-model.md` mục 4. Mọi thao tác ghi đi qua `doc.save()`, `doc.insert()`, `delete_doc` hoặc API nghiệp vụ sẵn có, nên hai giao diện dùng chung dữ liệu và ràng buộc. Riêng tài khoản: NC Admin không có quyền trên DocType User nên `nc_users.py` tự kiểm vai trò; không cấp, không gỡ được System Manager, không sửa được tài khoản quản trị hệ thống, không tự khóa mình. Sửa ma trận quyền vẫn chỉ dành cho System Manager; NC Auditor luôn chỉ đọc.
- **Test cũ đổi theo yêu cầu này**: `test_nc_form.py::test_dich_vu_chi_gan_khoa` (thành `test_dich_vu_sua_va_gan_khoa`), `test_doctype_ngoai_danh_sach_bi_tu_choi` (NC AI Settings nay nằm trong danh sách, thay bằng NC Prompt Template), `test_auditor_chi_xem` (nhận cả hai trang cấu hình), `test_notify.py::test_FR_NOTI_002_email_khi_co_may_chu` , `test_notify_email_steps.py` (liên kết `/normcore/home` thay `/app`, vẫn khớp đúng loại và mã bản ghi). Độ chặt giữ nguyên.
- **Ảnh hưởng**: không đổi DocType, công thức, `docs/golden/`. Desk vẫn chạy như cũ cho người biết địa chỉ.
