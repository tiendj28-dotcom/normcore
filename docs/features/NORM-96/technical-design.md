# NORM-96 — Kiểm luồng xác nhận khoa của phương án giá bằng tài khoản trưởng khoa (thiết kế kỹ thuật)

Nguồn: mô tả issue NORM-96 (tiếp nối YC-02 của NORM-94). Đối chiếu: `srs.md` FR-PRICE-004, FR-PRICE-005, FR-PRICE-009, FR-ACC-002, FR-ACC-003, FR-NOTI-001; `test-cases.md` TC-PRICE-04, TC-PRICE-07, TC-ACC-04, TC-CLS-44; `data-model.md` mục 4 (ma trận quyền NC Price Proposal); As-Built FEAT-030, NORM-94.

Giả định: `docs/decisions/assumptions/NORM-96.md` (ASM-NORM96-01..05). Không có công thức, DocType, trường hay API mới. Không chạm `docs/golden/`.

## 1. Phạm vi

### 1.1 Hiện trạng trên `origin/develop` (`b255cce`, đã khảo sát mã)

| Điểm | Hiện trạng | Đã có test |
| :-- | :-- | :-- |
| Đọc phiếu theo khoa | `core/permissions.has_permission` + `scope_rules/nc_price_proposal.json` (`child`: NC Price Proposal Item.department): trưởng khoa đọc được phiếu có ít nhất một dòng của khoa mình. 5 trường Link khoa ở bảng con có `ignore_user_permissions = 1` (NORM-94 YC-02). | `TestYC02UserPermission` (2 khoa) |
| Xác nhận | `api/price_proposal.apply_action(action="Xác nhận", department=None, note=None)`: `_actor_error` → `_my_departments` (khoa chưa xác nhận ∩ khoa được gán User Permission); có `department` thì phải nằm trong `_my_departments`, ngược lại `PermissionError` "Bạn không phải trưởng khoa của khoa {0} hoặc khoa này đã xác nhận". `benchmark/proposal.confirm` ghi `confirmed_by`, `confirmed_on`; đủ khoa → "Chờ phê duyệt", thông báo NC Director. | `test_TC_PRICE_04_hai_khoa_xac_nhan_lan_luot` (2 khoa, **không** truyền `department`) |
| Khoa khác | Chưa có test gọi `department=<khoa người khác>`; chưa có test trưởng khoa có dòng trong phiếu cố xác nhận hộ khoa khác. | Không |
| Ba khoa | Chưa có test phiếu 3 khoa, không kiểm trạng thái sau xác nhận thứ hai, thứ ba. | Không |
| `confirmed_on` | Ghi trong logic thuần; test tích hợp chưa kiểm giá trị. | Không |
| Vai trò khác | NC Clinician bị chặn đọc (không có dòng quyền trong `nc_price_proposal.json`); Auditor đọc, không xác nhận/từ chối; Finance đọc. | `test_YC02_quyen_vai_tro_khac` (một phần) |
| Phạm vi khoa ở DocType khác | Chỉ kiểm tĩnh cờ `ignore_user_permissions` trên trường khoa của 3 DocType cha. | `test_YC02_cha_van_hep_theo_khoa` (tĩnh) |

Kết luận: mã đã đúng theo thiết kế FEAT-030 + NORM-94; NORM-96 là việc **bổ sung test tự động bằng người dùng thật** (`frappe.set_user`) cho đúng kịch bản nghiệm thu, cộng kịch bản kiểm tay cho người vận hành. Nếu test mới đỏ do mã: Dev sửa mã tối thiểu tại `api/price_proposal.py` hoặc `core/permissions.py` (mục 3), không đổi hợp đồng API.

### 1.2 Không làm

- Không đổi luồng trạng thái, không thêm hành động, không đổi giao diện form (xem `ui-design.md`).
- Không đổi ma trận quyền `data-model.md` mục 4.
- Đăng nhập tay `tk.ngoai`, `tk.xn`, `tk.cdha` trên máy nghiệm thu: agent không có quyền vào site nghiệm thu (như NORM-94 mục 1.2). Kịch bản kiểm tay ở mục 5 để người vận hành/QA người chạy; bằng chứng của agent là test tự động.
- Không refactor `test_price_proposal.py` cũ; chỉ thêm lớp mới.

## 2. Dữ liệu test (mô phỏng phiếu PAG-2026-107)

Lớp mới `TestNORM96DeptConfirmation(ActionCase)` trong `normcore/api/test_price_proposal.py` (dùng lại `ActionCase`, `pf.make_locked_golden_run`, `make_user`, `permissions.assign_department`).

