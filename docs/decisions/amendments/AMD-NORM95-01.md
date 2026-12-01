# AMD-NORM95-01 — NC Settings thêm thông tin đơn vị cho header PDF quy trình

Mã theo quy tắc tránh conflict (tiền tố issue). Quyết định BA khi thiết kế NORM-95.

- **Vấn đề**: PDF quy trình (FR-PROC-010) lấy header từ Letter Head mặc định. Trên site có ERPNext, Letter Head mặc định là template Jinja tham chiếu `Company` (`doc.company`), app ghép thô nên in nguyên mã; dù render cũng phụ thuộc ERPNext, trái CLAUDE.md mục 3 điều 4. `data-model.md` không có trường nào lưu tên, logo của đơn vị.
- **Phương án**: NC Settings (Single) thêm mục "Thông tin đơn vị" với `facility_name` (Data, "Tên đơn vị") và `facility_logo` (Attach Image, "Logo đơn vị"), không bắt buộc, không mặc định. Header PDF quy trình dùng hai trường này; Letter Head chỉ là phương án dự phòng khi cả hai trống (ASM-NORM95-01).
- **Tệp sửa**: `docs/data-model.md` (bảng NC Settings, đã sửa trong thiết kế NORM-95); `normcore/nc_core/doctype/nc_settings/nc_settings.json`; `normcore/api/procedure_workflow.py`; `normcore/procedure/printing.py`.
- **Quyền**: theo DocType NC Settings hiện có (NC Admin ghi, NC Auditor đọc); không đổi ma trận `data-model.md` mục 4.
- **Ảnh hưởng FEAT khác**: FEAT-002 (SCR-DSK-031 thêm hai trường), FEAT-009/NORM-94 (PDF quy trình). Không ảnh hưởng số liệu tiền, golden, TC hiện có.
