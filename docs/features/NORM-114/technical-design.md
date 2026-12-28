# NORM-114 — Giao diện Normcore theo vai trò, bề mặt `/nc` (thiết kế kỹ thuật)

Nguồn: issue NORM-114 (chủ dự án, 28/12/2026): "thiết kế giao diện normcore này, không ghi đè vào các chức năng hiện tại. Có thể tạo 1 site mới hoàn toàn". Bản mẫu đính kèm lưu ở `docs/features/NORM-114/ban-mau-giao-dien-theo-vai-tro.html` (mở bằng trình duyệt; dữ liệu là dữ liệu mẫu). Đối chiếu: ADR-010, ADR-016, `design.md` bản 1.2, `ux-foundations.md` (41 SCR-DSK), `data-model.md` mục 4 (quyền), mục 5 (luồng trạng thái), NFR-USE-001, NFR-USE-004, NFR-LOC-001, FR-ACC-001..008.

Sửa thiết kế: AMD-NORM114-01 (thêm bề mặt thứ hai `/nc`). Giả định: `docs/decisions/assumptions/NORM-114.md` (ASM-NORM114-01..09). Không DocType mới, không đổi data-model, quyền, workflow, công thức, `docs/golden/`. Không có FR/TC mới; NORM-114 là lớp trình bày trên các FR đã làm.

## 1. Hiện trạng (khảo sát `origin/develop` `ed7b1d9`)

- Giao diện duy nhất là Desk `/app`: form, list chuẩn, bốn trang Vue (`procedure-editor`, `norm-grid`, `price-compare`, `sensitivity`), cùng `procedure_hub`, `review_queue`, `import_excel`. Lớp UX 1.2 nạp qua `app_include_css/js` (`normcore.css`, `nc_chain_bar.js`, `nc_ui.js`…).
- Chưa có thư mục `normcore/www/`; `web_include_*`, `home_page`, `role_home_page` đang tắt trong `hooks.py`.
- API whitelisted đủ cho hầu hết thao tác của bản mẫu (32 module `normcore/api/*.py`; danh sách theo màn hình ở `ui-design.md` mục 4). Báo cáo Script Report sẵn có: `nc_missing_data`, `nc_reconciliation`, `nc_physical_reconciliation`, `nc_costing_run_comparison`, `nc_compliance_expiry`, `nc_time_study_result`.
- 10 vai trò NC trong `normcore/fixtures/role.json`.

## 2. Thiết kế

### 2.1 Bề mặt `/nc` (AMD-NORM114-01, ASM-NORM114-01)

| Thành phần | Tệp (mới) | Việc |
| :-- | :-- | :-- |
| Trang web | `normcore/www/nc.html`, `normcore/www/nc.py` | `get_context`: khách (`Guest`) → `frappe.local.flags.redirect_location = "/login?redirect-to=/nc"` và `raise frappe.Redirect`; `context.no_cache = 1`; `context.boot = nc_portal.get_boot()` + `csrf_token` + `messages` (ASM-NORM114-05). HTML độc lập (không kế thừa `templates/web.html`, không có thanh của website), chỉ `<div id="nc-app">`, nạp `{{ include_style('nc_app.bundle.css') }}`, `{{ include_script('nc_app.bundle.js') }}`. `<html lang="vi">`. |
| Ứng dụng | `normcore/public/js/nc_app/nc_app.bundle.js` + thư mục con | Vue 3 (cùng bản Vue Frappe v15 dùng cho `norm_grid.bundle.js`), điều hướng hash `#<mã màn hình>` như bản mẫu (`bs.viec`, `tc.tg.kq`…; `#chon` chọn vai; `#ban-do` bản đồ nghiệp vụ). Mã màn hình là khóa ổn định; tham số thêm sau dấu `/` (`#bs.soan/<procedure>`). |
| CSS | `normcore/public/js/nc_app/nc_app.bundle.css` | Lấy từ khối `<style>` thứ hai của bản mẫu (biến `--bar`, `--pri`, `--acc`…, lớp `.top .band .cols .card .b .q .seg .tag .t .kv .tk .act`…). Mọi bộ chọn đặt dưới `#nc-app` hoặc `body.nc` để không lọt ra nơi khác dù bị nạp nhầm. `@font-face` trỏ `/assets/normcore/fonts/be-vietnam-pro/*` (ASM-NORM114-06). |
| Gọi API | `nc_app/api.js` | `call(method, args)` = `fetch('/api/method/' + method, POST, header X-Frappe-CSRF-Token, JSON)`; trả `message`; lỗi `exc_type` `PermissionError` → trạng thái "Không có quyền"; lỗi khác → thông báo `_server_messages` đã dịch. `getList`, `getDoc`, `save`, `setValue`, `runReport` bọc `frappe.client.get_list/get/save/set_value`, `frappe.desk.query_report.run`. Không gọi `frappe.db` hay REST `/api/resource` ghi. |
| Định dạng | `nc_app/format.js` | Số `1.234.567`, tiền `405.000 đ` (không phần lẻ), phần trăm `86,0%`, ngày `dd/mm/yyyy` (NFR-LOC-001); viết lại `n0 n2 dg pc` của bản mẫu. Chỉ định dạng, không tính toán giá. |
| Dịch | `nc_app/i18n.js`, `normcore/translations/vi.d/NORM-114.csv` | `__()` tra `window.nc_boot.messages` (ASM-NORM114-05). |
| Khởi động | `normcore/api/nc_portal.py` | Chỉ đọc, mục 2.2. |