| Vai trò thật (site nghiệm thu) | Người dùng test | Vai trò | Khoa (User Permission NC Department, `apply_to_all_doctypes = 1` như tạo tay trên Desk) |
| :-- | :-- | :-- | :-- |
| tk.ngoai | `tk.ngoai.n96@normcore.test` | NC Department Head | `KHOA-N96-NGOAI` |
| tk.xn | `tk.xn.n96@normcore.test` | NC Department Head | `KHOA-N96-XN` |
| tk.cdha | `tk.cdha.n96@normcore.test` | NC Department Head | `KHOA-N96-CDHA` |
| tk khoa không có dòng | `self.head3` (đã có) | NC Department Head | `KHOA-N84-Y` |
| bs.ngoai | `bs.ngoai.n96@normcore.test` | NC Clinician | `KHOA-N96-NGOAI` |
| KTV | `ktv.xn.n96@normcore.test` | NC Clinician (ASM-NORM96-01) | `KHOA-N96-XN` |
| Kiểm soát | `self.aud` | NC Auditor | — |
| Tài chính | `self.fin` | NC Finance | — |
| Giám đốc | `self.dir` | NC Director | — |

Dựng phiếu 3 khoa (ASM-NORM96-02): tạo 3 NC Department (`make_base` của `tests/utils` hoặc `frappe.get_doc(...).insert`), đặt `head_user` của mỗi khoa = trưởng khoa tương ứng; trên lần tính vàng, đặt `department` của 2 NC Service Cost sẵn có (DV-TEST-A → NGOAI, DV-TEST-B → XN) và thêm một NC Service Cost thứ ba của lần tính đó cho dịch vụ khác (CDHA) bằng `frappe.copy_doc` từ dòng DV-TEST-B rồi đổi `technical_service`, `department` (giá giữ nguyên số vàng, không tính lại; chỉ cần dòng để `create_proposal` lấy). Nếu `create_proposal` không nhận dòng chép (lọc theo trường khác), Dev dùng cách tối thiểu khác và ghi vào implementation-log; không đổi mã sản phẩm để tiện test.

Hàm trợ giúp `_grant_all(user, dept)` đã có ở `TestYC02UserPermission`: chuyển lên `ActionCase` hoặc gọi lại; không sao chép mã thừa.

## 3. Kịch bản test (mỗi dòng = một hàm test)

Tên test mang mã TC theo CLAUDE.md mục 4. Tất cả qua `frappe.set_user(<người dùng thật>)` rồi gọi `api.apply_action`/`api.get_proposal`/`frappe.get_doc`, trả về Administrator trong `finally`.

