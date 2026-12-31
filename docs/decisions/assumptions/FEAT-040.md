# Giả định của FEAT-040 (phụ cấp theo Nghị định 192/2026/NĐ-CP)

TBD-23 đến TBD-26 là câu hỏi mở ở AMD-ND192-01 mục 16; app làm theo cột "Tạm làm" của phiếu.

| Mã | TBD | Việc / căn cứ | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-040-01 | — | CLAUDE.md mục 3 điều 1; phiếu giao việc cho phép cập nhật danh sách cột, loại chi phí | Test cũ chỉ đổi danh sách hoặc số đếm: DocType có luật xóa (10 lên 11), hai loại chi phí mới, số phiên bản ảnh chụp, vị trí cột của Phụ lục III (thêm hai cột phụ cấp, số tiền giữ nguyên). Không đổi giá trị tiền | `tests/unit/test_scope_registry.py`, `api/test_export.py` và các test liệt kê loại chi phí | Đã áp dụng |
| ASM-040-02 | TBD-23 | Giá theo yêu cầu của Nhóm 3, Nhóm 4 | Áp trần Nghị định cho mọi loại giá | `costing/allowance.py::applied` | Giả định — chờ xác nhận |
| ASM-040-03 | TBD-24 | Loại hưởng phụ cấp của dịch vụ | Lấy theo phân loại của danh mục QĐ 2538, cho sửa từng dịch vụ kèm lý do | `nc_technical_service.py`, patch `set_default_allowance_class` | Giả định — chờ xác nhận |
| ASM-040-04 | TBD-25 | Dịch vụ nhận chi phí trực | Chia cho mọi dịch vụ của khoa; đánh dấu "Nhận chi phí trực" thì chỉ chia cho dịch vụ được đánh dấu | `costing/allocation.py` | Giả định — chờ xác nhận |
| ASM-040-05 | TBD-26 | Nguồn cải cách tiền lương còn dư của Nhóm 1, Nhóm 2 | Tính là nguồn thu | `costing/accounting.py` | Giả định — chờ xác nhận |
| ASM-040-06 | — | FR-NORM-027 | Khởi tạo từ quy trình, phiên bản mới và bản sao đều tự thêm dòng theo ca còn thiếu. Bộ đang soạn có nút thêm. Bộ đã khóa không bị sửa | `nc_norm_set.py::add_allowance_lines`, `api/norm_allowance.py` | Giả định — chờ xác nhận |
| ASM-040-07 | — | FR-NORM-026 | Khi soạn được để trống số người; xác nhận dòng và xác nhận bộ mới chặn | `norm/validation.py` | Giả định — chờ xác nhận |
| ASM-040-08 | — | FR-COST-034, FR-COST-036 | Ô tỷ lệ ngân sách để trống nghĩa là dùng số đề xuất; nhập 0% là số thật, khác số đề xuất thì phải ghi lý do (đổi ngày 31/12/2026 theo yêu cầu chủ dự án; trước đó 0% lúc tạo bị coi là để trống). Hệ số quỹ trực bằng 0 lúc tạo vẫn coi là để trống | `nc_costing_run/allowance_inputs.py` | Đã áp dụng |
| ASM-040-09 | — | BR-COST-019 | Đơn vị có khai tiền ăn phiên trực thì dùng số đó cho cả bốn nhóm; không khai thì dùng mức nhà nước | `costing/allowance.py` | Giả định — chờ xác nhận |
| ASM-040-10 | — | FR-COST-033 | Chưa khai nhóm tự chủ: lần tính không có phụ cấp chạy như trước; có dòng theo ca, phụ cấp phẫu thuật hoặc phụ cấp trực thì dừng và chỉ chỗ khai | `nc_costing_run/allowance_inputs.py` | Đã áp dụng |
| ASM-040-11 | — | AMD-ND192-01 mục 8 | Lưới định mức cũ trên Desk không xác nhận được dòng theo ca; dùng giao diện mới | `views/clinical/NormSet.vue` | Đã áp dụng |
