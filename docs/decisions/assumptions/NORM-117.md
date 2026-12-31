# Giả định của NORM-117 (phiếu cập nhật v1, đợt 3 và 4)

| Mã | TBD | Việc / căn cứ | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM117-01 | — | YC-12; thay ASM-040-09 | Tiền ăn phiên trực luôn lấy ở bộ mức nhà nước, cả bốn nhóm. Bộ mức của đơn vị lưu lại thì ô tiền ăn về 0 | `costing/allowance.py::oncall_unit` | Áp dụng theo phiếu |
| ASM-NORM117-02 | — | YC-38; sửa ASM-040-08 | Hệ số quỹ trực chỉ để trống mới lấy số đề xuất; 0 hoặc số âm bị từ chối | `allowance_inputs.py::_resolve` | Áp dụng theo phiếu |
| ASM-NORM117-03 | — | YC-16 | Bỏ trống nhóm tự chủ thì xóa luôn số, ngày văn bản và hạng cơ sở, vì chúng mô tả chính quyết định phân loại đó | `nc_settings.py` | Giả định — chờ xác nhận |
| ASM-NORM117-04 | — | YC-13 | Ngân sách bảo đảm hết phụ cấp (tiền vào giá bằng 0) thì Phụ lục II vẫn in dòng phụ cấp, để có chỗ ghi số đã trừ | `exports/annex.py::annex_rows_ii` | Giả định — chờ xác nhận |
| ASM-NORM117-05 | — | YC-28 | Tên bước quá 140 ký tự lấy phần trước dấu hai chấm, không có thì cắt ở dấu câu hoặc khoảng trắng. Chỉ áp cho bản soạn mới; quy trình đang có do người soạn sửa | `procedure/ai_draft.py::step_title` | Giả định — chờ xác nhận |
| ASM-NORM117-06 | — | YC-30 | Áp cho cả tám loại dùng chung bộ đếm, không riêng bốn loại phiếu nêu, vì bốn loại còn lại cũng nhảy số | `core/numbering.py` | Giả định — chờ xác nhận |
| ASM-NORM117-08 | — | Mục 6 của phiếu | Quy trình, định mức, phiếu bấm giờ của dịch vụ hoặc khoa THU, Smoke tính là dữ liệu thử dù mã bắt đầu bằng QT-, DM-, BG-. Lần tính chỉ gồm dịch vụ thử (TG-2026-008, 024) cũng vậy. QT-28.1-K01-v1 không có trong phiếu nên giữ. Phân quyền khoa trỏ tới khoa bị xóa thì bỏ, tài khoản giữ | `core/cleanup_trial.py` | Giả định — chờ xác nhận |
| ASM-NORM117-07 | — | YC-35 | Kết quả đã lưu giữ nguyên chữ trong cơ sở dữ liệu, chỉ bỏ phần lặp khi hiện. Lần tính chưa khóa, tính trước khi cập nhật, có dòng phụ cấp thì phải tính lại mới khóa được, vì câu nguồn đã đổi | `costing/explanation.py::source_label` | Giả định — chờ xác nhận |
