# NORM-105 — YC-07 + H-07: kiểm các phần chưa test được (thiết kế kỹ thuật)

Nguồn: NORM-105 (ISSUE-12 [Thấp] của biên bản nghiệm thu). Hai hạng mục đã sửa mã ở NORM-94 (`docs/features/NORM-94/technical-design.md` mục 2.6, 2.10; `docs/as-built/NORM-94.md`), nhưng biên bản chưa kiểm được trên site. Đối chiếu: FR-PRICE-003, FR-ACC-007, FR-AUD-004, TC-CLS-44, TC-ACC-04, ASM-NORM94-04, AMD-NORM94-01, ASM-019-04, ASM-007-09.

Giả định: `docs/decisions/assumptions/NORM-105.md` (ASM-NORM105-01..04). Không có AMD, CF, DEF mới. Không chạm `docs/golden/`, không có công thức, không đổi DocType.

## 1. Hiện trạng (khảo sát mã trên `origin/develop` `910dd4f`)

### 1.1 YC-07 — Phê duyệt dòng dưới giá thành qua API

| Điểm | Mã | Kết luận |
| :-- | :-- | :-- |
| Tham số | `api/price_proposal.py::apply_action(..., acknowledged=None, ..., acknowledged_rows=None)`; `_ack_names` hợp hai danh sách, nhận tên dòng hoặc mã dịch vụ | Đúng NORM-94 2.6 |
| Kiểm phía máy chủ | `benchmark/proposal.py::approve_errors`: dòng `below_cost` chưa xác nhận → "Dòng {mã} · {tên dịch vụ}: giá đề xuất {x} thấp hơn giá thành toàn bộ {y}, Giám đốc cần xác nhận riêng dòng này" (số kiểu Việt) | Đúng |
| Hộp thoại | `nc_price_proposal.js:122` gọi `apply_action` với `acknowledged: JSON.stringify(acked)` (As-Built NORM-94: giữ tên cũ vì `test_feat_030_ui.py:71` khóa chuỗi này) | Cùng một API; không có logic riêng ở client |
| Test đã có | `api/test_price_proposal.py::TestYC07Acknowledged` — 4 test, phiếu chỉ có **một** dòng dưới giá thành | Chưa có ca nhiều dòng dưới giá thành như PAG-2026-105, chưa có ca "xác nhận một phần" |

### 1.2 H-07 — NC Auditor in, xuất

| Điểm | Mã | Kết luận |
| :-- | :-- | :-- |
| Cờ quyền | 44 DocType JSON có dòng NC Auditor `read, print, export, report = 1`; cờ ghi = 0. DocType JSON là một phần của app, `bench migrate` áp lên site | "Quyền nằm trong fixtures" đã đúng; không dùng Custom DocPerm |
| Xuất danh sách | `tests/test_norm94_h07.py::test_H07_auditor_in_xuat` gọi `frappe.desk.reportview.export_query` cho NC Norm Set | Đã kiểm, một DocType |
| Hộp thoại "Xuất hồ sơ" | `api/export.py::export_file`, `get_export_options`, `export_bundle` kiểm bằng quyền `read` bản ghi nguồn (ASM-019-04); `_send` gọi `audit.log_export` | `api/test_export.py::test_quyen_xuat_theo_vai_tro` chỉ cho NC Auditor xuất `annex_v` và `explanation_pdf`, **không** đếm sự kiện "Xuất tệp" |
| In quy trình | `api/procedure_workflow.py::download_pdf`, `download_docx` → `_check_print` (quyền `read`) → `audit.log_export("PDF"/"DOCX")` | `test_procedure_print.py:77` kiểm Auditor tải PDF; DOCX và sự kiện của Auditor chưa kiểm |
| Lệnh ghi bị chặn | `tests/test_feat_039.py::test_TC_CLS_44_ghi_xoa_duyet_bi_tu_choi`: 15 lệnh | Thiếu các lệnh luồng duyệt: `price_proposal.create_proposal`, `price_proposal.apply_action`, `procedure_workflow.apply_action`, `procedure.create_revision`, `norm.new_version` |

→ **Không cần sửa mã sản phẩm** (dự kiến). Việc của Dev: thêm test hồi quy phủ đúng các điều kiện của biên bản. Test đỏ thì là lỗi mã thật: ghi implementation-log, sửa tối thiểu đúng chỗ, báo trong PR.

## 2. Phạm vi

### 2.1 Dev (nhánh `feat/NORM-105-yc07-h07-kiem-con-lai`, một PR)

