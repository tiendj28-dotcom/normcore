# NORM-94 — Thiết kế giao diện

Chỉ các điểm giao diện đổi do bản sửa; phần còn lại của mỗi màn hình giữ nguyên thiết kế FEAT gốc. Chuỗi JS viết tiếng Anh trong `__()`, bản dịch không ngữ cảnh ở `normcore/translations/vi.d/NORM-94.csv`; thông báo máy chủ tiếng Việt. Tiền, số, ngày theo NFR-LOC-001 bằng hàm định dạng của Frappe (theo System Settings, ASM-NORM94-10). Chạy được ở 1366 × 768, thao tác bằng bàn phím, chỉ dùng lớp và biến CSS của Desk (NFR-USE-004).

## 1. SCR-DSK-006 Dịch vụ kỹ thuật — nút "Khởi tạo bộ định mức" (YC-01)

Loại: Form chuẩn NC Technical Service, thêm `public/js/technical_service_norm.js` (không sửa `ai_draft_dialog.js` của FEAT-024).

- `refresh`: form không mới → gọi `normcore.api.norm.service_norm_sources(service=frm.doc.name)`. Danh sách rỗng (không có quy trình "Đã ban hành" đọc được, hoặc không có quyền create NC Norm Set, kể cả NC Auditor) → không có nút.
- Có ≥ 1 nguồn: nút "Create norm set" ("Khởi tạo bộ định mức"), nhóm "Norm" ("Định mức"), cạnh nút "Soạn quy trình" của FEAT-024.
  - 1 nguồn → `normcore.norm.create(procedure)` (`public/js/norm_create.js`: hộp chọn hệ thống xét nghiệm khi cần, rồi mở `norm-grid`).
  - Nhiều nguồn → hộp thoại "Choose the published procedure" ("Chọn quy trình đã ban hành"): một trường Select bắt buộc, mỗi lựa chọn "{Khoa} · {Mã quy trình} · v{n} · hiệu lực {ngày}"; nút chính "Create" ("Khởi tạo"); Enter để xác nhận, Esc để đóng.
- Lỗi từ máy chủ: hiện trong hộp thoại như `norm_create.js` đang làm (dòng lỗi tiếng Việt, không mã HTML).
- Đang tải: `freeze` của `frappe.call`.

## 2. SCR-DSK-027 Phương án giá — hộp thoại phê duyệt (YC-07), quyền mở form (YC-02)

- Hộp thoại "Phê duyệt" giữ bố cục cũ (danh sách dòng dưới giá thành, mỗi dòng một ô chọn "Giám đốc xác nhận"). Đổi: gửi `acknowledged_rows` (tên dòng) cho `apply_action`. Thiếu xác nhận → máy chủ trả thông báo nêu "{mã} · {tên dịch vụ}" từng dòng, hiển thị trong `msgprint` có danh sách.
- Trưởng khoa (có User Permission khoa) mở được form phương án có dòng nhiều khoa; nút "Xác nhận" chỉ hiện cho khoa mình chưa xác nhận (theo `get_proposal.my_departments`, không đổi). Dòng khoa khác hiển thị chỉ đọc như hiện tại.
- NC Auditor: form chỉ đọc, không có nút hành động; có menu In và Xuất của Desk (H-07).

## 3. SCR-DSK-026 Bàn so sánh giá (Desk Page Vue `price-compare`) — giá hiệu chỉnh CPI (YC-06)

- Ô chọn "Use CPI-adjusted prices" ("Dùng giá hiệu chỉnh theo chỉ số giá"): lần tải đầu, nếu `cpi.available` và người dùng chưa đổi ô trong phiên → tự bật và tải lại với `use_adjusted=1`. Người dùng tắt được; lựa chọn giữ trong phiên trang.
- Dòng ghi chú dưới bộ lọc, khi bật: "Adjusted to CPI of {MM/YYYY} ({index})" ("Đã hiệu chỉnh theo chỉ số giá tháng {MM/YYYY} ({chỉ số})"). Không có chỉ số tháng tính giá: ô chọn vô hiệu, tooltip "No price index for the costing month; original prices are used" ("Chưa có chỉ số giá của tháng tính giá; dùng giá gốc").
- Bảng tổng: khi bật, cột "Median" ("Trung vị") đổi nhãn thành "Median (adjusted)" ("Trung vị (đã hiệu chỉnh)"), thêm cột "Median (original)" ("Trung vị (giá gốc)") ngay sau, căn phải. `adjusted_missing > 0` → biểu tượng cảnh báo `orange` kèm tooltip "{n} prices lack an index; original price used" ("{n} giá thiếu chỉ số; dùng giá gốc").
- Chi tiết dịch vụ: bảng giá tham chiếu giữ cột giá hiệu chỉnh đã có, thêm cột "Index (effective → costing)" ("Chỉ số (hiệu lực → tính giá)") dạng "102,26 → 106,34".
- Tiền dùng `format_currency` như các cột hiện có.

## 4. SCR-DSK-040 (trang `sensitivity`) — Phân tích độ nhạy (YC-05)

- Hàm `money(v)` trả chuỗi thuần bằng `format_currency(v, <tiền tệ mặc định>)`; không dùng `frappe.format(..., {fieldtype: "Currency"})` (trả HTML). Căn phải bằng lớp `text-right` của ô (đã có). Các cột Gốc, Thử, Chênh lệch, Chi phí trực tiếp gốc/thử.
- Số không phải tiền giữ `fmt()` (`toLocaleString("vi-VN")`) như hiện tại.
- Mọi chuỗi `__()` của `Sensitivity.vue` có bản dịch **không ngữ cảnh** (ví dụ "Unit price" → "Đơn giá"; bản dịch có ngữ cảnh "NC Item" hiện có không áp cho trang).
- Không đổi luồng: "Tính thử", "Đặt lại", Ctrl+Enter, thông báo "Kết quả thử, không lưu".

## 5. SCR-DSK-028 Hộp thoại "Xuất hồ sơ" (YC-08, H-07)

- Mục "Bộ định mức" liệt kê đủ bộ của dịch vụ và của hệ thống xét nghiệm (`get_export_options.norm_sets`); mỗi dòng "{Mã bộ} · {Dịch vụ} · {Khoa}", bộ của hệ thống xét nghiệm thêm "· {Hệ thống}". Không đổi bố cục khác.
- NC Auditor mở được hộp thoại và mọi loại tệp đang bật theo quyền đọc (FEAT-019 đã kiểm bằng `read`).

## 6. Không có màn hình mới

YC-03 (thông báo khóa tiếng Việt từ máy chủ), YC-04 (PDF), YC-09 (Phụ lục II), YC-10 (thông báo tự đóng) không đổi giao diện ngoài nội dung thông báo/tệp.

## Task giao diện

Đã có trong `tasks.md`: T03 (mục 1), T10 (mục 4), T12 (mục 3), T14 (mục 2, hộp thoại), T15 (mục 5). Không thêm task.