Không sửa: `hooks.py`, `normcore.css`, mọi `.js` Desk, bốn trang Vue, DocType, fixtures, patches. Đường dẫn `/app` không đổi. Trên Desk **không** thêm lối vào `/nc` (để không đụng Desk); người dùng vào bằng địa chỉ `/nc`. Trong `/nc` có liên kết "Mở Desk" (`/app`) ở menu người dùng.

### 2.2 API mới `normcore/api/nc_portal.py`

| Hàm | Tham số | Kết quả | Kiểm quyền, lỗi |
| :-- | :-- | :-- | :-- |
| `get_boot()` `@frappe.whitelist()` | — | `{"user", "full_name", "roles": [...NC roles đang giữ], "personas": [{"key","label","home","nav":[[screen,label],...]}], "departments": [...], "read_only": bool, "is_admin": bool}` | Khách → `frappe.PermissionError("Bạn cần đăng nhập")`. `departments` = `core.permissions.readable_departments("NC Clinical Procedure")` (None → `[]` nghĩa là không hẹp). `read_only` = người chỉ giữ NC Auditor trong các vai NC. |
| `PERSONAS` (hằng) | — | Bảng mục 2.3 | Logic thuần, test pytest không cần site. |
| `personas_for(roles, is_admin)` | list vai | list persona | Hàm thuần: persona mở khi giao `roles` ∩ `required` ≠ ∅; `is_admin` (Administrator, System Manager) → cả 12 (ASM-NORM114-03). |

Không hàm nào ghi dữ liệu. Không gọi lại logic nghiệp vụ.

### 2.3 Vai trên `/nc` ↔ vai trò NC (ASM-NORM114-02)

| Khóa | Vai trên `/nc` | Vai trò NC mở vai này | Màn hình đầu | Menu (thứ tự như bản mẫu `VAI`) |
| :-- | :-- | :-- | :-- | :-- |
| `bs` | Bác sĩ soạn | NC Clinician, NC Department Head | `bs.viec` | Dịch vụ của khoa, Soạn mới, Trình soạn, Quy trình, Định mức |
| `dd` | Điều dưỡng trưởng | NC Clinician, NC Department Head, NC Consultant | `dd.phieu` | Phiếu bấm giờ, Kết quả bấm giờ |
| `tk` | Trưởng khoa | NC Department Head | `tk.duyet` | Cần quyết định, Xác nhận định mức, Rà soát, So sánh phiên bản, Giải trình giá |
| `xn` | Kỹ thuật viên trưởng | NC Clinician, NC Department Head | `xn.ht` | Hệ thống xét nghiệm, Kế hoạch chất lượng, Ngoại kiểm, Định mức một kết quả |
| `hd` | Thư ký hội đồng | NC Council Member | `hd.td` | Thẩm định |
| `gd` | Giám đốc | NC Director | `gd.qd` | Cần quyết định, Toàn viện, Quy trình đã ban hành |
| `tc` | Tài chính kế toán | NC Finance | `tc.nay` | Hôm nay, Đầu vào, Khóa định mức, Tính giá, Đối soát, So sánh và giá |
| `nl` | Quản lý nguồn lực | NC Resource Manager | `nl.mh` | Mặt hàng và đơn giá, Thiết bị và phòng, Hồ sơ tuân thủ |
| `vb` | Quản lý văn bản | NC Document Controller | `vb.tv` | Thư viện văn bản, Danh mục kỹ thuật, Ánh xạ hướng dẫn |
| `qt` | Quản trị | NC Admin | `qt.vt` | Vai trò và quyền, Khoa và người dùng, Nhập từ Excel, Mẫu định mức, AI và mẫu lệnh, Tham số vận hành |
| `ks` | Kiểm soát nội bộ | NC Auditor | `ks.nk` | Nhật ký, Truy vết một con số |
| `tv` | Tư vấn triển khai | NC Consultant | `tv.bg` | Kết quả bấm giờ, Giá tham chiếu, Dữ liệu còn thiếu |

