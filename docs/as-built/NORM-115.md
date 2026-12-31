# As-Built NORM-115 — Sửa và hoàn thiện giao diện `/nc`

Phiếu AMD-NORM115-01 (93 việc). Thiết kế: `docs/features/NORM-115/technical-design.md`, `ui-design.md`; nhật ký: `implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-115.md`. Không đổi công thức, golden, ma trận quyền. Đợt 1 và T20, T21 đã vào `develop` từ trước; tài liệu này ghi phần còn lại.

## Máy chủ
- `api/norm_view.py`: dữ liệu bộ định mức cho `/nc`, đơn giá và thành tiền từng dòng do máy chủ tính. `api/norm.py` không đổi (ASM-NORM115-16).
- `api/item.py::get_effective_prices`, `api/equipment.py::get_indicative_rates`: đơn giá theo lô cho danh sách.
- `api/home.py::get_department_funnel`: tiến độ từng khoa. `api/qc_plan.py::list_plans`: kế hoạch chất lượng trong một lần gọi.
- `api/nc_portal.py`: `search`, `get_inbox`, `mark_read`; kết quả lọc theo quyền của người gọi.
- `benchmark/proposal.py::current_price`, `price_change`: giá hiện hành và thay đổi trong phương án giá (ASM-NORM115-18).
- `procedure/ai_draft.py`: khung bước riêng cho dịch vụ cận lâm sàng (ASM-NORM115-21).
- `setup.py::ensure_global_search` (`after_install`, `after_migrate`): quy trình, dịch vụ, bộ định mức vào ô Tìm của Desk (ASM-NORM115-19).

## Giao diện `/nc`
- Dùng chung: tên trước mã, ô chọn có tìm, danh sách có lọc, sắp xếp, phân trang; thanh ba chặng; chuông, ô tìm, trợ giúp; menu cho màn hình hẹp.
- Lâm sàng: soạn mới có AI, nguồn lực theo bước, xử lý đề xuất AI, phiên bản, sao chép, PDF/DOCX; màn xem của người duyệt; ý kiến hội đồng theo phần và bước; tạo, sửa bộ định mức; phiếu bấm giờ cho máy tính bảng.
- Tài chính: nạp, gán loại, chốt số liệu kế toán; chạy, khóa, nhân bản lần tính; so sánh giá, gợi ý, kịch bản; phương án giá có giá hiện hành.
- Quản trị: nhập Excel có nạp thử; nhãn tham số tiếng Việt.

## Desk
Menu "Thao tác khác" tự đóng; một đường tạo quy trình (`normcore.procedure.start_new`); ô chọn không cho tạo mới danh mục; bước Nguồn không còn báo "0 mục" khi đã chọn nguồn.

## Bổ sung ngày 30/12/2026
- **Quản trị xem đủ 12 vai** (ASM-NORM115-23): chỉ xem ở vai không có quyền ghi.
- **Rút lại** (G2, AMD-NORM115-03): người soạn hoặc người đã gửi rút quy trình về Nháp khi trưởng khoa chưa xử lý.
- **Tác động doanh thu** (T10, ASM-NORM115-24): (giá đề xuất − giá hiện hành) × sản lượng. Chủ dự án chốt công thức ngày 30/12/2026.
- **T14** (AMD-NORM115-04): `api/nc_form.py` và `NcForm.vue`; bốn vai thêm, sửa ngay trên `/nc`.
- **T61** (AMD-NORM115-05): `/nc` không còn liên kết sang Desk và làm được mọi việc của Desk: người dùng, mật khẩu, ma trận quyền (`api/nc_users.py`), danh mục dùng chung, cấu hình và nhật ký AI, logo, dịch vụ kỹ thuật, bộ tham số, sản lượng, phân bổ, ánh xạ tài khoản, lần tính giá, đối soát, độ nhạy, giá tham chiếu, kết quả phê duyệt giá, trích dẫn, yêu cầu sửa quy trình. Email mở `/nc`. Hai giao diện dùng chung dữ liệu, có test ghi và đọc hai chiều.

