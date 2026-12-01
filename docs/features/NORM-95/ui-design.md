# NORM-95 — Thiết kế giao diện

Chỉ các điểm giao diện đổi do bản sửa. Nhãn trường DocType viết tiếng Việt trong JSON như các trường NC Settings hiện có (NFR-MNT-003). Chạy được ở 1366 × 768, chỉ dùng form chuẩn Desk (NFR-USE-004). Không có JS mới.

## 1. SCR-DSK-031 Tham số vận hành (form Single NC Settings) — mục "Thông tin đơn vị" (AMD-NORM95-01)

Loại: Form chuẩn, không JS.

- Mục mới đầu form, tiêu đề "Thông tin đơn vị", trên mục "Tham số vận hành".
- Hai cột: trái "Tên đơn vị" (Data, ví dụ "Bệnh viện Đa khoa An Bình"); phải "Logo đơn vị" (Attach Image, xem trước ảnh chuẩn Frappe).
- Mô tả dưới trường: "In ở đầu trang PDF quy trình kỹ thuật" / "Ảnh PNG/JPG; in ở đầu trang PDF quy trình kỹ thuật".
- Không bắt buộc. NC Admin sửa được; NC Auditor và vai trò khác xem chỉ đọc (quyền DocType không đổi).
- Trạng thái: trống (mặc định site cũ) — không cảnh báo; đã khai — lưu như mọi tham số.

## 2. PDF quy trình kỹ thuật (FR-PROC-010, đầu ra của nút "Tải PDF" trên form NC Clinical Procedure / trình soạn quy trình)

Nút, vị trí, quyền không đổi. Chỉ phần đầu trang 1 của PDF đổi:

```
┌───────────────────────────────────────────────┐
│ [logo ≤60px]  BỆNH VIỆN ĐA KHOA AN BÌNH        │  ← header NormCore (NC Settings)
├───────────────────────────────────────────────┤
│ DỰ THẢO (chỉ bản Nháp)                         │
│ QUY TRÌNH KỸ THUẬT …  (thân Print Format cũ)   │
```

- Header: một dòng, logo trái (cao tối đa 60px, giữ tỉ lệ), tên đơn vị đậm 14px canh giữa theo chiều dọc với logo; đường kẻ mảnh `1px solid #888` dưới header. Chỉ có tên → chỉ dòng chữ; chỉ có logo → chỉ ảnh; cả hai trống → dùng Letter Head mặc định nếu render được, không thì không có header (thân bắt đầu ngay).
- Không bao giờ hiện mã template (`{%`, `{{`).
- Thân PDF giữ nguyên (TC-PROC-07): tiêu đề, dịch vụ, khoa, bảng Số hiệu/Phiên bản/Số quyết định/Ngày hiệu lực/Trạng thái, các mục, các bước, chữ ký, chữ "DỰ THẢO".
