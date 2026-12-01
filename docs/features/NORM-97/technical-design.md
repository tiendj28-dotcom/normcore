# NORM-97 — Thiết kế kỹ thuật: tháng tính giá chưa có chỉ số giá tiêu dùng (YC-06)

Nguồn: issue NORM-97 (YC-06 của biên bản nghiệm thu, hiện trạng lần tính TG-2026-018); `srs.md` FR-BM-006, BR-ADJ-009, FR-OUT-007, TBD-11; `test-cases.md` TC-BM-04; As-Built FEAT-026 (`benchmark/reference.adjust`, `adjusted_price`), FEAT-028 (`benchmark/stats.summarize`, `api/price_compare`), FEAT-030 (`exports/price_comparison`), NORM-94 (`cpi`, `raw`, sheet "Hiệu chỉnh CPI"). Giả định: `docs/decisions/assumptions/NORM-97.md` (ASM-NORM97-01..04).

Không có công thức tính giá mới, không chạm `docs/golden/`. BR-ADJ-009 giữ nguyên ở `reference.adjusted_price` (ASM-026-08).

## 1. Quyết định BA: quy tắc khi thiếu chỉ số tháng tính giá

**Chọn: giữ giá gốc + cảnh báo rõ. Không lấy chỉ số của tháng gần nhất để hiệu chỉnh.** (ASM-NORM97-01)

Căn cứ:
- BR-ADJ-009 (`srs.md:626`): điều kiện áp dụng là "Có chỉ số giá tiêu dùng của **tháng hiệu lực và tháng tính giá**"; ngoại lệ "Không áp dụng". Thiếu chỉ số tháng tính giá thì quy tắc không áp dụng — tài liệu đã nói (bậc (a)).
- ASM-026-08, As-Built FEAT-026: "Thiếu chỉ số tháng nào → không hiệu chỉnh, báo tháng thiếu".
- Dùng chỉ số tháng gần nhất là một công thức khác (giá × chỉ số tháng M−k ÷ chỉ số tháng hiệu lực), không có trong tài liệu; CLAUDE.md cấm tự chế công thức.
- Đảo ngược được: khi NC Finance nhập NC CPI Index tháng tính giá, bàn so sánh và tệp xuất tự hiệu chỉnh (ASM-NORM94-03), không cần sửa mã.

Phần còn thiếu ở bản hiện tại (lỗi của YC-06): khi thiếu chỉ số, hệ thống **im lặng** dùng giá gốc (chỉ có tooltip trên ô chọn bị khóa, `label = null`). Bản sửa thêm:
1. Cảnh báo hiển thị rõ trên Bàn so sánh giá (SCR-DSK-026) và trong tệp so sánh (FR-OUT-007), nêu tháng thiếu và tháng gần nhất đã có chỉ số (chỉ để thông tin, không dùng để tính).
2. Nhãn hiệu chỉnh nói rõ đã / chưa hiệu chỉnh và tháng chỉ số đã dùng.

## 2. Phạm vi

| Mã | Mức | Nội dung |
| :-- | :-- | :-- |
| FR-BM-006, BR-ADJ-009 | Sửa | Trạng thái chỉ số tháng tính giá + nhãn; không đổi công thức |
| FR-ADJ-002 (FEAT-028) | Sửa | `get_comparison`, `get_service_detail` trả nhãn hiệu chỉnh và cảnh báo |
| FR-OUT-007 | Sửa | Tệp so sánh ghi cảnh báo / nhãn hiệu chỉnh |
| TC-BM-04 | Giữ | Test hiện có phải xanh |

Ngoài phạm vi: DocType mới hay trường mới (không có); đổi mặc định `use_adjusted = 0` của API (ASM-NORM94-03 giữ nguyên); đổi trường `label` (nhãn "Chưa đủ dữ liệu so sánh" của FEAT-028, ASM-NORM97-02).

## 3. Logic thuần — `normcore/benchmark/reference.py`

Thêm hằng và hai hàm (không gọi frappe; độ phủ tính vào `--cov=normcore/benchmark`).

```python
CPI_LABEL_ADJUSTED = "Đã hiệu chỉnh CPI tháng {month} (chỉ số {index})"
CPI_LABEL_ADJUSTED_MISSING = "; {n} giá thiếu chỉ số giữ giá gốc"
CPI_LABEL_RAW = "Giá gốc, chưa hiệu chỉnh CPI"
CPI_LABEL_MISSING = "Chưa hiệu chỉnh CPI: thiếu chỉ số giá tháng {month}; đang dùng giá gốc"
CPI_LATEST_HINT = ". Tháng gần nhất có chỉ số: {month} (chỉ để tham khảo, không dùng để hiệu chỉnh)"
CPI_NO_INDEX_HINT = ". Chưa có chỉ số giá tháng nào"
```