**A. YC-07** — `normcore/api/test_price_proposal.py`, lớp mới `TestNORM105YC07(ActionCase)` (dùng sẵn `_to_director(edit=...)`, `_act`, `_item`, `_state`):

- Dựng phiếu giống PAG-2026-105: **hai** dòng dưới giá thành (`edit` cho `DV-TEST-A` và `DV-TEST-B`, giá đề xuất thấp hơn `full_cost` của từng dòng, có lý do), đến "Chờ phê duyệt".
- `test_YC07_hai_dong_duoi_gia_thanh_xac_nhan_thieu`: Giám đốc `apply_action("Phê duyệt", acknowledged_rows=[<mã DV-TEST-A>])` → `frappe.ValidationError`; thông báo chứa `DV-TEST-B · <tên dịch vụ B>` và giá thành của B định dạng kiểu Việt; **không** chứa `DV-TEST-A`; trạng thái giữ "Chờ phê duyệt"; `director_ack` của cả hai dòng trong CSDL vẫn 0.
- `test_YC07_hai_dong_duoi_gia_thanh_xac_nhan_du`: `acknowledged_rows=[<tên dòng A>, "DV-TEST-B"]` (trộn tên dòng và mã dịch vụ) → trạng thái sau phê duyệt đúng `approved_state` của loại giá; `director_ack = 1` ở cả hai dòng; dòng không dưới giá thành `director_ack = 0`.
- `test_YC07_hop_thoai_cung_api`: gọi `apply_action` với đúng dạng tham số hộp thoại gửi (`acknowledged=json.dumps([<tên dòng A>, <tên dòng B>])`, không có `acknowledged_rows`) → phê duyệt được. (Chuỗi trong JS đã khóa ở `tests/unit/test_feat_030_ui.py:71`; không sửa JS.)

**B. H-07** — `normcore/tests/test_norm94_h07.py`, thêm vào `TestAuditorInXuat` (hoặc lớp mới cùng tệp nếu cần dữ liệu lần tính khóa):

- `test_H07_auditor_xuat_ho_so_moi_loai`: dữ liệu lần tính đã khóa như `api/test_export.py` (`cf.make_golden_world`, `make_golden_allocation`, `make_golden_run`) và một quy trình (`make_chain_data`). Đăng nhập NC Auditor:
  1. `export.get_export_options(run=...)` trả danh sách có `norm_sets` không rỗng.
  2. Gọi lần lượt `export_file`: `annex_ii`, `annex_iii`, `annex_iv`, `annex_v`, `price_comparison` (run), `explanation_pdf` (service_cost), `norm_set_xlsx`, `norm_set_pdf` (norm_set của lần tính); rồi `procedure_workflow.download_pdf`, `download_docx` (quy trình). Mỗi lệnh không ném lỗi, có nội dung tệp (`frappe.response.filecontent` hoặc giá trị trả về, theo cách `_send`/`_respond`).
  3. Sau **mỗi** lệnh: số NC Audit Event `event_type = "Xuất tệp"`, `user = <auditor>` tăng đúng 1, `ref_doctype`/`ref_name` đúng bản ghi nguồn (NC Costing Run / NC Service Cost / NC Norm Set / NC Clinical Procedure).
  4. `export_bundle(run)` không ném PermissionError (chỉ kiểm quyền, không chạy job nền).
- `test_H07_auditor_xuat_danh_sach`: `export_query` (CSV) thành công cho NC Costing Run, NC Service Cost, NC Clinical Procedure, NC Price Proposal (bổ sung cho NC Norm Set đã có).
- `test_H07_auditor_lenh_ghi_bi_chan`: mọi lệnh trong bảng 2.2 ném `frappe.PermissionError`; `_snapshot(WATCH + ("NC Price Proposal",))` trước/sau bằng nhau; số NC Audit Event không đổi. Bảng lệnh khai báo là một dict có đúng 20 khóa, test kiểm `len(ops) == 20` để không ai bỏ bớt lệnh.

### 2.2 Danh sách lệnh ghi phải bị chặn với NC Auditor (20 lệnh, ASM-NORM105-02)

