# AMD-NORM115-04 — Form nhập liệu chung trên `/nc` cho bốn vai còn lại (T14)

Căn cứ: phiếu AMD-NORM115-01, mã T14; kế hoạch `docs/features/NORM-115/ke-hoach-t14.md`; chủ dự án yêu cầu làm nốt ngày 30/12/2026.

- **Vấn đề**: Kỹ thuật viên trưởng, Quản lý nguồn lực, Quản lý văn bản, Quản trị xem danh sách trên `/nc` nhưng phải sang Desk để thêm, sửa.
- **Phương án**: một API `api/nc_form.py` (`get_form`, `save_form`) và một thành phần `NcForm.vue` dùng chung cho 13 DocType khai trong `FORMS`. Nhãn, kiểu, lựa chọn, trường bắt buộc đọc từ meta của DocType, không khai lại ở giao diện. DocType ngoài danh sách bị từ chối.
- **Quyền**: không đổi ma trận `docs/data-model.md` mục 4. Lưu bằng `doc.save()`, `doc.insert()` dưới quyền người gọi, chạy đủ `validate` của controller và phạm vi khoa. Bản ghi vừa bị người khác sửa thì báo, không ghi đè.
- **Địa chỉ**: `#màn/<mã>` mở, `#màn/+` thêm, `#màn/+trường=giá trị` thêm có điền sẵn; tab phụ có tiền tố, ví dụ `#nl.mh/gia:`.
- **Giữ ở Desk**: tạo người dùng, mật khẩu, ma trận quyền, khóa và địa chỉ AI, logo, thêm dịch vụ kỹ thuật.
- **Tệp sửa**: `api/nc_form.py`; `nc_app/fields.js`; `components/NcForm.vue`, `NcField.vue`, `NcRecords.vue`, `NcList.vue`; `views/admin/`; `views/index.js`; `screens.js`.
- **Ảnh hưởng**: không đổi DocType, công thức, `docs/golden/`, giá trị mong đợi của test cũ. Đảo ngược: trả liên kết Desk trong `screens.js`.