### T62 — bù chức năng Desk còn thiếu (AMD-NORM115-06)
Bản T61 ghi `/nc` đủ chức năng của Desk là chưa đúng. T62 rà lại từng form, danh sách, trang, báo cáo và bù; danh sách ở `docs/features/NORM-115/implementation-log.md`.
- `api/nc_data.py`: danh sách, Excel, sửa và xóa nhiều dòng, lịch sử, bình luận, tệp, giao việc. `api/norm_notes.py`: ghi chú định mức.
- `nc_app/enter.js`: Enter sang ô kế tiếp ở phiếu bấm giờ và form dòng định mức.
- Màn "Dữ liệu" `#du-lieu`; `boot.screens` liệt kê màn ngoài vai mà người dùng mở được.
- `api/test_nc_data.py` tự so mọi DocType, trường, bộ lọc chuẩn của Desk với `/nc`, nên thêm trường mới mà `/nc` thiếu thì test đỏ.

### T64 đến T69 — nhóm việc gấp (AMD-NORM115-07)
- **Gửi và duyệt quy trình**: đủ 7 phần văn bản mới gửi, đồng ý, thông qua, ban hành được. Phần không áp dụng ghi "Không có".
- **Đối soát**: nhãn "Thấp hơn sổ, đã phân bổ gián tiếp" cho nhân lực, khấu hao, điện nước.
- **Màn soạn**: rời màn hình khi còn chữ chưa lưu thì được hỏi.
- **AI soạn**: dịch vụ xét nghiệm không có văn bản nguồn tạo được khung; mỗi thao tác một bước; lỗi báo bằng tiếng Việt.
- **Dữ liệu còn thiếu**: theo đúng phạm vi của lần tính, luôn có dịch vụ đang lỗi.

## Kết luận các mục cần kiểm tra
| Mã | Kết luận |
| :-- | :-- |
| G16 | Không thiếu phiếu, không cần có phiếu bị xóa. `autoname` dạng `format:…{####}` của Frappe dùng chung một bộ đếm cho tám DocType (phiếu bấm giờ, đơn giá, phương án giá, giá tham chiếu, hồ sơ tuân thủ, gợi ý điều chỉnh, CPI, yêu cầu sửa quy trình), nên số nhảy khi các loại kia tăng. Mã vẫn duy nhất. Muốn đánh số liền từng loại thì cần đổi cách cấp mã và patch bộ đếm: chưa làm |
| G50 | Tách mục đúng nguyên văn 2633/QĐ-BYT quy trình 10 (trang PDF 88–91). Mục 2.2 "Thiết bị y tế" trong văn bản gốc gồm cả thuốc nhuộm, cồn, găng, khẩu trang; mục 2.2 ghi cồn 70% và 90%, bước 2 ghi cồn 96°. Mục 5 và 6 gộp vào một ô là thiết kế của mẫu xét nghiệm, tiêu đề mục 6 được giữ. Còn cho chuyên gia: dùng nồng độ cồn nào, có tách thuốc nhuộm khỏi thiết bị không |

## Các mục không gấp (AMD-NORM115-08)
- Đã làm N6, N8 đến N13, N15 đến N18, L4, L6, G38, C1, C3, C10, C12. Test: `test_norm115_nc_leave.py`, `test_norm115_nc_small.py`, `test_norm115_t71_logic.py`, `test_norm115_t71.py`, `test_nc_settings.py`.
- Khi khóa định mức, bộ trống hoặc lệch quy trình chỉ được cảnh báo; chỗ chặn là bước xác nhận chuyên môn.

### T74 — tự thử và sửa lỗi thấy khi thử
Thử trên site cục bộ, dữ liệu giả, ngày 30/12/2026.

