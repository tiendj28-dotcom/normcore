# Giả định của NORM-97 (YC-06: tháng tính giá chưa có chỉ số giá tiêu dùng)

Tệp theo quy ước ASM-NORM32-02. Quyết định BA theo yêu cầu của Lead trên NORM-97 (01/12/2026), tra CLAUDE.md mục 2, mục 6.

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM97-01 | TBD-11 | FR-BM-006, BR-ADJ-009, ASM-026-08 | Thiếu chỉ số tháng tính giá: **giữ giá gốc + cảnh báo rõ** (bàn so sánh, tệp so sánh), nêu tháng thiếu và tháng gần nhất có chỉ số (chỉ để tham khảo). Không dùng chỉ số tháng gần nhất để hiệu chỉnh: BR-ADJ-009 chỉ áp dụng khi có chỉ số tháng tính giá, ngoại lệ "Không áp dụng"; dùng tháng khác là công thức mới. Đảo ngược được: nhập NC CPI Index tháng tính giá thì tự hiệu chỉnh. | `benchmark/reference.py::cpi_status` | Quyết định BA (tài liệu đã nói — BR-ADJ-009) |
| ASM-NORM97-02 | — | FR-ADJ-002, FR-BM-006 | Nhãn hiệu chỉnh là trường mới `adjustment_label` (dòng) và `cpi.label` (cả bảng); trường `label` của FEAT-028 ("Chưa đủ dữ liệu so sánh") giữ nguyên nghĩa để không đổi kết quả test FEAT-028. | `benchmark/reference.py::cpi_label`, `api/price_compare.py` | Quyết định BA |
| ASM-NORM97-03 | — | FR-OUT-007 | Tệp so sánh: A1 của sheet "Hiệu chỉnh CPI" giữ chuỗi cũ (test NORM-94/FEAT-030 so khớp tuyệt đối); cảnh báo chi tiết ghi ở B1 và ở dòng "Hiệu chỉnh CPI" trang "Thông tin". | `exports/price_comparison.py::build_workbook` | Quyết định BA |
| ASM-NORM97-04 | — | FR-BM-006 | "Tháng gần nhất có chỉ số" chỉ xét các tháng ≤ tháng tính giá. | `benchmark/reference.py::cpi_status` | Quyết định BA |
