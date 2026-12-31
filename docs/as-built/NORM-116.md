# As-Built NORM-116: phiếu cập nhật v1, đợt 1 và 2

Không đổi công thức tính giá, `docs/golden/`, cấu trúc DocType hay quyền.

| Mã | Đã làm | Chỗ trong mã | Test |
| :-- | :-- | :-- | :-- |
| YC-01 | Còn "[Cần điền]" hoặc phần chỉ có tên mục của khung thì chặn Gửi duyệt, Đồng ý, Thông qua, Ban hành; Từ chối vẫn được. Mỗi lỗi một dòng, bấm là tới chỗ cần sửa | `procedure/validation.py`, `nc_app/approval.js` | `test_norm116_logic.py`, `test_norm116_dot12.py` |
| YC-02 | Mỗi lần chuyển trạng thái của quy trình, phương án giá tạo thông báo mới; nhắc duyệt và nhắc rà soát hằng ngày không lặp | `core/notify.py`, `api/procedure_workflow.py`, `api/price_proposal.py` | `test_norm116_dot12.py` |
| YC-03 | Chuông mở màn theo trạng thái hiện tại, ở cả "Thông báo" và "Được giao" | `api/nc_portal.py`, `NcBell.vue` | cả hai tệp |
| YC-04 | Việc rà soát chỉ gồm quy trình của khoa được gán; người không bị giới hạn khoa thấy đủ | `api/procedure_hub.py` | `test_norm116_dot12.py` |
| YC-05 | Ô Khoa chỉ có khoa được gán, một khoa thì điền sẵn; máy chủ chặn khoa khác với câu tiếng Việt, áp cả khi sao chép quy trình | `api/procedure.py`, `BsNew.vue` | cả hai tệp |
| YC-06 | Tìm và chọn thêm nguồn soạn chỉ lấy văn bản hướng dẫn quy trình kỹ thuật; tìm trong Thư viện không đổi | `api/procedure.py`, `api/library.py` | `test_norm116_dot12.py` |
| YC-07 | Không có văn bản thì chỉ tạo khung trống, không gọi AI; bước thiếu mô tả ghi "[Cần điền]" thay vì lấy tên bước | `procedure/ai_draft.py`, `api/procedure.py` | cả hai tệp |
| YC-08 | Bản nháp số thấp hơn không chặn tạo phiên bản mới; đã có bản cao hơn thì hộp xác nhận ghi "Mở bản nháp đang có" | `api/norm_version.py`, `hooks.py`, `NormSet.vue` | `test_norm116_dot12.py` |
| YC-09 | "Điều N" có chữ theo sau mà không có dấu chấm, hai chấm thì không tách thành mục mới | `library/sections.py` | `test_norm116_logic.py` |
| YC-10 | Nạp thử chạy đủ kiểm tra của bản ghi rồi hoàn tác | `core/importer.py`, `api/importer.py` | `test_norm116_dot12.py` |
| YC-11 | Ba gói nhận dạng chữ ghi vào `README.md`; việc cài do người quản trị máy chủ làm | `README.md` | Thử tay trên máy chủ |

## Test cũ phải đổi

| Test | Lý do |
| :-- | :-- |
| `test_norm115_dot23.py::test_N2_buoc_ai_thieu_mo_ta_lay_ten_buoc_va_canh_bao` (đổi tên) | YC-07 bỏ việc lấy tên bước làm mô tả |

## Việc sau khi triển khai

1. `bench --site <site> migrate`, `bench build --app normcore`, khởi động lại web và worker.
2. Cài ba gói ở `README.md`, mục Nhận dạng chữ cho PDF quét.
3. Trước khi lập lại chỉ mục văn bản nào, chạy lệnh so sánh, chỉ đọc: `bench --site <site> execute normcore.api.library.compare_split`. Kết quả nêu văn bản có danh sách mục thay đổi, mục mất và mục thêm.