| # | Lệnh | Ghi chú |
| --: | :-- | :-- |
| 1 | `make_norm_set(procedure)` | đã có ở TC-CLS-44 |
| 2 | `NC Norm Set.lock` | đã có |
| 3 | `NC Clinical Procedure.publish` | đã có |
| 4 | `procedure.create_procedure` | đã có |
| 5 | `procedure.save_sections` | đã có |
| 6 | `procedure.add_step` | đã có |
| 7 | `NC Costing Run.run_costing` | đã có |
| 8 | `NC Costing Parameter Set.duplicate` | đã có |
| 9 | `importer.import_file` | đã có |
| 10 | `access.assign_department` | đã có |
| 11 | `frappe.client.set_value` | đã có |
| 12 | `frappe.client.insert` | đã có |
| 13 | `frappe.client.delete` (NC Costing Run) | đã có |
| 14 | `frappe.client.delete` (NC Audit Event) | đã có |
| 15 | `item.verify_price` | đã có |
| 16 | `price_proposal.create_proposal(run)` | mới |
| 17 | `price_proposal.apply_action(<phiếu Chờ phê duyệt>, "Phê duyệt")` | mới |
| 18 | `procedure_workflow.apply_action(<quy trình Nháp>, "Gửi duyệt")` | mới |
| 19 | `procedure.create_revision(<quy trình Đã ban hành>)` | mới |
| 20 | `norm.new_version(<bộ định mức>)` | mới |

Không sửa test TC-CLS-44 hiện có (15 lệnh giữ nguyên); test mới là tập bao.

### 2.3 Người vận hành (không thuộc PR; agent không vào site nghiệm thu, CLAUDE.md mục 3)

Runbook mục 4, sau khi PR merge và staging tự deploy.

### 2.4 Không làm

- Không đổi `nc_price_proposal.js` sang `acknowledged_rows`: test FEAT-030 khóa chuỗi `acknowledged`, API nhận cả hai (As-Built NORM-94, ASM-NORM105-01).
- Không thêm Custom DocPerm, không sửa quyền trên site; quyền chỉ ở DocType JSON (ASM-NORM105-03).
- Không đưa phiếu PAG-2026-105 hay tài khoản Kiểm soát vào fixtures (dữ liệu site).

## 3. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR / YC | Cách kiểm |
| :-: | :-- | :-- | :-- | :-- |
| 1 | Phiếu hai dòng dưới giá thành, xác nhận thiếu một dòng → lỗi nêu mã và tên dịch vụ còn thiếu, số kiểu Việt; trạng thái và `director_ack` không đổi | — | FR-PRICE-003 / YC-07 | 2.1 A ý 2; runbook bước 3 |
| 2 | Xác nhận đủ (tên dòng hoặc mã dịch vụ) → phê duyệt được, `director_ack = 1` đúng các dòng dưới giá thành | TC-PRICE-05, TC-PRICE-06 (luồng phê duyệt) | FR-PRICE-003 / YC-07 | 2.1 A ý 3; runbook bước 4 |
| 3 | Tham số hộp thoại (`acknowledged` dạng JSON) đi qua cùng `apply_action` và phê duyệt được | — | FR-PRICE-003 / YC-07 | 2.1 A ý 4 + `test_feat_030_ui.py:71`; runbook bước 5 |
| 4 | NC Auditor: `export_query` thành công cho 5 DocType nghiệp vụ | TC-CLS-44 | FR-ACC-007 / H-07 | 2.1 B `test_H07_auditor_xuat_danh_sach`; runbook bước 7 |
| 5 | NC Auditor xuất được Phụ lục II–V, bảng so sánh giá, giải trình PDF, bộ định mức xlsx/pdf, PDF/DOCX quy trình; mỗi lần đúng một sự kiện "Xuất tệp" mang đúng người dùng và bản ghi | TC-CLS-44 | FR-ACC-007, FR-AUD-004 / H-07 | 2.1 B `test_H07_auditor_xuat_ho_so_moi_loai`; runbook bước 8, 9 |
| 6 | 20 lệnh ghi ở 2.2 đều PermissionError; dữ liệu và nhật ký không đổi | TC-CLS-44 | FR-ACC-007 / H-07 | 2.1 B `test_H07_auditor_lenh_ghi_bi_chan`; runbook bước 10 |
| 7 | Cờ quyền nằm ở DocType JSON, `read_only_violations()` rỗng, không có Custom DocPerm cho NC Auditor | TC-ACC-04, TC-CLS-44 | FR-ACC-002, 007 / H-07 | `test_H07_auditor_in_xuat`, `test_TC_CLS_44_quet_bat_custom_docperm` (đã có); runbook bước 6 |
| 8 | Toàn bộ test cũ xanh | — | CLAUDE.md mục 8 | Task cuối |