Menu là cách trình bày; một màn hình mở bằng hash trực tiếp vẫn chạy và chỉ hiện dữ liệu server cho phép. Nút ghi chỉ hiện khi API đọc trả quyền tương ứng (`frappe.has_permission` qua `getDoc` → `__onload`/`docinfo.permissions`, hoặc trường quyền API đã trả như `can_edit`, `actions`); với NC Auditor (`read_only`) không hiện nút ghi nào.

### 2.4 Quy tắc chung của mọi màn hình

1. **Chỉ trình bày.** Mọi con số (giá thành, giá đề xuất, chênh lệch, k, phút, chi phí) lấy nguyên từ API; client chỉ định dạng. Bản mẫu có tính tạm (`r2`, `GLU_A_TONG`…) để minh họa; Dev **không** chép các phép tính đó (CLAUDE.md mục 3 luật 2).
2. **Một nút chính mỗi màn hình** (thanh `.act` cuối màn hình như bản mẫu), các hành động khác là nút viền.
3. **Hành động theo luồng trạng thái** gọi đúng API luồng: quy trình `procedure_workflow.apply_action`, định mức `norm.confirm_set / lock_set / return_set`, phương án giá `price_proposal.apply_action`. Lý do bắt buộc (Từ chối, Trả lại, Thu hồi) hỏi trong hộp thoại trước khi gọi.
4. **Thiếu API** (ASM-NORM114-04): đọc bằng `frappe.client.get_list/get`; ghi bằng `frappe.client.save/set_value` chỉ ở các DocType ghi trong `ui-design.md` mục 4 cột "Đường ghi"; còn lại nút "Mở trên Desk" (`/app/<doctype-slug>/<name>` hoặc trang Desk), mở tab mới.
5. **Liên kết chéo vai**: bản mẫu dẫn từ vai này sang màn hình vai khác (ví dụ Giải trình giá của Trưởng khoa dùng chung khung `tc.tg.gt`). Dùng chung một thành phần Vue với tham số vai, không chép mã.
6. **Bản đồ nghiệp vụ** `#ban-do`: bảng `BANDO` của bản mẫu (41 SCR-DSK → màn hình `/nc`) là dữ liệu tĩnh trong `nc_app/screens.js`, cùng bảng `ui-design.md` mục 4.

### 2.5 Cấu trúc mã client

```
normcore/public/js/nc_app/
  nc_app.bundle.js      # createApp, router hash, nạp boot
  nc_app.bundle.css
  api.js  format.js  i18n.js  screens.js (MAN, BANDO, PERSONAS menu)
  components/  NcTopBar.vue NcBand.vue NcCard.vue NcActionBar.vue NcQueue.vue
               NcSeg.vue NcTable.vue NcTag.vue NcChain.vue NcKv.vue NcTrace.vue
               NcPriceAxis.vue NcGrid.vue NcDialog.vue NcToast.vue NcState.vue
  views/        NcRolePicker.vue NcBusinessMap.vue
                clinical/ (bs, dd, tk)  lab/ (xn)  approval/ (hd, gd)
                finance/ (tc)  resource/ (nl)  library/ (vb)  admin/ (qt)  audit/ (ks, tv)
```

`NcState.vue` vẽ thống nhất 5 trạng thái: đang tải, rỗng, lỗi, không có quyền, chỉ đọc.