| Hàm | Hành vi | BR |
| :-- | :-- | :-- |
| `cpi_status(cpi_by_month, target_month) -> dict` | `tgt = month_start(target_month)`; `index = cpi_by_month.get(tgt)`; `available = _valid_index(index)`. `latest_month` = tháng lớn nhất **≤ tgt** có chỉ số hợp lệ, khác `tgt`; không có → `None`; `latest_index` tương ứng. `warning` = `None` khi `available`, ngược lại `CPI_LABEL_MISSING` + (`CPI_LATEST_HINT` nếu có `latest_month`, không thì `CPI_NO_INDEX_HINT`). Trả `{"available", "target_month": tgt, "index_target": index if available else None, "latest_month", "latest_index", "warning"}` | BR-ADJ-009 "Không áp dụng", ASM-NORM97-01 |
| `cpi_label(status, use_adjusted, adjusted_missing=0) -> str` | `not status["available"]` → `CPI_LABEL_MISSING` (không kèm gợi ý). `available` và `not use_adjusted` → `CPI_LABEL_RAW`. `available` và `use_adjusted` → `CPI_LABEL_ADJUSTED` + (`CPI_LABEL_ADJUSTED_MISSING` nếu `adjusted_missing > 0`) | ASM-NORM97-02 |

Định dạng: `{month}` = `MM/YYYY`; `{index}` theo kiểu Việt (dấu phẩy thập phân, bỏ số 0 thừa: 106,34; 104). Dùng lại `exports/price_comparison._vn` nếu import được mà không kéo frappe; nếu không, viết `_vn_num` trong `reference.py` cùng quy tắc (thuần, có test). Không tạo hàm định dạng thứ ba.

Ví dụ kiểm được (tháng tính 12/2026):
- `cpi_by_month = {11/2026: 106.1}` → `available = False`, `latest_month = 2026-11-01`, `warning = "Chưa hiệu chỉnh CPI: thiếu chỉ số giá tháng 12/2026; đang dùng giá gốc. Tháng gần nhất có chỉ số: 11/2026 (chỉ để tham khảo, không dùng để hiệu chỉnh)"`.
- `{}` → `warning` kết thúc bằng `". Chưa có chỉ số giá tháng nào"`.
- `{12/2026: 104}`, `use_adjusted=True`, `adjusted_missing=2` → `"Đã hiệu chỉnh CPI tháng 12/2026 (chỉ số 104); 2 giá thiếu chỉ số giữ giá gốc"`.
- Chỉ số tháng sau tháng tính (01/2027) không được chọn làm `latest_month`.

## 4. API — `normcore/api/price_compare.py`

- `_cpi_info(run)`: thay thân bằng `ref.cpi_status(benchmark_api._cpi_by_month(), run.costing_date)`. Ba khóa cũ (`available`, `target_month`, `index_target`) giữ nguyên tên, kiểu, giá trị (test NORM-94 `TestYC06Cpi` phải xanh nguyên); thêm `latest_month`, `latest_index`, `warning`, `label`.
  - `cpi.label = ref.cpi_label(status, use_adjusted)` — nhãn của cả bảng theo `use_adjusted` của lời gọi. `_cpi_info` nhận thêm tham số `use_adjusted=False` (mặc định giữ hành vi cũ cho `price_proposal`).
- `get_comparison(...)`: mỗi dòng thêm `adjustment_label = ref.cpi_label(cpi, use_adjusted and cpi["available"], summary["adjusted_missing"])`. Tính `cpi` một lần trước vòng lặp.
  - `use_adjusted = 1` nhưng không có chỉ số tháng tính: thống kê vẫn là giá gốc (như hiện nay, mọi dòng rơi về giá gốc), `adjustment_label` = `CPI_LABEL_MISSING`; không bỏ cờ.
- `get_service_detail(...)`: `cpi` như trên; `stats` thêm `adjustment_label`.
- Trường `label` (FEAT-028) **không đổi** (ASM-NORM97-02).
- Quyền: không đổi (kiểm như hiện có).

## 5. Tệp so sánh — FR-OUT-007

`api/price_proposal.comparison_data`: không đổi luồng; `cpi` đã có thêm khóa mới nhờ `_cpi_info` (gọi với `use_adjusted = cpi.available`, tức sheet "Hiệu chỉnh CPI" dùng giá hiệu chỉnh khi có).

`exports/price_comparison.build_workbook` (thuần):
- Khi `data.get("cpi") is not None`, thêm một dòng vào trang "Thông tin" qua `meta["extra"]`: nhãn `"Hiệu chỉnh CPI"`, giá trị:
  - có chỉ số: `"Đã hiệu chỉnh CPI tháng MM/YYYY (chỉ số X) ở sheet \"Hiệu chỉnh CPI\"; sheet \"Tổng hợp\" và \"Giá tham chiếu\" dùng giá gốc"`;
  - thiếu: `cpi["warning"]`.
