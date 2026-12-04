# NORM-113 — Phiên bản app và định dạng số trong PDF/DOCX quy trình (thiết kế kỹ thuật)

Nguồn: NORM-113 (ISSUE-19 [Thấp] của biên bản nghiệm thu; mục 8.2 tài liệu yêu cầu sửa lỗi: ghi số phiên bản app sau mỗi đợt). Đối chiếu: NFR-LOC-001 (số hiển thị kiểu `1.234.567`), FR-PROC-010 (PDF quy trình), FR-PROC-011 (DOCX cùng nội dung), NORM-98 (`normcore/core/locale_vn.py`: `number_format = "#.###,##"`).

Giả định: `docs/decisions/assumptions/NORM-113.md` (ASM-NORM113-01..05). Không có AMD, CF, DEF mới. Không chạm `docs/golden/`, không có công thức, không đổi DocType, không đổi dữ liệu lưu.

## 1. Hiện trạng (khảo sát mã trên `origin/develop` `7936a21`)

### 1.1 Phiên bản

| Điểm | Mã | Kết luận |
| :-- | :-- | :-- |
| Số phiên bản | `normcore/__init__.py`: `__version__ = "0.0.1"`; `pyproject.toml` `dynamic = ["version"]` (flit đọc `__version__`) | Chưa tăng sau các đợt NORM-94..105 |
| Nơi Frappe đọc | `frappe/utils/change_log.py::get_versions` → `frappe.get_attr("normcore.__version__")` | Chỉ cần đổi `__version__`; không cần hook |
| CHANGELOG | Không có tệp `CHANGELOG.md` ở gốc repo | Chưa có nhật ký phát hành |

### 1.2 Số trong PDF/DOCX quy trình

| Điểm | Mã | Kết luận |
| :-- | :-- | :-- |
| Kiểu trường | `NC Procedure Step.reference_minutes`, `NC Procedure Resource.quantity`: `Float` | Giá trị đọc ra là `float` (`5.0`) |
| Ngữ cảnh in | `normcore/procedure/printing.py::print_context` trả `phases[].steps[].minutes` = giá trị thô, `resources` = danh sách dict thô | Không định dạng số |
| PDF | Print Format `NC Clinical Procedure Standard` (`nc_procedure/print_format/...json`): `{{ s.minutes }}`, `{{ r.quantity }}` → Jinja in `5.0` | **Lỗi** |
| DOCX | `normcore/exports/procedure_docx.py:46, 56`: `str(s["minutes"])`, `str(r["quantity"])` → `5.0` | **Lỗi** |
| Hàm sẵn có | `benchmark/reference.py::_vn_num`, `exports/price_comparison.py::_vn`, `benchmark/proposal.py::_vn_money` | Cố định kiểu Việt, riêng tư từng module; không đọc cài đặt hệ thống. Không tái dùng, không refactor (ngoài phạm vi) |

Print Format này cũng là mẫu in mặc định trên Desk (Xem in), vì vậy sửa ở ngữ cảnh in là sửa cả ba đường: Xem in, `download_pdf`, `download_docx`.

## 2. Phạm vi (Dev, nhánh `feat/NORM-113-phien-ban-dinh-dang-so`, một PR)

### 2.1 Quy ước phiên bản (ASM-NORM113-01, -02)

- SemVer `MAJOR.MINOR.PATCH`, nguồn duy nhất là `normcore/__init__.py::__version__`.
  - `0.MINOR.0`: mỗi **đợt** đưa lên `main` (một đợt = nhóm sửa lỗi/tính năng sau một lần nghiệm thu) tăng MINOR, PATCH về 0.
  - `0.MINOR.PATCH`: sửa nóng đưa thẳng lên `main` giữa hai đợt tăng PATCH.
  - `1.0.0`: bản phát hành R1 (khớp tag `v1.0.0` ở CLAUDE.md mục 9); `2.0.0`, `3.0.0` cho R2, R3.
- Ai tăng: PR cuối của đợt (hoặc PR phát hành `develop → main`) đổi `__version__` và thêm mục CHANGELOG **trên develop** trước khi người merge vào `main`; người gắn tag `v<version>` khi merge `main`. Agent không chạm `main`, không gắn tag (CLAUDE.md mục 3).
- Đợt này: **`0.1.0`** = các sửa lỗi sau nghiệm thu 1–5 (NORM-94..NORM-113).
- `CHANGELOG.md` ở gốc repo, kiểu Keep a Changelog, tiếng Việt. Mỗi phiên bản một mục `## [x.y.z] - YYYY-MM-DD`, liệt kê mã issue và một dòng mô tả. Mục đầu tiên (mới nhất) phải trùng `__version__`. Ngày của mục `0.1.0` là ngày PR này mở (Dev điền).
- As-Built `docs/as-built/NORM-113.md` (QA viết) ghi: phiên bản `0.1.0`, quy ước trên, lệnh kiểm trên staging.

