# As-Built NORM-117: phiếu cập nhật v1, đợt 3 và 4

Công thức tính giá chỉ đổi ở YC-12. `docs/golden/` và quyền không đổi. Thiết kế dữ liệu: AMD-NORM117-01.

| Mã | Đã làm | Chỗ trong mã | Test |
| :-- | :-- | :-- | :-- |
| YC-12 | Hệ số quỹ trực luôn lấy tiền ăn ở mức nhà nước; ô tiền ăn không còn ở bộ mức của đơn vị | `costing/allowance.py`, `nc_allowance_rate_set.py` | `test_feat040_allowance.py` |
| YC-13 | Phụ lục II ghi số tiền ngân sách nhà nước đã trừ ở dòng "Phụ cấp phẫu thuật, thủ thuật" | `exports/annex.py`, `api/export.py` | `test_norm117_logic.py`, `test_feat040_allowance.py` |
| YC-14 | Bộ mức phụ cấp liên kết văn bản trong thư viện, bấm mở được | `nc_allowance_rate_set.py`, `NcField.vue` | `test_feat040_allowance.py` |
| YC-15 | Thiếu nhóm tự chủ khi chạy tính giá thì có nút "Mở Tham số vận hành" với người mở được màn đó | `TcRuns.vue` | `test_norm117_logic.py` |
| YC-16 | Quản trị bỏ trống được nhóm tự chủ, bắt buộc nhập lý do mới | `nc_settings.py` | `test_feat040_allowance.py` |
| YC-17, 31 | Bộ định mức nháp và đã khóa thiếu dòng phụ cấp có một thông báo, kèm nút thêm dòng hoặc tạo phiên bản mới | `NormSet.vue` | `test_norm117_logic.py`, xem trên trình duyệt |
| YC-18 | Form lần tính hiện tỷ lệ ngân sách và hệ số quỹ trực đề xuất, đổi theo số kế toán, năm và ngày tính giá | `api/allowance.py`, `RunSuggest.vue` | `test_feat040_allowance.py` |
| YC-19 | Lọc được "Thiếu dữ liệu phụ cấp" | `views/index.js`, `nc_missing_data.js` | Xem trên trình duyệt |
| YC-20, 21 | Phụ lục II đến V in tên khoa, loại giá, loại chi phí, quy tắc; số nguyên không có phần lẻ. Bảng giải trình PDF cũng bỏ mã loại chi phí, quy tắc | `exports/annex.py`, `exports/explanation.py`, `api/export.py` | `test_norm117_logic.py` |
| YC-22 | Dòng chi phí ghi gộp một lượt, xem mục Hiệu năng | `nc_costing_run/writer.py` | `test_costing_perf.py` |
| YC-23 | CI chạy `golden_allowance.py --check` | `.github/workflows/ci.yml` | CI |
| YC-24 | Bỏ ô "Đã được dùng trong lần tính giá khóa"; câu phía trên form lấy từ lần tính thật | `api/nc_form.py`, `nc_costing_parameter_set.json` | `test_norm117_dot34.py` |
| YC-25 | Câu báo khi gửi, duyệt mở đầu bằng tên và mã quy trình | `api/procedure_workflow.py` | `test_norm117_dot34.py` |
| YC-26 | Lưu xong thì tự kiểm lại, hết lỗi là gửi được | `BsDraft.vue` | `test_norm117_logic.py` |
| YC-27 | Bảng rộng cuộn trong khung | `nc_app.bundle.css` | Xem trên trình duyệt |
| YC-28 | Tên bước dài không cụt giữa chữ; mục con có nội dung riêng thành một bước | `procedure/ai_draft.py` | `test_norm115_ai_split.py` |
| YC-29 | Cảnh báo nội dung gọi tên phần theo mẫu xét nghiệm | `approval.js` | `test_norm117_logic.py` |
| YC-30 | Mỗi loại bản ghi một bộ đếm mã, đếm tiếp từ số lớn nhất | `core/numbering.py`, `hooks.py` | `test_norm117_dot34.py`, `test_norm117_logic.py` |
| YC-32 | Dòng nhân công hiện "4 người × 120 phút" và "đ/giờ"; thiết bị, phòng có đơn vị | `api/costing.py`, `CostLines.vue` | `test_norm117_dot34.py` |
| YC-33 | Dòng Giá thành trong chuỗi dẫn về kết quả đang xem | `TcExplain.vue` | `test_norm117_logic.py` |
| YC-34 | Câu báo đầu vào đã đổi và kiểm tái lập dùng nhãn tiếng Việt | `costing/snapshot.py`, `writer.py` | `test_nc_costing_run_lock.py`, `test_norm117_logic.py` |
| YC-35 | Cột Nguồn ghi số văn bản một lần, cả với kết quả đã lưu | `nc_allowance_rate_set.py`, `costing/explanation.py` | `test_norm117_logic.py` |
| YC-36 | Tệp Bảng ánh xạ tài khoản nhận tên tiếng Việt, vẫn đọc mã | `core/importer.py`, `core/import_sets.py` | `test_norm117_logic.py` |
| YC-37 | Ô lọc chưa chọn hiện "Tất cả" | `NcList.vue` | Xem trên trình duyệt |
| YC-38 | Hệ số quỹ trực bằng 0 hoặc âm bị từ chối | `allowance_inputs.py` | `test_feat040_allowance.py` |
| YC-39 | Báo đúng câu "Chỉ quản trị được tạo, sửa bộ mức nhà nước"; ẩn lựa chọn này với người khác | `nc_allowance_rate_set.py`, `api/nc_form.py` | `test_feat040_allowance.py` |
| YC-40 | Chuông đếm mỗi bản ghi một lần | `api/nc_portal.py`, `NcBell.vue` | `test_norm117_dot34.py` |
| YC-41 | Người không xem được giá thành thấy "không có quyền xem" ở chặng Giá | `NcChain.vue` | `test_norm117_logic.py` |
| YC-42 | Nhãn "Mới có quy trình", "Mới có định mức", "Mới tính giá" | `procedure/chain.py`, `views/index.js` | `test_norm117_logic.py` |
| YC-43 | Hộp Chạy tính giá ghi số dịch vụ và số dòng tính theo khoa | `TcRuns.vue` | Xem trên trình duyệt |
| YC-44 | Năm tài chính không có dấu phân cách hàng nghìn | `NcField.vue`, `NcData.vue` | Xem trên trình duyệt |