| Mã | Kết quả |
| :-- | :-- |
| G33 | **Lỗi, đã sửa**: các nút xác nhận dòng định mức gửi mã dòng thay cho mã bộ nên luôn báo không tìm thấy; có từ T62. Sửa xong: xác nhận dòng, hộp xác nhận chuyên môn, hộp khóa đều đạt |
| T4, G46 | 16 bộ nhập: tệp mẫu nạp thử và ghi được khi danh mục liên quan đã có (`test_norm115_t74_nhap_mau.py`). Sửa mẫu Thiết bị cho khớp mẫu Thời gian chạy máy; lỗi hiện "danh mục Khoa" thay cho "NC Department" |
| G11 | Người soạn nhận thông báo khi bị trả lại và khi được ban hành |
| T3, N18, N19 | Hội đồng ghi ý kiến theo bước; ba hộp duyệt đều nhắc số ý kiến chưa xử lý; hộp Ban hành có kết luận hội đồng |
| G31, G40 | Dịch vụ xét nghiệm tạo được khung; bỏ và chấp nhận từng đề xuất đạt |
| T7 | Tải PDF, DOCX đạt; hộp sao chép mở được |
| T5 | Tạo kịch bản từ lần tính đã khóa đạt. Kịch bản chưa có thay đổi nên bảng so sánh chỉ được kiểm bằng `test_scenario.py` |
| N14 | Mở từ bộ định mức thì điền sẵn dịch vụ, khoa, quy trình, bộ định mức |
| N1 | Thêm bước không làm mất chữ chưa lưu ở phần khác |
| G26 đến G30 | Không còn áp dụng: `/nc` đã bỏ liên kết sang Desk (T61) |

## Sửa sau khi chạy trên site chính (31/12/2026)
Chạy 393 màn và bản ghi trên site chính sau PR 129, chỉ đọc, rồi sửa các lỗi thấy được.

| Lỗi | Cách sửa | Test |
| :-- | :-- | :-- |
| Tạo lần tính với tỷ lệ ngân sách 0% thì bị đổi thành số đề xuất, mất lý do | Chỉ ô trống mới lấy số đề xuất (ASM-040-08) | `test_feat040_allowance.py::test_ty_le_0_khi_tao_lan_tinh_khong_bi_doi_thanh_so_de_xuat` |
| N13: từ khóa không có trong tên mục nào thì kết quả xếp theo số văn bản | Mục nhắc nhiều đứng trước; màn soạn mới nói rõ chỉ khớp nội dung và hiện đoạn trích | `test_norm115_t71_logic.py`, `test_norm115_nc_small.py`, `test_norm115_t62_quy_trinh.py` |
| Rà soát quy trình: trích dẫn chỉ ghi mục thì liên kết văn bản dẫn tới trang trống | Máy chủ trả văn bản của mục | `test_review_queue.py` |
| Còn mã `BR-ADJ-…`, `HEADCOUNT, AREA, REVENUE`, `NC Admin`; "Quản lý" và "Quản lý chung" không thống nhất | Hiện tên tiếng Việt; mã lưu giữ nguyên | `test_norm115_nc_small.py` |
| Thông báo chặn duyệt dồn thành một đoạn | Mỗi phần trống một dòng | Chưa có test tự động |

## Chưa làm
| Mã | Lý do |
| :-- | :-- |
| D1, C14 | Xóa dữ liệu, chờ chủ dự án xác nhận danh sách |

## Giới hạn đã biết
- Đã thử trên site cục bộ với dữ liệu giả, chưa thử trên dữ liệu THU của site rà soát.
- Nội dung do AI thật soạn chưa được thử; luồng đã thử khi AI không trả lời.
- Trưởng khoa không đọc được NC Costing Run nên thấy mã thay cho tên lần tính; vẫn mở được bàn so sánh giá, độ nhạy và dữ liệu còn thiếu.

## Sau khi triển khai
`bench --site <site> migrate`, `bench build --app normcore`, rồi khởi động lại tiến trình web và worker.