## 3. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | Mã liên quan |
| :-: | :-- | :-- |
| 1 | `GET /nc` khi chưa đăng nhập → chuyển hướng `/login?redirect-to=/nc` (302/redirect); đã đăng nhập → 200, có `<div id="nc-app">` và `nc_app.bundle.js` | AMD-NORM114-01 |
| 2 | `nc_portal.personas_for`: NC Clinician → `bs, dd, xn`; NC Department Head → `bs, dd, tk, xn`; NC Finance → `tc`; NC Auditor → `ks`; NC Consultant → `dd, tv`; Administrator → 12 vai; không vai NC → `[]` (pytest thuần) | ASM-NORM114-02, -03, FR-ACC-001 |
| 3 | `get_boot` của Guest → `PermissionError`; của người chỉ giữ NC Auditor → `read_only = True` | FR-ACC-007 |
| 4 | **Không ghi đè**: `hooks.py`, `normcore/public/css/normcore.css`, `normcore/public/js/*.js` (Desk), `normcore/public/js/{norm_grid,procedure_editor,price_compare,sensitivity,procedure_hub}/`, mọi `*/doctype/*`, `fixtures/`, `patches.txt` giống hệt `origin/develop` tại gốc nhánh. Kiểm một lần bằng `git diff --name-only origin/develop...HEAD` so danh sách được phép ở `tasks.md` T13, ghi vào implementation-log; không làm thành test thường trực (ASM-NORM114-13) | AMD-NORM114-01 |
| 5 | `nc_app.bundle.css` không nằm trong `hooks.app_include_css` / `web_include_css`; mọi bộ chọn của tệp bắt đầu bằng `#nc-app` hoặc `body.nc` (hoặc là `@font-face`/`@media` bọc bộ chọn đó) | AMD-NORM114-01 |
| 6 | Toàn bộ test cũ của app vẫn xanh (không sửa test cũ) | CLAUDE.md mục 3 |
| 7 | Mỗi màn hình trong `ui-design.md` mục 4 mở được bằng `#<mã>` với người giữ vai tương ứng trên site demo, gọi đúng API cột "API đọc", hiện đúng 5 trạng thái của `NcState` | NFR-USE-001 |
| 8 | Với NC Auditor, không màn hình nào hiện nút ghi; gọi thẳng API ghi từ `/nc` bị server từ chối như trên Desk | FR-ACC-007 |
| 9 | 1366 × 768: không cuộn ngang ở khung chính (bảng rộng cuộn trong `.tw`); thao tác được hoàn toàn bằng bàn phím, có `:focus-visible`; tương phản chữ ≥ 4,5:1 với bảng màu mục 2 `ui-design.md` | NFR-USE-004 |
| 10 | Mọi nhãn tiếng Việt; số, tiền, ngày theo NFR-LOC-001 (`1.234.567`, `405.000 đ`, `28/12/2026`) — test đơn vị cho `format.js` qua bản Python tương đương không cần; kiểm bằng test Node nếu repo có, nếu không thì kiểm tay ghi vào implementation-log | NFR-USE-001, NFR-LOC-001 |
| 11 | Không con số tiền nào tính ở client: `grep` thư mục `nc_app/` không có hằng giá, `GIO`, `TIEN_MAY`, `K_A`, `GLU_A` của bản mẫu | CLAUDE.md mục 3 luật 2, ASM-NORM114-07 |

## 4. Rủi ro

- **Khối lượng lớn** (61 màn hình). Giảm: chia task theo nhóm vai (T04–T12), mỗi task một commit chạy được; màn hình nào chưa xong vẫn hiện `NcState` "Đang hoàn thiện — Mở trên Desk" thay vì lỗi (không tính là xong khi nghiệm thu tiêu chí 7).
- **Hai bề mặt lệch nhau** khi API đổi sau này: `/nc` chỉ gọi API, nên test API hiện có vẫn canh nghiệp vụ; thêm một test site gọi `get_boot` và từng API đọc chính của mục 4 với dữ liệu demo để phát hiện đổi chữ ký.
- **Bản Vue**: dùng đúng `import { createApp } from "vue"` như `norm_grid.bundle.js` để esbuild của Frappe gom chung; không thêm phụ thuộc npm mới (`package.json` không đổi).
- **CSRF trên trang web**: lấy `csrf_token` từ `context` của `nc.py` (`frappe.sessions.get_csrf_token()`), không tắt kiểm CSRF.