| # | Hàm test | Bước | Mong đợi |
| :-- | :-- | :-- | :-- |
| 1 | `test_TC_PRICE_04_ba_truong_khoa_xac_nhan_khoa_minh` | Finance gửi duyệt phiếu 3 khoa. Lần lượt tk.ngoai, tk.xn, tk.cdha: `has_permission(DT, "read", doc=name)`, `frappe.get_doc(DT, name)`, `api.get_proposal(name)` (đủ 3 dòng, `my_departments == [khoa mình]`, `"Xác nhận" in actions`), rồi `apply_action(name, "Xác nhận", department=<khoa mình>, note="Đồng ý")` | Sau người 1, 2: `workflow_state == "Chờ khoa xác nhận"`; dòng xác nhận của khoa đó có `confirmed_by == <user>`, `confirmed_on` không rỗng và nằm trong [thời điểm trước gọi, `now_datetime()` sau gọi]; `note == "Đồng ý"`; dòng của khoa chưa xác nhận vẫn trống. NC Director chưa có Notification Log "chờ phê duyệt" sau người 1, 2. |
| 2 | (tiếp test 1) | Sau xác nhận thứ ba | `workflow_state == "Chờ phê duyệt"`; đủ 3 dòng có `confirmed_by` đúng 3 người khác nhau; NC Director có đúng một Notification Log tiêu đề chứa "chờ phê duyệt" cho phiếu; thông báo "chờ khoa xác nhận" của 3 trưởng khoa đã đánh dấu đọc (YC-10, `close_for_doc`). |
| 3 | `test_TC_PRICE_04_tu_choi_xac_nhan_khoa_khac` | Phiếu 3 khoa vừa gửi. tk.ngoai gọi `department="KHOA-N96-XN"`; tk.xn gọi `department="KHOA-N96-CDHA"`; tk.cdha gọi `department="KHOA-N96-NGOAI"`; head3 (khoa không có dòng) gọi không truyền `department` và có truyền `department="KHOA-N96-NGOAI"` | Mỗi lệnh: `frappe.PermissionError`. Sau tất cả: CSDL không đổi — 3 dòng xác nhận vẫn trống `confirmed_by`, `confirmed_on`; trạng thái vẫn "Chờ khoa xác nhận"; không có Version/Notification Log mới cho phiếu (đếm trước/sau). head3 `has_permission(..., "read") == False`. |
| 4 | `test_TC_PRICE_04_khong_xac_nhan_lai_hay_ghi_de` | tk.ngoai xác nhận khoa mình; tk.xn gọi `department="KHOA-N96-NGOAI"`; tk.ngoai gọi lại `department="KHOA-N96-NGOAI"` | Cả hai `PermissionError`; `confirmed_by`, `confirmed_on` của khoa Ngoại giữ nguyên giá trị lần đầu. |
| 5 | `test_NORM96_vai_tro_khac_khong_xac_nhan` | Phiếu ở "Chờ khoa xác nhận". bs.ngoai, ktv.xn: `has_permission(DT,"read",doc)`, `frappe.get_doc`, `api.get_proposal`, `frappe.get_list(DT)`. Auditor: `get_proposal`, `frappe.get_doc`, rồi `apply_action` "Xác nhận" (có/không `department`), "Từ chối"; `doc.save()` bằng Auditor. Finance: `get_proposal`, `apply_action` "Xác nhận" với `department="KHOA-N96-NGOAI"`; `has_permission(DT, "write", doc)`. Director: "Xác nhận". | bs.ngoai, ktv.xn: `has_permission` False, `get_doc`/`get_proposal` ném `PermissionError`, `get_list` không chứa phiếu. Auditor: đọc được (đủ 3 dòng); mọi hành động và `save` ném `PermissionError`. Finance: đọc được, `has_permission write` True (như cũ, không đổi ma trận), "Xác nhận" ném `PermissionError`. Director: "Xác nhận" ném `PermissionError`. |
| 6 | `test_NORM96_danh_sach_theo_khoa` | Hai phiếu: P1 3 khoa, P2 chỉ khoa Ngoại (lần tính khác hoặc phiếu thứ hai cùng lần tính — dùng cách test FEAT-030 đã dùng). `frappe.get_list(DT, pluck="name")` bằng từng trưởng khoa. | tk.ngoai thấy {P1, P2}; tk.xn, tk.cdha thấy {P1}; head3 thấy {} (so tập đủ, không `assertIn`). Bỏ qua nếu tạo hai phiếu cùng lần tính bị chặn bởi luật nghiệp vụ: khi đó chỉ một phiếu, mong đợi tk.* thấy {P1}, head3 thấy {}. |
| 7 | `test_TC_CLS_44_pham_vi_khoa_doctype_khac_khong_noi` | Với tk.ngoai có User Permission `apply_to_all_doctypes = 1` (như site nghiệm thu): tạo (bằng Administrator) một NC Norm Set và một NC Clinical Procedure nháp thuộc `KHOA-N96-XN`, một bản thuộc `KHOA-N96-NGOAI` (dùng helper sẵn có của test FEAT-001/FEAT-013 nếu có). | tk.ngoai: `has_permission(read)` True với bản khoa Ngoại, False với bản khoa XN; `has_permission(write)` False với bản khoa XN; `frappe.get_list` chỉ trả bản khoa Ngoại trong hai bản đó. Đây là bản động thay cho kiểm tĩnh `test_YC02_cha_van_hep_theo_khoa` (giữ nguyên test cũ). |
| 8 | (chạy lại, không viết mới) | Ma trận quyền "đợt 4" | `pytest normcore/tests/unit/test_permission_matrix.py` (TC-ACC-04), `run-tests --module normcore.tests.test_feat_039` (TC-CLS-44), `--module normcore.tests.test_feat_001` (TC-ACC-01..03), `--module normcore.core.test_scope_child`, `python3 scripts/check_conventions.py` — tất cả xanh, không sửa test cũ. |

Quy tắc viết test: so khớp đủ (`assertEqual` trên tập/danh sách, không `assertIn` thay cho so tập), không `skip`, không bắt ngoại lệ rỗng. Mỗi test đỏ trước khi sửa thì ghi đầu ra đỏ vào implementation-log; nếu xanh ngay (mã đã đúng) ghi "xanh trước khi sửa — hành vi đã đúng".

## 4. Khi test đỏ — chỗ sửa cho phép

| Triệu chứng | Chỗ sửa | Ràng buộc |
| :-- | :-- | :-- |
| Trưởng khoa không mở được phiếu 3 khoa (`get_doc` ném lỗi User Permission) | Trường Link khoa còn sót `ignore_user_permissions` ở bảng con của NC Price Proposal | Chỉ bảng con; không đặt cờ cho trường khoa của DocType cha (ASM-NORM94-05) |
| Xác nhận được khoa khác | `api/price_proposal.py::apply_action` nhánh `ACT_CONFIRM` / `_my_departments` | Thông báo lỗi giữ nguyên chuỗi đã có |
| `confirmed_on` trống | `benchmark/proposal.py::confirm` hoặc vòng gán trong `apply_action` | Có test đơn vị trong `tests/unit` |
| Director không nhận thông báo / nhận sớm | `apply_action` nhánh `done` | — |
| Phạm vi khoa ở DocType khác bị nới | `core/permissions.py` | Không đổi cho NC Price Proposal |

