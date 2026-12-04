# As-Built NORM-107 — Bàn so sánh giá luôn báo "Không mở được Bàn so sánh giá" (ISSUE-13, NEW-01)

Issue NORM-107. Thiết kế: `docs/features/NORM-107/technical-design.md`; nhật ký: `docs/features/NORM-107/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-107.md`. Liên quan FEAT-028, FEAT-029, NORM-27. Không đổi API, DocType, quyền, công thức, golden, chuỗi dịch.

## Nguyên nhân
`callApi` trong `normcore/public/js/price_compare/PriceCompare.vue` trả về jQuery Deferred (kết quả `frappe.call`), không có `.finally`. `loadScenario` gọi `.finally` nên ném TypeError trong `.then` của `load`; `.catch` của `load` hiện hộp "Không mở được Bàn so sánh giá.", `scenarioLoading` kẹt `true`, dòng đang chọn không được giữ. "Kịch bản mới" cũng hỏng theo cùng đường.

## Chỗ sửa
- `PriceCompare.vue` (khối `<script>`): mọi `frappe.call` bọc `Promise.resolve(...)` — `callApi`, `load`, và (cho nhất quán, không đổi hành vi) `openDetail`, `generate`, `decide`. `load` nay `return` chuỗi Promise. Template, chuỗi dịch không đổi.

## Kết quả rà `.finally(` trong `normcore/public/js`
Chỉ `PriceCompare.vue` sai. `ProcedureEditor.vue`, `ProcedureCompare.vue`, `NormGrid.vue`, `nc_technical_service_list.js` đã bọc `Promise.resolve`. Không có `.always(`.

## Cách kiểm
- `pytest normcore/tests/unit/test_norm107_price_compare_behavior.py normcore/tests/unit/test_norm107_deferred_finally.py` (7 test hành vi chạy khối `<script>` thật trong Node, 1 test tĩnh chặn tái phạm).
- Trình duyệt (QA, staging): mở `/app/price-compare?run=TG-2026-018` và `/app/price-compare` không `run`: không có hộp vàng, console sạch; "Xem kịch bản", "Kịch bản mới" chạy; khi mở kịch bản TG-2026-019 dòng "Kịch bản đang mở" vẫn hiện. Đính ảnh chụp.

## Lệch nhỏ so với thiết kế
- TD mục 4.2 yêu cầu mọi `frappe.call` trong tệp có `.finally` đều bọc; vì vậy bọc thêm `openDetail`, `generate`, `decide` (cùng tệp, cùng cách sửa).

## Kiểm trình duyệt (QA, Tester iu, 2026-12-04)
Chạy trên site preview của bench riêng (mã nhánh PR, `9b56f6b`), không phải staging (staging chưa có bản sửa). Chi tiết và ảnh: `docs/features/NORM-107/acceptance.md`, `docs/features/NORM-107/evidence/`. Dữ liệu thử: site không có TG-2026-018/019, dùng TG-2026-002 (Đã tính) và kịch bản sinh từ nó. Tài khoản thử tự tạo: vai không quyền, NC Auditor, NC Finance.
