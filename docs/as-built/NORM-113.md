# As-Built NORM-113 — Phiên bản app và định dạng số PDF/DOCX quy trình (ISSUE-19)

Issue NORM-113. Thiết kế: `docs/features/NORM-113/technical-design.md`; giả định: `docs/decisions/assumptions/NORM-113.md`. NFR-LOC-001, FR-PROC-010/011. Người nghiệm thu: QA (Multica). Không đổi DocType, quyền, công thức, golden.

## Đã làm
- Phiên bản: `normcore/__init__.py::__version__ = "0.1.0"` (đợt sửa sau nghiệm thu 1-5). Quy ước SemVer: tăng MINOR mỗi đợt lên `main`, PATCH cho sửa nóng, `1.0.0` = R1; PR cuối của đợt đổi `__version__` và `CHANGELOG.md`; người merge gắn tag `v<version>`.
- `CHANGELOG.md` ở gốc repo, mục đầu khớp `__version__` (có test).
- `normcore/procedure/printing.py`: `separators`, `format_number`; `print_context` thêm `minutes_text`, `quantity_text`.
- `normcore/api/procedure_workflow.py::_number_seps` đọc System Settings `number_format`.
- Print Format `NC Clinical Procedure Standard` và `normcore/exports/procedure_docx.py` dùng các trường `*_text`: số nguyên không còn `.0`.

## Cách kiểm
- `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm113_print_numbers'`
- `pytest normcore/tests/unit/test_norm113_number_format.py normcore/tests/unit/test_norm113_version.py`

## Việc của người vận hành
1. Sau deploy staging: `bench --site <site> migrate`; `get_versions()["normcore"]["version"]` phải là `0.1.0`.
2. Mở quy trình QT-AB-NGO-THAYBANG-AB-NGOAI-v3, In PDF và Tải DOCX: cột Phút, Số lượng không còn `.0`.
3. Khi đưa đợt lên `main`: gắn tag `v0.1.0`.

## Giới hạn
- Chưa kiểm bằng trình duyệt trên staging; PDF/DOCX kiểm bằng test tự động.
