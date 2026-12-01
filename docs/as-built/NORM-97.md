# As-Built NORM-97 — YC-06: so sánh giá khi tháng tính giá chưa có CPI

Issue NORM-97. Thiết kế: `docs/features/NORM-97/technical-design.md`, `ui-design.md`; nhật ký chạy: `docs/features/NORM-97/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-97.md`.

## Quy tắc đã chốt (ASM-NORM97-01)
Thiếu chỉ số giá (NC CPI Index) của tháng tính giá thì **giữ giá gốc và hiện cảnh báo**; không dùng chỉ số tháng gần nhất để hiệu chỉnh. Căn cứ BR-ADJ-009 ("Không áp dụng" khi thiếu chỉ số), ASM-026-08. Không có công thức mới; `reference.adjusted_price` giữ nguyên.

## Hàm và tệp đã sửa
- `normcore/benchmark/reference.py`: `cpi_status`, `cpi_label`, hằng nhãn, `_vn_num`.
- `normcore/api/price_compare.py`: `_cpi_info(run, use_adjusted)` trả thêm `warning`, `label`, `latest_month`, `latest_index`; `get_comparison` thêm `adjustment_label` cho từng dòng; `get_service_detail` thêm `stats.adjustment_label`. Ba khóa cũ của `cpi` và `label` của FEAT-028 giữ nguyên.
- `normcore/exports/price_comparison.py`: dòng "Hiệu chỉnh CPI" ở trang "Thông tin xuất"; ô B1 cảnh báo ở sheet "Hiệu chỉnh CPI" (A1 giữ `NO_CPI_NOTE`).
- `normcore/public/js/price_compare/PriceCompare.vue`: khối `alert-warning` `role="alert"`, liên kết nhập chỉ số theo quyền tạo, dòng nhãn, `title` nhãn dòng, nhãn ở panel chi tiết. Bản dịch `normcore/translations/vi.d/NORM-97.csv`.

## Cách kiểm
- `pytest normcore/tests/unit/test_benchmark_reference.py` (TC-BM-04: 200.000 → 208.000; `test_NORM97_cpi_*`).
- `normcore.api.test_price_compare` (`TestNORM97Cpi`; 36.000 × 106,34 ÷ 102,26 = 37.436,34), `normcore.api.test_price_proposal`.
- `pytest normcore/tests/unit/test_exports_price_comparison.py normcore/tests/unit/test_norm97_price_compare_ui.py`.

## Việc vận hành
NC Finance nhập NC CPI Index tháng 12/2026 thì lần tính TG-2026-018 tự được hiệu chỉnh, không cần sửa mã.

## Giới hạn
Giao diện chưa thao tác bằng trình duyệt; chỉ có test tĩnh.
