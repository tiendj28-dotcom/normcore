# Nghiệm thu NORM-114 — Giao diện Normcore theo vai trò (`/nc`)

Người kiểm: QA (Multica, Tester iu). Commit đã kiểm: `b24cf51` (HEAD của PR #122). Verdict: **accepted**.

## Minh bạch về độc lập
Tôi (QA) đã viết `normcore/tests/ui_seed.py` (dữ liệu thử cho site `normcore-ui.test`) theo yêu cầu của Lead trong lúc Dev dựng màn. Tệp đó là công cụ dữ liệu, không phải mã sản phẩm; Reviewer đã soát độc lập và BA quyết giữ trong PR (ASM-NORM114-15). Toàn bộ mã giao diện (`normcore/www/nc.*`, `public/js/nc_app/**`, `api/nc_portal.py`, `core/nc_personas.py`) do Dev viết, tôi không sửa dòng nào. Tôi không sửa mã sản phẩm hay test nào.

## Lệnh đã chạy và kết quả
| Kiểm | Lệnh | Kết quả |
| :-- | :-- | :-- |
| Golden | `python3 docs/golden/golden_engine.py`, `golden_cls.py` | rc 0 |
| RTM | `python3 docs/tools/build_rtm.py docs` | `VAN DE: 0`; cây làm việc không đổi |
| Quy ước | `python3 scripts/check_conventions.py` (sau `scripts/build_generated.py`) | rc 0 |
| Lint | `ruff check normcore scripts`, `ruff format --check normcore scripts` | sạch |
| Unit và golden | `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark --cov-fail-under=90` | 1463 passed, độ phủ 97,65% |
| Site sạch | tạo `normcore-verify.test`, chạy `run-tests` cho `test_norm114_portal` (6), `test_norm114_seed_guard` (2), `test_setup` (3), `test_permissions` (3), `test_skeleton` (2), rồi xóa site | tất cả OK |
| CI của PR | `gh pr checks 122` cho `b24cf51` | cả hai job pass; job "Test trên site Frappe v15" 15 phút 44 giây, chạy cả bộ `run-tests --app normcore` |
| Phạm vi diff | `git diff --name-only origin/develop...HEAD` | 62 tệp, đều thuộc danh sách T13; không đụng `hooks.py`, `normcore.css`, `.js` Desk, DocType, fixtures, patches |
| Tài liệu chỉ đọc | cùng lệnh, giới hạn `srs, test-cases, use-cases, implementation-plan, golden, tools, CLAUDE.md, .claude, .autopilot, .github` | 0 tệp đổi |
| Soát diff test | `git diff --name-status` | chỉ thêm 5 tệp test (`test_norm114_*`, `ui_seed.py`); không xóa, không sửa, không `skip`/`xfail` |

## Giới hạn của lần kiểm (nói thẳng)
- **Bộ test đầy đủ trên site sạch không chạy hết được ở bench dev.** Lần chạy đầy đủ chậm khoảng 6 test mỗi phút (nhiều test 7 đến 14 giây), ước tính hơn 5 giờ, vượt giới hạn 2 giờ của một lệnh nền; lần chạy đầu bị dừng sau khoảng 370 test, không có test đỏ (log `evidence` cục bộ, không đưa vào PR). Thay thế bằng CI run `52357085171` cùng commit (xanh cả hai job) cộng bộ con chạy thật trên site sạch ở bảng trên. Đây là chênh lệch so với `normcore-verify` bước 2; Lead nên biết khi duyệt.
- Không chạy: nạp tệp Excel thật, đo tương phản màu trong trình duyệt (Dev cũng ghi chưa đo), `qt.vt` chỉ hiện vai của người dùng.
- Không kiểm lại độc lập từng thao tác ghi của Dev ở 61 màn; kiểm các thao tác bên dưới.

## Tiêu chí technical-design mục 3
| # | Tiêu chí | Bằng chứng | Kết quả |
| :-: | :-- | :-- | :-: |
| 1 | `/nc` khách → `/login?redirect-to=/nc`; đã đăng nhập → 200 | `curl` khách: 301 tới `/login?redirect-to=/nc`; Playwright đăng nhập mở được, có `#nc-app`; `test_norm114_portal` OK | đạt |
| 2 | `personas_for` theo vai | `test_norm114_personas.py` trong 1463 pytest passed | đạt |
| 3 | `get_boot`: Guest → PermissionError; Auditor → `read_only` | `test_norm114_portal` (6) OK trên site sạch | đạt |
| 4 | Không ghi đè | diff 62 tệp đều thuộc danh sách được phép | đạt |
| 5 | CSS không vào `app_include_css`; bộ chọn dưới `#nc-app`/`body.nc` | `test_norm114_no_override.py` trong pytest passed | đạt |
| 6 | Test cũ vẫn xanh | CI run 52357085171 xanh; diff chỉ thêm test | đạt (CI) |
| 7 | Mỗi màn mở được, đủ 5 trạng thái | Dev quét 60/60 mã; tôi mở 14 màn bằng NC Auditor, không lỗi JS | đạt (mẫu) |
| 8 | NC Auditor không nút ghi; API ghi bị server từ chối | 14 màn: 0 nút ghi, 0 thanh `.act`; 5 API ghi (`norm.lock_set`, `price_proposal.apply_action`, `costing.start_costing`, `procedure_workflow.apply_action`, `frappe.client.set_value`) trả **403 PermissionError** | đạt |
| 9 | 1366×768 không cuộn ngang, có focus | chụp màn hình ở 1366×768 (xem `evidence/`); Dev ghi Tab và viền tiêu điểm | đạt (tương phản chưa đo) |
| 10 | Nhãn tiếng Việt, định dạng số tiền ngày | ảnh chụp: "01/02/2027", nhãn tiếng Việt; `check_conventions` rc 0 | đạt |
| 11 | Không tính tiền ở client | `test_norm114_no_override` (d) OK; Reviewer soát `DdSheet.vue:74` chỉ đổi giây sang phút | đạt |

## Kiểm như người dùng (Playwright, 1366×768, `normcore-ui.test`, build `nc_app.bundle.NVNZPWGI`)
- **Không có vai (`ui.norole`):** `/nc` mở màn chọn vai, hiện "Tài khoản này chưa có vai trò Normcore nào. Liên hệ Quản trị." Vào thẳng `#tc.tg.kq`, `#tc.gia.pa`, `#bs.dm`, `#gd.pa`: cả bốn hiện "Bạn không có quyền xem phần này", không nút nào. Gọi `norm.lock_set`, `price_proposal.apply_action`, `costing.start_costing`: **403**. Ảnh: `evidence/qa-norole-chon.png`.
- **NC Auditor (`ui.auditor`):** mở `/nc` tự vào `#ks.nk`. Quét `ks.nk, tc.tg.kq, tc.gia.pa, tc.kh, bs.dm, tk.pa, gd.pa, gd.ds, hd.td, dd.phieu, bs.soan, xn.cl, qt.vt, tv.bg`: tất cả hiện "Chỉ đọc" hoặc nội dung đọc, không nút ghi, không lỗi JS. Ảnh: `evidence/qa-auditor-tc.gia.pa.png`.
- **Số liệu so với golden:** các phương án giá trong ảnh dựng từ lần tính khóa `TG-2026-003`; số do server trả (DV-TEST-A 302.100 đ, DV-TEST-B 92.600 đ khớp `golden_engine`), test `test_price_proposal` trong CI xanh.

## Lưu ý còn mở (không chặn)
- `PriceProposal.vue:108` ghi `apply_from` bằng `frappe.client.set_value`; bảng "Đường ghi" của `tc.gia.pa` ở `ui-design.md` chưa có (Reviewer đã ghi); server vẫn kiểm quyền (403 ở trên).
- Dữ liệu thử `normcore-ui.test` và hàm `ui_seed.py` có `_guard()` chặn site không phải `.test`.