### 2.2 Định dạng số trong ngữ cảnh in (ASM-NORM113-03, -04)

Logic thuần trong `normcore/procedure/printing.py` (pytest không cần site):

```python
DEFAULT_SEPARATORS = (",", ".")   # (dấu thập phân, dấu nhóm nghìn) theo NFR-LOC-001
MAX_DECIMALS = 3

def separators(decimal_str, group_str):
    """(thập phân, nhóm) dùng được. decimal_str rỗng (mẫu '#.###', '#,###') → ',' nếu nhóm là '.', ngược lại '.'."""

def format_number(value, seps=DEFAULT_SEPARATORS, max_decimals=MAX_DECIMALS) -> str:
    """None hoặc '' → ''. Làm tròn ROUND_HALF_UP tới max_decimals bằng Decimal(str(value)),
    bỏ số 0 thừa ở phần lẻ; phần lẻ bằng 0 thì không in dấu thập phân. Nhóm nghìn bằng seps[1].
    Số âm giữ dấu '-'. Giá trị không phải số → trả str(value) (không ném lỗi khi in)."""
```

| Vào | `seps` | Ra |
| :-- | :-- | :-- |
| `5.0` / `12.0` / `40.0` | mặc định | `5` / `12` / `40` |
| `0` / `0.0` | mặc định | `0` |
| `None` | mặc định | `` (chuỗi rỗng) |
| `2.5` | mặc định | `2,5` |
| `0.125` | mặc định | `0,125` |
| `1.0004` | mặc định | `1` |
| `1.2345` | mặc định | `1,235` (ROUND_HALF_UP) |
| `1234.5` | mặc định | `1.234,5` |
| `1234567` | mặc định | `1.234.567` |
| `1234.5` | `(".", ",")` | `1,234.5` |
| `-3.0` | mặc định | `-3` |

`print_context(doc, signatures, today=None, number_seps=DEFAULT_SEPARATORS)`:

- Mỗi dòng bước thêm `minutes_text = format_number(s.get("reference_minutes"), number_seps)`; giữ `minutes` (giá trị thô) để không vỡ mã/test cũ.
- `resources`: trả **bản sao** từng dict (không sửa dict của gọi), thêm `quantity_text = format_number(r.get("quantity"), number_seps)`. Áp dụng cả cho `phases[].steps[].resources`.
- Không định dạng trường nào khác (ngày đã có `format_date`).

Lớp Frappe (`normcore/api/procedure_workflow.py`):

- Hàm mới `_number_seps()`: `fmt = frappe.db.get_single_value("System Settings", "number_format") or "#,###.##"`; `dec, group, _ = frappe.utils.get_number_format_info(fmt)`; trả `printing.separators(dec, group)`.
- `get_print_context(doc)` truyền `number_seps=_number_seps()` vào `printing.print_context`.

Mẫu in và DOCX chỉ đổi chỗ đọc giá trị:

- Print Format JSON `nc_clinical_procedure_standard.json`: `{{ s.minutes if s.minutes is not none else "" }}` → `{{ s.minutes_text }}`; `{{ r.quantity if r.quantity is not none else "" }}` → `{{ r.quantity_text }}`. Không đổi gì khác trong mẫu. (Print Format là bản ghi `standard = Yes` của module; `bench migrate` cập nhật khi `modified` tăng — Dev tăng `modified` trong JSON.)
- `normcore/exports/procedure_docx.py:46`: `cells[3].text = s["minutes_text"]`; `:56`: `cells[2].text = r["quantity_text"]`. Dùng `.get(..., "")` để DOCX vẫn dựng được với ngữ cảnh cũ (an toàn khi gọi trực tiếp `build_docx` từ test cũ).

Không đổi: API `download_pdf`, `download_docx`, quyền, nhật ký "Xuất tệp", header đơn vị (NORM-95), nhúng ảnh (YC-04).

## 3. Bảng tiêu chí nghiệm thu