## Hiệu năng (YC-22, TC-COST-14)

| Cách đo (máy phát triển, 31/12/2026) | Trước | Sau |
| :-- | --: | --: |
| Chạy cùng cả bộ test site | 332 giây (năm nhóm song song) | 93 giây (ba nhóm song song: tính 22,4; ghi 70,6) |
| Đo riêng | 233 giây (tính 30; ghi 203) | Không đo lại |

Trước đây mỗi dòng chi phí là một lệnh ghi, chiếm phần lớn thời gian. Hai lần đo có số nhóm song song khác nhau nên không so được đúng tỷ lệ; giới hạn 300 giây đã đạt.

## Test cũ phải đổi

| Test | Lý do |
| :-- | :-- |
| `test_norm115_ai_split.py::test_N4_nhuom_gram_moi_thao_tac_mot_buoc` | YC-28: tách "Tiến hành kỹ thuật" thành bước riêng, tên "Tẩy màu…" không còn cụt ở "rửa n" |
| `test_exports_golden.py::test_phu_luc_iv_phan_bo_khop_golden` | YC-20: cột Nội dung in tên thay mã. Số tiền so khớp giữ nguyên |
| `test_norm115_workflow.py::test_mot_phan_trong_chan_ca_bon_hanh_dong_va_neu_ten_phan` | YC-25: câu báo có thêm dòng đầu là tên và mã quy trình; vẫn so khớp nguyên câu |

## Công cụ dọn dữ liệu thử (mục 6 của phiếu)

`core/cleanup_trial.py`, test ở `core/test_cleanup_trial.py`. Chỉ chạy tay trên máy chủ, **sau khi đợt 3 và 4 được nghiệm thu**:

1. `bench --site <site> execute normcore.core.cleanup_trial.show` in danh sách sẽ xóa, danh sách giữ lại để hỏi và mã xác nhận. Không ghi gì.
2. `bench --site <site> backup`
3. `bench --site <site> execute normcore.core.cleanup_trial.run --kwargs "{'confirm': '<mã>'}"`

Lệnh xóa từ chối khi danh sách đã khác lúc xem hoặc không có bản sao lưu trong 2 giờ. Dữ liệu GV, AB-, văn bản LD-00012, bộ mức nhà nước và tài khoản không bị xóa. Bản ghi thử còn được dữ liệu khác dùng thì giữ lại và nêu ra. Mã bắt đầu bằng "THU" mà liền chữ cái khác, như "THUOC-01", không bị coi là dữ liệu thử.

## Việc sau khi triển khai

1. `bench --site <site> migrate` chạy hai patch: liên kết bộ mức với văn bản, tách bộ đếm mã.
2. Lần tính chưa khóa, tính trước khi cập nhật, có dòng phụ cấp: muốn khóa thì phải chạy lại, vì câu ghi nguồn đã đổi (ASM-NORM117-07).
3. QT-28.6-K01-v1 đã soạn từ trước nên không tự đổi. Người soạn sửa tên bước S007 và tách bước S001 trên màn soạn, hoặc soạn lại từ nguồn.