Mọi thay đổi mã ghi lý do trong implementation-log và As-Built.

## 5. Kịch bản kiểm tay (người vận hành/QA người, site nghiệm thu)

Dữ liệu: PAG-2026-107 ở "Chờ khoa xác nhận", có dòng của Ngoại, Xét nghiệm, CĐHA.

1. Đăng nhập tk.ngoai → mở `/app/nc-price-proposal/PAG-2026-107` (Frappe v15; v16 là `/desk/...`) → bảng "Xác nhận của khoa" hiện 3 khoa, khoa Ngoại "Chờ xác nhận" → nút "Xác nhận" → hộp thoại chỉ có ô của khoa Ngoại → xác nhận. Mong đợi: dòng Ngoại "Đã xác nhận", người, thời điểm; trạng thái vẫn "Chờ khoa xác nhận".
2. Tại tk.ngoai, mở Console trình duyệt: `frappe.call("normcore.api.price_proposal.apply_action", {proposal: "PAG-2026-107", action: "Xác nhận", department: "<mã khoa XN>"})`. Mong đợi: lỗi "Bạn không phải trưởng khoa của khoa … hoặc khoa này đã xác nhận".
3. Lặp bước 1–2 với tk.xn (thử khoa CĐHA), rồi tk.cdha (thử khoa Ngoại). Sau tk.cdha: trạng thái "Chờ phê duyệt"; đăng nhập Giám đốc thấy thông báo "PAG-2026-107: chờ phê duyệt".
4. bs.ngoai và một KTV: mở cùng đường dẫn → trang "Không đủ quyền"; danh sách NC Price Proposal không có phiếu.
5. Kiểm soát: mở được, không có nút hành động. Tài chính: mở được, sửa được như trước.
6. Chạy lại Permission Inspector như đợt 4 cho NC Norm Set, NC Clinical Procedure, NC Equipment với tk.ngoai: chỉ khoa Ngoại.

## 6. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR |
| :-: | :-- | :-- | :-- |
| 1 | Mỗi trưởng khoa (3 người) xác nhận được khoa mình qua `apply_action(..., department=<khoa mình>)`; ghi `confirmed_by`, `confirmed_on`, `note` — test 1 | TC-PRICE-04 | FR-PRICE-004, FR-PRICE-005 |
| 2 | Sau xác nhận 1, 2: vẫn "Chờ khoa xác nhận", Director chưa có thông báo; sau xác nhận 3: "Chờ phê duyệt", Director có đúng một thông báo — test 1–2 | TC-PRICE-04 | FR-PRICE-005, FR-NOTI-001 |
| 3 | Xác nhận khoa khác (có/không `department`, kể cả khoa không có dòng) bị `PermissionError`, CSDL không đổi — test 3, 4 | TC-PRICE-04 | FR-ACC-003 |
| 4 | Bác sĩ/KTV không mở được phiếu (đọc, get_doc, get_proposal, danh sách) — test 5 | TC-CLS-44 | FR-ACC-002, FR-ACC-003 |
| 5 | Kiểm soát chỉ đọc: đọc được, mọi hành động và lưu bị từ chối — test 5 | TC-CLS-44 | FR-ACC-002 |
| 6 | Tài chính đọc/ghi như cũ, không xác nhận được; Director không xác nhận được — test 5 | TC-ACC-04 | FR-ACC-002 |
| 7 | Danh sách phiếu của trưởng khoa đúng theo khoa — test 6 | TC-PRICE-04 | FR-ACC-003 |
| 8 | Phạm vi khoa ở NC Norm Set, NC Clinical Procedure không bị nới khi User Permission áp mọi DocType — test 7 | TC-CLS-44 | FR-ACC-003 |
| 9 | Ma trận quyền (TC-ACC-04, TC-CLS-44, TC-ACC-01..03, scope child, check_conventions) xanh, không sửa test cũ — mục 3 dòng 8 | TC-ACC-04, TC-CLS-44 | FR-ACC-002 |
| 10 | Toàn bộ `run-tests --app normcore`, pytest, golden, `build_rtm.py` xanh | — | — |

## 7. Rủi ro

- Dựng dòng thứ ba trên lần tính đã khóa có thể vướng khóa nội dung (`check_content_lock` của NC Costing Run/NC Service Cost, NORM-94 YC-03): dùng `frappe.db` hoặc `ignore_permissions`/`flags` chỉ trong setUp của test, ghi rõ; hoặc tạo dòng trước khi khóa nếu helper cho phép.
- Thứ tự `department_confirmations` sắp theo mã khoa (`logic.departments`): test không giả định vị trí, tra theo `department`.
- Notification Log của các test khác trong cùng giao dịch: lọc theo `document_name`.
