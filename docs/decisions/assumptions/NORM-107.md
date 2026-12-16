# Giả định của NORM-107 (ISSUE-13: Bàn so sánh giá luôn báo "Không mở được Bàn so sánh giá")

Tệp theo quy ước ASM-NORM32-02. Quyết định BA theo yêu cầu của Lead trên NORM-107 (04/12/2026), tra CLAUDE.md mục 2, mục 6 (phương án đơn giản nhất, đảo ngược được).

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM107-01 | — | FEAT-028, FEAT-029, NORM-27 | Sửa bằng cách bọc `Promise.resolve(frappe.call(...))` ở `callApi` (cách 1 của issue), giống tiền lệ NORM-27 ở `ProcedureEditor.vue`; không bỏ `.finally`. Test "trang tải không lỗi console" là test hành vi chạy khối `<script>` thật trong Node với `frappe.call` giả lập kiểu jQuery Deferred (như `test_procedure_editor_behavior.py`), không thêm khung Playwright mới; kiểm trình duyệt do QA làm trên staging. | `public/js/price_compare/PriceCompare.vue::callApi`; `tests/unit/js/price_compare_harness.js` | Quyết định BA |
| ASM-NORM107-02 | — | FEAT-028 | `load(run)` cũng bọc `Promise.resolve` và trả về chuỗi Promise để test chờ được; logic bên trong không đổi. | `PriceCompare.vue::load` | Quyết định BA |
| ASM-NORM107-03 | — | FEAT-029 | Lỗi khi tải kịch bản đang mở (`get_open_scenario`) giữ hành vi cũ: `scenario = null`, không hiện hộp lỗi của trang. | `PriceCompare.vue::loadScenario` | Quyết định BA |
