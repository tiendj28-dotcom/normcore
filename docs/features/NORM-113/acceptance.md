# Nghiệm thu NORM-113 — Phiên bản app và định dạng số PDF/DOCX quy trình

Người kiểm: QA (Multica), độc lập với Dev. Commit kiểm: `b9f20e966d4f6faa27b15056c2ec9250f813efbe`. Verdict: **accepted**.

Ghi chú: toàn bộ 2396 test trên site sạch chạy ở `d4eb271`; `b9f20e9` (ASM-NORM113-06, BA quyết) chỉ bỏ ghim số `0.1.0` trong 2 test và thêm test CHANGELOG giảm dần, không đổi mã sản phẩm. Trên `b9f20e9` đã chạy lại: unit 1322 passed, `test_norm113_print_numbers` Ran 5 OK. CI PR ở head mới: unit pass, site Frappe đang chạy (không chờ).

## Lệnh đã chạy
- Site sạch `normcore-verify.test` (new-site, install-app, `run-tests --app normcore`, drop-site, một lần gọi qua `scripts/with_bench.sh`): **Ran 2396 tests, OK**, exit 0.
- `python3 docs/golden/golden_engine.py`, `golden_cls.py`: chạy được. `build_rtm.py docs`: VAN DE: 0.
- pytest unit + golden + độ phủ (`--cov=normcore/costing --cov=normcore/benchmark`): 1375 passed, tổng độ phủ 98%.
- `python3 scripts/check_conventions.py`: exit 0.
- `gh pr checks 112`: "Test trên site Frappe v15" pass, "Tài liệu, golden, unit test" pass.

## Bảng tiêu chí (technical-design mục 3)
| # | Tiêu chí | Bằng chứng | Kết quả |
| --: | :-- | :-- | :-- |
| 1-2 | `__version__ == "0.1.0"`; CHANGELOG khớp | `tests/unit/test_norm113_version.py` xanh | Đạt |
| 3 | `get_versions()` khớp `__version__` | `test_get_versions` OK trên site sạch | Đạt |
| 4-6 | `format_number`, `separators`, `print_context` đúng bảng 2.2 | `tests/unit/test_norm113_number_format.py` xanh | Đạt |
| 7 | HTML in không còn `5.0`; có `<td>5</td>`, `<td>1,5</td>` | `test_html_in_khong_con_so_dang_point_zero` OK | Đạt |
| 8 | `download_pdf` tạo PDF | `test_download_pdf` OK | Đạt |
| 9 | DOCX không còn ô `x.0` | test DOCX trong `test_norm113_print_numbers.py` OK | Đạt |
| 10 | Theo System Settings `number_format` | `test_theo_cai_dat_he_thong` OK | Đạt |
| 11 | Test cũ xanh, không sửa | Diff test chỉ thêm tệp mới (không D/M tệp test); toàn bộ 2396 test OK | Đạt |

## Soát khác
- Diff test: không xóa, skip, nới test. Phạm vi 14 tệp đúng TD; không chạm tài liệu chỉ đọc, golden, `.claude`, `.github`.
- Không có công thức giá, không đổi DocType.

## Giới hạn
- Chưa kiểm bằng trình duyệt trên staging (PR chưa merge, staging chưa có mã mới); kiểm HTML in, PDF, DOCX qua test tự động. Việc sau deploy ở TD mục 4.