| # | Điều kiện kiểm được | Nguồn | Test |
| --: | :-- | :-- | :-- |
| 1 | `normcore.__version__` khớp SemVer `^\d+\.\d+\.\d+$` (không ghim số cụ thể, ASM-NORM113-06) | NORM-113, mục 8.2 | `tests/unit/test_norm113_version.py` |
| 2 | `CHANGELOG.md` tồn tại; mục `## [x.y.z]` đầu tiên bằng `__version__`; các mục giảm dần nghiêm ngặt theo bộ số `(MAJOR, MINOR, PATCH)`; mục `0.1.0` có và nhắc `NORM-113` | NORM-113, ASM-NORM113-06 | như 1 |
| 3 | Trên site: `frappe.utils.change_log.get_versions()["normcore"]["version"] == normcore.__version__` (giá trị `0.1.0` của đợt này do tiêu chí 2 bảo đảm và người vận hành kiểm trên staging, mục 4) | NORM-113 tiêu chí 1, ASM-NORM113-06 | `tests/test_norm113_print_numbers.py::test_get_versions` |
| 4 | `format_number` đúng toàn bộ bảng 2.2 | NFR-LOC-001 | `tests/unit/test_norm113_number_format.py` |
| 5 | `separators("", ".") == (",", ".")`; `separators("", ",") == (".", ",")`; `separators(",", ".") == (",", ".")`; `separators(".", ",") == (".", ",")` | ASM-NORM113-04 | như 4 |
| 6 | `print_context` với `reference_minutes` `5.0, 12.0, 40.0` và `quantity` `2.0, 1.5`: `minutes_text` lần lượt `5, 12, 40`; `quantity_text` `2`, `1,5`; dict nguồn không bị thêm khóa | FR-PROC-010, NFR-LOC-001 | như 4 |
| 7 | HTML in (`procedure_workflow._html(doc)`) của quy trình có bước 5.0/12.0/40.0 phút, nguồn lực 2.0 và 1.5: chứa `<td>5</td>`, `<td>12</td>`, `<td>40</td>`, `<td>2</td>`, `<td>1,5</td>`; **không** khớp regex `<td>-?\d[\d.,]*\.0</td>` | NORM-113 tiêu chí 2, FR-PROC-010 | `tests/test_norm113_print_numbers.py` |
| 8 | `download_pdf` chạy thành công cho quy trình đó (có `filecontent` bắt đầu `%PDF`) | FR-PROC-010 | như 7 |
| 9 | DOCX (`download_docx` → mở bằng `python-docx`): ô "Phút" là `5`, `12`, `40`; ô "Số lượng" là `2`, `1,5`; không ô bảng nào khớp `^-?\d[\d.,]*\.0$` | NORM-113 tiêu chí 2, FR-PROC-011 | như 7 |
| 10 | Đặt System Settings `number_format = "#,###.##"` trong test (khôi phục ở `tearDown`): HTML in hiện `1.5` cho 1,5 và `1,234.5` cho 1234,5 — định dạng theo cài đặt hệ thống | NORM-113 yêu cầu 2 | như 7 |
| 11 | Test cũ `test_procedure_printing.py`, `test_procedure_docx.py`, `test_procedure_print.py` vẫn xanh, không sửa | CLAUDE.md mục 3 | bộ test hiện có |

## 4. Người vận hành (ngoài PR)

Sau khi PR merge và staging tự deploy:

1. `bench --site <staging> console` → `from frappe.utils.change_log import get_versions; get_versions()["normcore"]["version"]` → `'0.1.0'`.
2. Mở QT-AB-NGO-THAYBANG-AB-NGOAI-v3 (hoặc quy trình bất kỳ có bước), In PDF và Tải DOCX: cột Phút, Số lượng không còn `.0`.
3. Khi đưa đợt lên `main`: gắn tag `v0.1.0`.

## 5. Rủi ro

| Rủi ro | Xử lý |
| :-- | :-- |
| Site đã có bản Print Format bị người dùng sửa tay (`custom`), migrate không ghi đè | Print Format là `standard`; test 7 đọc mẫu từ CSDL sau migrate nên phát hiện. Nếu site nghiệm thu có bản sửa tay: người vận hành xóa thay đổi theo As-Built |
| Đổi dấu thập phân làm sai số có 3 chữ số lẻ (`0.125` hiểu nhầm là nghìn) | `,` là dấu thập phân kiểu Việt (NFR-LOC-001); bảng 2.2 khóa `0,125` |
| Quên tăng phiên bản ở đợt sau | Test 2 buộc CHANGELOG và `__version__` đi cùng nhau; quy ước ghi ở As-Built |
