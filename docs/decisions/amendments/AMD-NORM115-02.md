# AMD-NORM115-02 — Loại sự kiện "Sửa nội dung" trong sổ sự kiện, và hai bổ sung kỹ thuật cho `/nc`

Mã theo quy tắc tránh conflict (tiền tố việc). Căn cứ: phiếu AMD-NORM115-01 mục 2 (thay đổi nghiệp vụ được phép: G3, G10 "Thêm sự kiện nhật ký: lưu nội dung; thêm, sửa, xóa bước; từ chối kèm lý do"); FR-AUD-001 (ghi người, thời điểm, giá trị trước và sau khi bản ghi được sửa); FR-AUD-003 (tra cứu theo thứ tự thời gian). Thiết kế: `docs/features/NORM-115/technical-design.md` mục 4.2.

## 1. Sổ sự kiện: thêm loại "Sửa nội dung" (G3)

- **Vấn đề**: `NC Audit Event.event_type` chỉ có 7 giá trị (Chuyển trạng thái, Khóa, Xuất tệp, Đổi cấu hình, Gọi AI, Nhập tệp, Xóa). Lưu các phần văn bản, thêm, sửa, xóa, sắp lại bước và nguồn lực của quy trình chỉ để lại Version (lớp `track_changes`), không có dòng trong sổ sự kiện, nên màn Nhật ký (`#ks.nk`, SCR-DSK-030) không thấy (G3).
- **Phương án**: thêm giá trị thứ 8 **"Sửa nội dung"** vào `event_type`. Các API ghi nội dung quy trình trong `normcore/api/procedure.py` gọi `core.audit.log_event("Sửa nội dung", "NC Clinical Procedure", <tên>, detail=<mô tả ngắn>)` sau khi lưu thành công. Nội dung `detail` ở technical-design mục 4.2.
- **Tệp sửa**: `docs/data-model.md` (dòng `event_type` của NC Audit Event: thêm "/ Sửa nội dung **[AMD-NORM115-02]**"), `normcore/nc_core/doctype/nc_audit_event/nc_audit_event.json` (thêm một dòng vào `options`), `normcore/api/procedure.py`.
- **Không đổi**: quyền của NC Audit Event (không ai sửa, xóa; FR-AUD-002), các loại sự kiện cũ, `_last_reject`, `_last_withdraw`.
- **Migrate**: chỉ thêm lựa chọn Select; `bench migrate` cập nhật, không cần patch, không đổi dữ liệu cũ.

## 2. Sự kiện từ chối: gọi tên khi hiển thị, không đổi loại khi ghi (G10)

- **Vấn đề**: từ chối quy trình được ghi là "Chuyển trạng thái" (ví dụ "Chờ trưởng khoa duyệt → Nháp") kèm lý do ở `detail`, nhưng `#ks.nk` không hiện `detail` và không gọi tên "Từ chối".
- **Phương án**: **giữ nguyên cách ghi** (loại "Chuyển trạng thái", lý do ở `detail`) vì `procedure_workflow._last_reject` và test cũ dựa vào đó. `api/audit.get_events` trả thêm trường tính `event_label` theo hàm thuần `core/audit_labels.py::event_label(row)`: chuyển từ một trạng thái chờ duyệt về "Nháp" → "Từ chối (cấp trưởng khoa | hội đồng | giám đốc)"; còn lại → `event_type`. `#ks.nk` hiện `event_label` và cột "Ghi chú" (`detail`).
- **Không đổi**: dữ liệu, DocType, quyền.

## 3. Địa chỉ Desk dùng chung cho `/nc` (G26)

- **Vấn đề**: `/nc` dựng cứng `/app/<doctype>/<tên>` ở nhiều nơi (`screens.js::DESK`, `NcList.vue`, các màn hình). Site nghiệm thu chạy Frappe v16 (CF-005), nơi Desk ở `/desk`; mọi liên kết rơi về trang chủ (G26).
- **Phương án**: `nc_portal.get_boot()` trả thêm `desk_base` = `frappe.conf.nc_desk_base` nếu có, nếu không thì `"/desk"` khi phiên bản Frappe ≥ 16, `"/app"` khi v15 (hàm thuần `core/nc_personas.py::desk_base(major, override)`). Mọi liên kết Desk của `/nc` dựng qua một hàm `nc_app/desk.js::deskUrl()`. Không đổi `hooks.py`, không đổi tuyến của Desk.
- **Thay một điểm của AMD-NORM114-01**: "nút Mở trên Desk (`/app/<doctype-slug>/<name>`)" đọc là "nút Mở trên Desk (`<desk_base>/<doctype-slug>/<name>`)".

## 4. Ảnh hưởng

- FEAT khác: không. Không đổi số liệu tiền, công thức, `docs/golden/`, TC nghiệp vụ, giá trị mong đợi của test cũ.
- Đảo ngược: bỏ lựa chọn "Sửa nội dung" (dòng sự kiện đã ghi vẫn đọc được dạng chuỗi), bỏ `event_label`, `desk_base`.
- Tài liệu sửa kèm (Dev làm ở task T01 của NORM-115): `docs/data-model.md` như mục 1; `docs/architecture.md` ADR-010 thêm đoạn **[NORM-115]** "Bề mặt `/nc` được gọi API ghi sẵn có và API mới trong `normcore/api/` theo AMD-NORM115-01 mục 2; liên kết sang Desk dựng từ `desk_base` (AMD-NORM115-02 mục 3)".
