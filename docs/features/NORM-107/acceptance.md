# Nghiệm thu NORM-107 — Bàn so sánh giá báo "Không mở được" (ISSUE-13, NEW-01)

Người kiểm: QA (Multica, Tester iu). Mã kiểm: `9b56f6b` (nhánh `feat/NORM-107-price-compare-finally`, PR #111). Mã sản phẩm không bị QA sửa.

## Kiểm tự động (QA tự chạy lại)
| Mục | Lệnh | Kết quả | Đạt |
| :-- | :-- | :-- | :-- |
| Unit + golden + độ phủ | `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark` | 1376 passed, độ phủ 98% | Đạt |
| Test NORM-107 | `pytest test_norm107_price_compare_behavior.py test_norm107_deferred_finally.py` | 8 passed (Reviewer: đặt lại bản develop thì 6 failed) | Đạt |
| Golden | `golden_engine.py`, `golden_cls.py` | chạy OK | Đạt |
| Quy ước, RTM | `check_conventions.py`; `build_rtm.py docs` | rc=0; VAN DE 0 | Đạt |
| Diff test | `git diff origin/develop...HEAD -- normcore/tests` | chỉ thêm 3 tệp, không xóa/skip/nới | Đạt |
| Tài liệu chỉ đọc, golden | diff so với develop | không đổi | Đạt |
| Phạm vi mã | diff | chỉ `PriceCompare.vue` (bọc `Promise.resolve`) | Đạt |
| CI PR #111 | `gh pr checks 111` | 2 job pass | Đạt |
| `bench run-tests` site sạch | không chạy lại: một lần mất ~42 phút, vượt giới hạn 10 phút một lệnh | dựa vào CI xanh (job "Test trên site Frappe v15") | Giới hạn |

## Kiểm trình duyệt (Playwright, tiêu chí 9)
Site: preview chạy mã nhánh PR (`multica env start preview`, cổng cục bộ). Không dùng Administrator. Console: bỏ qua lỗi socket.io 404 (preview không có máy chủ realtime, không liên quan); không có lỗi JS (`pageerror`) nào.

| Bước | Vai | Kết quả | Ảnh | Đạt |
| :-- | :-- | :-- | :-- | :-- |
| Mở `/app/price-compare?run=TG-2026-002` (có kịch bản mở) | NC Auditor | Không có hộp "Không mở được Bàn so sánh giá."; dòng "Kịch bản đang mở TG-2026-004 …" hiện; bảng so sánh hiện | `evidence/nc107-01-auditor-run002.png` | Đạt |
| Bấm "Xem kịch bản" | NC Auditor | Bảng "Giá kịch bản" hiện; không cảnh báo; không pageerror | `evidence/nc107-02-xem-kich-ban.png` | Đạt |
| Mở `/app/price-compare` không `run` | NC Finance | Không có hộp cảnh báo; không pageerror | `evidence/nc107-03-finance-no-run.png` | Đạt |
| Mở lại run có kịch bản mở | NC Finance | Dòng "Kịch bản đang mở" hiện; có nút "Xem kịch bản", "Kịch bản mới" | `evidence/nc107-04-finance-run002.png` | Đạt |
| Bấm "Kịch bản mới" → "Có" | NC Finance | Hộp xác nhận hiện; tạo TG-2026-005; dòng "Kịch bản đang mở TG-2026-005" hiện; không cảnh báo | `evidence/nc107-05-kich-ban-moi.png`, `evidence/nc107-06-sau-kich-ban-moi.png` | Đạt |
| Mở trang | Vai không quyền | 403 "Không được phép" (quyền giữ nguyên) | `evidence/nc107-07-noperm.png` | Đạt |

Lệch dữ liệu thử: site preview không có TG-2026-018/019; dùng TG-2026-002 (Đã tính) và kịch bản sinh từ nó (TG-2026-004, TG-2026-005) thay cho 018/019. Hành vi kiểm là cùng một.

## Ghi chú
- `tasks.md` T03/T04 và `implementation-log.md` (dòng T03) đã chỉnh theo ghi chú của Reviewer.
- Không có công thức giá hay golden trong phạm vi.

**Verdict: accepted.**