- Sheet "Hiệu chỉnh CPI" khi thiếu chỉ số: **A1 giữ nguyên `NO_CPI_NOTE`** (test FEAT-030/NORM-94 so khớp tuyệt đối, ASM-NORM97-03); thêm **B1** = `cpi["warning"]` khi khóa có (vẫn một dòng, `max_row == 1`); A1, B1 chữ đậm, B1 tô nền cảnh báo (vàng nhạt `FFF4CE`, chữ đen — đủ tương phản NFR-USE-004).
- Sheet "Hiệu chỉnh CPI" khi có chỉ số: A1 giữ `"Chỉ số giá tháng MM/YYYY: X"` như hiện nay.

## 6. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC / nguồn | FR / BR |
| :-- | :-- | :-- | :-- |
| 1 | `adjusted_price(200000, 100, 104) == Decimal("208000.00")` (test hiện có) | TC-BM-04 | FR-BM-006, BR-ADJ-009 |
| 2 | `cpi_status` với chỉ có tháng 11/2026 (106,1), tháng tính 12/2026: `available False`, `index_target None`, `latest_month 2026-11-01`, `warning` đúng chuỗi mục 3 | NORM-97, ASM-NORM97-01 | BR-ADJ-009 |
| 3 | `cpi_status({}, ...)`: `latest_month None`, `warning` kết thúc "Chưa có chỉ số giá tháng nào"; chỉ số tháng sau tháng tính không được chọn | ASM-NORM97-01 | BR-ADJ-009 |
| 4 | `cpi_label` cho ba trường hợp mục 3 đúng chuỗi | ASM-NORM97-02 | FR-BM-006 |
| 5 | Lần tính tháng 12/2026, NC CPI Index chỉ đến 11/2026: `get_comparison(run)` trả `cpi.available False`, `cpi.warning` chứa "thiếu chỉ số giá tháng 12/2026" và "11/2026"; mọi dòng `adjustment_label` = "Chưa hiệu chỉnh CPI: thiếu chỉ số giá tháng 12/2026; đang dùng giá gốc"; trung vị = trung vị giá gốc | NORM-97 (hiện trạng TG-2026-018) | FR-BM-006, FR-ADJ-002 |
| 6 | Cùng lần tính, thêm NC CPI Index 12/2026 = 106,34, giá 36.000 hiệu lực 09/2025 với chỉ số 09/2025 = 102,26: `get_comparison(run, use_adjusted=1)`: giá hiệu chỉnh = `adjusted_price(36000, 102.26, 106.34)` = **37.436,34**; `raw.median` là trung vị giá gốc; `adjustment_label` = "Đã hiệu chỉnh CPI tháng 12/2026 (chỉ số 106,34)" | NORM-97 tiêu chí 2, TC-BM-04 (công thức) | BR-ADJ-009 |
| 7 | Có chỉ số 12/2026 nhưng một giá thiếu chỉ số tháng hiệu lực: `adjustment_label` có "; 1 giá thiếu chỉ số giữ giá gốc", `adjusted_missing = 1` | ASM-028-02 | BR-ADJ-009 |
| 8 | Có chỉ số, `use_adjusted = 0`: `cpi.label` = "Giá gốc, chưa hiệu chỉnh CPI" | ASM-NORM97-02 | FR-BM-006 |
| 9 | Ba khóa cũ của `cpi` và trường `label` không đổi: `TestYC06Cpi`, test FEAT-028, FEAT-030 hiện có xanh nguyên | NORM-94, FEAT-028, FEAT-030 | — |
| 10 | Tệp so sánh, thiếu chỉ số: sheet "Hiệu chỉnh CPI" A1 = `NO_CPI_NOTE`, B1 = `cpi.warning`, `max_row == 1`; trang "Thông tin" có dòng "Hiệu chỉnh CPI" = `cpi.warning` | NORM-97, FR-OUT-007 | FR-OUT-007 |
| 11 | Tệp so sánh, có chỉ số: trang "Thông tin" dòng "Hiệu chỉnh CPI" bắt đầu "Đã hiệu chỉnh CPI tháng 12/2026 (chỉ số 106,34)" | FR-OUT-007 | FR-OUT-007 |
| 12 | Bàn so sánh giá thiếu chỉ số: có khối cảnh báo `role="alert"` hiển thị `cpi.warning` (không chỉ tooltip); có chỉ số: dòng trạng thái hiển thị `cpi.label` (UI mục 1) | NORM-97 | FR-BM-006 |

Giá trị 37.436,34: 36.000 × 106,34 ÷ 102,26 = 37.436,338… → `ROUND_HALF_UP` 2 chữ số (ASM-026-08). Số 106,34 là dữ liệu thử của biên bản; test dùng số này làm dữ liệu vào, không phải giá trị CPI thật.

## 7. Giả định và rủi ro

- ASM-NORM97-01..04: `docs/decisions/assumptions/NORM-97.md`.
- Rủi ro: chuỗi nhãn tiếng Việt nằm trong Python (không qua `_()`), giống `LABEL_INSUFFICIENT` của FEAT-028 — nhất quán với mã hiện có.
- Rủi ro: TBD-11 (nguồn CPI) chưa chốt; khi chốt khác (ví dụ cho dùng tháng gần nhất), đổi ở một chỗ `cpi_status` + AMD, không động công thức.
