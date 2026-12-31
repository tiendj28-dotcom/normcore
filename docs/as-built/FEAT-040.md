# As-Built: FEAT-040 Phụ cấp phẫu thuật, thủ thuật và phụ cấp trực theo Nghị định 192/2026/NĐ-CP

- Phiên bản app 0.1.0 (mục "Chưa phát hành" của CHANGELOG); nguồn yêu cầu: AMD-ND192-01; nhánh `feat/FEAT-040-phu-cap-nd-192`.

## 1. Luồng nghiệp vụ đã xây

1. NC Admin khai nhóm tự chủ, hạng cơ sở và văn bản phân loại ở Tham số vận hành. Màn hình nói ngay cách áp mức của nhóm. Đổi nhóm phải có lý do; chuyển sang Nhóm 3, Nhóm 4 khi đang có mức vượt thì vẫn lưu và liệt kê mức sẽ bị hạ.
2. NC Finance nhập bộ mức của đơn vị cạnh cột mức nhà nước, đính kèm quy chế chi tiêu nội bộ. Nhóm 3, Nhóm 4 nhập vượt Nghị định thì không lưu được.
3. Bộ định mức của dịch vụ có loại hưởng phụ cấp có ba dòng Phụ cấp theo ca (Chính, Phụ, Giúp việc). Khoa nhập số người, hoặc loại trừ vai trò không có trong ca.
4. Tệp số kế toán có thêm hai cột tùy chọn: Khoản nhân công, Nguồn kinh phí. Tệp bốn cột cũ vẫn nhập được.
5. Lần tính giá đề xuất tỷ lệ do ngân sách nhà nước bảo đảm (theo số kế toán) và hệ số quy đổi quỹ trực; nhập khác phải ghi lý do.
6. Giá thành cộng phần phụ cấp đơn vị tự trả và phần phụ cấp trực phân bổ. Phần ngân sách bảo đảm chỉ hiện ở giải trình.

## 2. DocType

- Mới: `NC Allowance Rate Set`, bảng con `NC Surgery Allowance Rate`, `NC Oncall Allowance Rate`.
- Thêm trường ở NC Settings, NC Technical Service, NC Service Department, NC Norm Line, NC Accounting Import Line, NC Costing Run, NC Service Cost, NC Service Cost Line, NC Reconciliation Line. Danh sách ở `docs/data-model.md` mục 3.5; ràng buộc DI-18, DI-19, DI-20.
- Patch (`post_model_sync`): `add_state_allowance_rate_sets`, `set_default_allowance_class`, `set_norm_line_labor_basis`. Chạy lại không sinh trùng. Bộ định mức đã khóa không bị sửa.

## 3. Mã

| Tệp | Nội dung |
| :-- | :-- |
| `costing/allowance.py` | Module thuần: mức áp dụng, dòng theo ca, mức bình quân năm, hệ số quỹ trực, kiểm bộ mức |
| `costing/engine.py`, `cls.py`, `allocation.py`, `reconcile.py`, `accounting.py`, `snapshot.py` | Nhánh PER_CASE, quỹ trực, đối soát `LABOR_SURGERY`, tách khoản nhân công, ảnh chụp phiên bản 3 (vẫn đọc 1, 2) |
| `nc_costing_run/allowance_inputs.py` | Số đề xuất, kiểm trước khi chạy, cảnh báo của lần tính |
| `api/allowance.py`, `api/norm_allowance.py` | Bảng mức nhà nước, mức sẽ bị hạ; thêm và xác nhận dòng theo ca |
| `exports/annex.py`, `exports/explanation.py` | Hai dòng ở Phụ lục II, hai cột ở Phụ lục III, bảng giải trình |
| `public/js/nc_app/` | Bảng mức, phân loại đơn vị, dòng theo ca, mục Phụ cấp của lần tính, giải trình, đối soát |

Lựa chọn khi làm: ASM-040-01 đến 11, AMD-040-01.

## 4. Quyền

`NC Allowance Rate Set`: NC Finance tạo, sửa bộ mức của đơn vị; NC Admin tạo cả bộ mức nhà nước; NC Resource Manager, NC Director, NC Consultant, NC Auditor đọc; vai trò khoa không đọc.

## 5. Vận hành

- Sau khi cập nhật phải `bench migrate` rồi khai nhóm tự chủ và hạng cơ sở. Chưa khai thì lần tính không có phụ cấp vẫn chạy; lần tính có phụ cấp dừng và chỉ chỗ khai.
- Muốn dịch vụ đã khóa định mức có phụ cấp thì tạo phiên bản định mức mới.
- Dòng theo ca xác nhận ở giao diện mới, không xác nhận được ở lưới định mức cũ trên Desk.

## 6. Test và kết quả

| Kiểm | Kết quả (31/12/2026, máy phát triển) |
| :-- | :-- |
| TC-ALW-01 đến 26 | Đạt. Ở `tests/golden/test_allowance_golden.py`, `tests/test_feat040_allowance.py` (29 test trên site) |
| Đơn vị và golden | 1.570 đạt, 1 đỏ: `test_norm60_scripts_tests` do git trong WSL cũ (2.34), không liên quan FEAT này |
| Bộ test site đầy đủ | 2.656 test (chạy năm nhóm song song), 12 đỏ ở lượt đầu. Đã sửa rồi chạy lại các mô-đun đỏ: đạt, trừ `test_FR_CMP_005_khoa_khong_co_truong_khoa_van_gui_resource_manager` do tài khoản còn sót trên site thử. Không chạy lại cả bộ sau khi sửa |
| TC-COST-14 (500 dịch vụ, 50.000 dòng) | 332 giây khi năm nhóm test cùng chạy (đỏ), 233 giây khi đo riêng (giới hạn 300) |
| Độ phủ | `costing/` và `benchmark/rules.py` 98%; `allowance.py` 91% |
| Quét quy ước, ruff, `build_rtm.py` | Đạt, 0 vấn đề |

Chạy thử trên site riêng bằng dữ liệu mục 11 của AMD-ND192-01, đổi lần lượt bốn nhóm: đủ 16 giá của kịch bản A đến D và các giá của kịch bản E khớp bảng (DV-PT-1: 2.902.900; 3.123.400; 2.256.100; 1.285.900; E 2.068.700). Đã xem trên trình duyệt: bộ mức phụ cấp, phân loại đơn vị (đổi nhóm thiếu lý do bị chặn, chuyển Nhóm 4 liệt kê mức bị hạ), lần tính, giải trình, đối soát, định mức. Dòng phụ cấp trong tệp Phụ lục II của DV-PT-1 kiểm bằng TC-ALW-23.

## 7. Giới hạn và nợ

- TBD-23 đến TBD-26 chưa chốt, đang làm theo cột "Tạm làm" của AMD-ND192-01 mục 16 (ASM-040-02 đến 05).
- Test cần `docs/golden/golden_allowance.py` trên `develop`; agent không được ghi thư mục này.