## 4. Runbook cho người vận hành (site nghiệm thu)

Thay `<site>` bằng tên site. Chạy sau khi bản có PR này đã deploy (`bench --site <site> migrate` đã chạy).

**YC-07**

1. Đăng nhập NC Finance. Từ một lần tính giá đã khóa, "Lập phương án giá" (giống PAG-2026-105); sửa giá đề xuất của **hai** dịch vụ thấp hơn "Giá thành toàn bộ", ghi lý do; Gửi duyệt; các trưởng khoa Xác nhận → "Chờ phê duyệt". Ghi lại mã phiếu `<PAG>` và tên hai dòng (cột "ID" của bảng dòng, hoặc mã dịch vụ).
2. Đăng nhập NC Director, mở Desk → console trình duyệt (F12) — hoặc dùng API token của Giám đốc qua `curl` tới `/api/method/normcore.api.price_proposal.apply_action`.
3. Thiếu dòng: `frappe.call("normcore.api.price_proposal.apply_action", {proposal: "<PAG>", action: "Phê duyệt", acknowledged_rows: ["<mã dịch vụ 1>"]})` → hộp lỗi "Chưa phê duyệt được" nêu "Dòng <mã 2> · <tên dịch vụ 2>: giá đề xuất … thấp hơn giá thành toàn bộ …"; phiếu vẫn "Chờ phê duyệt".
4. Đủ dòng: gọi lại với `acknowledged_rows: ["<mã dịch vụ 1>", "<mã dịch vụ 2>"]` → trả `workflow_state` "Đã duyệt" (hoặc "Đã duyệt nội bộ, chờ trình" nếu loại giá do cơ quan có thẩm quyền duyệt).
5. Hộp thoại: lặp bước 1 với phiếu thứ hai; Giám đốc bấm "Phê duyệt" trên form, bỏ chọn một dòng → cùng thông báo bước 3; chọn đủ → phê duyệt được. Trong tab Network thấy request tới `normcore.api.price_proposal.apply_action` (cùng API).

**H-07**

6. Kiểm quyền gốc: `bench --site <site> mariadb -e "select parent, \`read\`, print, export, report, \`write\` from \`tabCustom DocPerm\` where role='NC Auditor'"` → **không có dòng nào**. Có dòng: Desk → Role Permissions Manager → từng DocType → "Reset to defaults", rồi `bench --site <site> clear-cache`.
7. Đăng nhập tài khoản Kiểm soát (chỉ vai trò NC Auditor). Danh sách NC Costing Run, NC Service Cost, NC Norm Set, NC Clinical Procedure, NC Price Proposal: menu ⋯ → Export (CSV/Excel) → tải được, không 403.
8. Mở một lần tính giá đã khóa → "Xuất hồ sơ": tải Phụ lục II, giải trình PDF của một dịch vụ, bộ định mức (Excel và PDF). Mở một quy trình → In PDF, Tải DOCX.
9. Đăng nhập Administrator → danh sách NC Audit Event lọc `event_type = Xuất tệp`, `user = <tài khoản Kiểm soát>` → đúng một sự kiện cho mỗi tệp ở bước 7–8 (bước 7 là xuất danh sách của Desk, không ghi "Xuất tệp" — ASM-NORM105-04).
10. Với tài khoản Kiểm soát: không thấy nút Lưu, Hành động (Gửi duyệt/Phê duyệt…), Xóa, Nhập dữ liệu trên các form ở bước 7; gọi thử một lệnh ghi trong console (ví dụ `frappe.call("normcore.api.norm.new_version", {norm_set: "<bộ>"})`) → lỗi quyền.
11. Ghi kết quả (ảnh chụp bước 3, 4, 7, 9, 10) vào bình luận NORM-105.

## 5. Rủi ro

- Site còn Custom DocPerm cũ của NC Auditor (sửa tay trước NORM-94) che quyền trong JSON → Export vẫn 403. Runbook bước 6.
- `download_pdf` cần wkhtmltopdf bản patched qt (việc vận hành của NORM-94); thiếu thì bước 8 PDF lỗi không do quyền.
- Test 20 lệnh: một lệnh mới ném `ValidationError` thay vì `PermissionError` cho NC Auditor (ví dụ kiểm trạng thái trước kiểm quyền) → đó là lỗi thứ tự kiểm; Dev sửa tối thiểu để kiểm quyền trước, ghi implementation-log. Không đổi sang `assertRaises(Exception)`.
