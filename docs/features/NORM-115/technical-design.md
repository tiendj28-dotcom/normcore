# NORM-115 — Sửa lỗi và hoàn thiện giao diện `/nc` theo phiếu AMD-NORM115-01 (thiết kế kỹ thuật)

Nguồn: phiếu `docs/decisions/amendments/AMD-NORM115-01.md` (mã gốc AMD-NCRS-01, chủ dự án, 29/12/2026), Phụ lục A `AMD-NORM115-01-phu-luc-a.md` (93 việc: hiện tượng, kết quả mong muốn), tài liệu rà soát `AMD-NORM115-01-ra-soat.md` (bằng chứng, kịch bản thử). Nền: NORM-114 (`docs/features/NORM-114/*`, AMD-NORM114-01). Sửa data-model, ADR: AMD-NORM115-02. Giả định: `docs/decisions/assumptions/NORM-115.md` (ASM-NORM115-01..15). Mâu thuẫn: CF-NORM115-01.

Không DocType mới. Không đổi công thức, làm tròn, `docs/golden/`, quyền theo vai, giá trị mong đợi của test cũ. Không có FR/TC mới: NORM-115 sửa lớp trình bày và một số kiểm tra trên các FR đã làm (FR-PROC-008, 012, FR-WF-*, FR-AUD-001, 003, FR-OUT-010, FR-PRICE-003, FR-COST-010, FR-AI-*). Mã L, G, K, D, T, C là mã của tài liệu rà soát, không phải mã FR.

## 1. Phạm vi và cách chia

| Đợt | Gói | Việc | Trong NORM-115 |
| :-: | :-- | :-: | :-- |
| 1 | 1A–1F | 22 | Làm. Có điểm dừng sau đợt (task T19) |
| 2 | 2A–2E | 49 | Làm sau khi chủ dự án rà soát Đợt 1. Điểm dừng T27 |
| 3 | 3A–3F | 13 | **Chờ Q1** (ASM-NORM115-01). Đã thiết kế ở mục 5; task T40–T46 không bắt đầu khi Q1 chưa chốt |
| 4 | 4A, 4B | 8 | 4A làm (kiểm tra, kết luận từng mã). 4B **chờ chủ dự án xác nhận danh sách** (ASM-NORM115-08) |
| Ngoài phiếu | T13 | 1 | Không làm: đã giao ở AMD-ND192-01 |

Một issue, một nhánh `feat/NORM-115-sua-giao-dien-nc`, một PR (ASM-NORM115-15). Mỗi đợt kết thúc bằng một task "điểm dừng": Dev đẩy nhánh, bình luận danh sách mã đã xong, mã chưa xong kèm lý do, và chờ chủ dự án rà soát trên site rồi mới sang đợt sau (phiếu mục 1, mục 7).

## 2. Hiện trạng (khảo sát `origin/develop` `f3436be`)

| Chỗ | Thấy gì | Việc liên quan |
| :-- | :-- | :-- |
| `normcore/public/js/nc_app/` | 2.585 dòng; 25 thành phần màn hình; `NcDialog` có sẵn (dùng cho Từ chối, Ban hành, Thu hồi); `NcList` lọc chữ tại client, không phân trang, liên kết `/app/...` dựng cứng | G2, G14, G21, G32, G33, C10, G26 |
| `nc_app/screens.js::DESK`, `NcList.vue::deskUrl` | Mọi liên kết Desk là `/app/<slug>/...`. Site rà soát chạy Frappe v16 (CF-005): Desk ở `/desk`; `/normcore` là tệp tĩnh do nginx phục vụ (AMD-NORM114-02) | G26 |
| `api/procedure_workflow.py::apply_action` | Chỉ kiểm `validation.submit_errors` ở "Gửi duyệt"; Đồng ý, Thông qua, Ban hành không kiểm nội dung | G1, G35 |
| `procedure_workflow._actor_error` | Cấp hội đồng: chỉ `NC Settings.council_secretary` thao tác được | G13 |
| `procedure_workflow.get_review` | Đã trả `last_reject` (người, thời điểm, lý do) nhưng không có cấp; không có lịch sử lần gửi | G9, G24, G41, G42 |
| `api/audit.py::get_events` | `order_by="event_time asc"`, `limit` 200 → danh sách mặc định cắt mất sự kiện mới nhất | L2 |
| `nc_audit_event.json` | `event_type` 7 giá trị; lưu nội dung, thêm bước không ghi sự kiện; từ chối ghi "Chuyển trạng thái", lý do ở `detail` | G3, G10 |
| `api/home.py::_service_flags` | Cờ giá luôn `False` (ASM-002-06, R1) | L5 |
| `benchmark/proposal.py::is_below_cost` | So `proposed < full_cost`; giá đề xuất mặc định = giá làm tròn (BR-COST-014) | L4 |
| `api/costing.py::get_explanation` | `structure` chỉ gồm 6 thành phần trực tiếp, chia cho `full_cost` → thiếu phần phân bổ; dòng phân bổ trả mã thành phần, mã căn cứ | L6 |
| `procedure/ai_draft.py::split_steps` | Chỉ cắt theo đầu mục `6.n`/`4.n`; bảng "Các bước / Nội dung" thành một bước | G48 |
| `nc_app/views/clinical/DdSheet.vue` | Ô "Chức danh" là ô chữ tự do, ghi thẳng vào `job_title` (Link) | G15 |
| `api/norm.py::confirm_set`, `lock_set` | Không cảnh báo dòng thiếu đơn giá, bước không có nguồn lực | G34 |
| `core/nc_personas.py::PERSONAS` | `tc` có 6 mục menu, 10 màn hình chỉ vào được qua Bản đồ | T8 |

## 3. Quyết định cho các điểm chưa chốt

Q1 → ASM-NORM115-01; Q2 → ASM-02; Q3 → ASM-03; Q4 → ASM-04; Q5 → ASM-06 và CF-NORM115-01 (giữ cờ theo FR-PRICE-003, thêm lý do "do làm tròn"); Q6 → ASM-07; Q7 → ASM-08. Các quyết định kỹ thuật khác: ASM-05, 09–14.

## 4. Thay đổi phía server

Mọi API mới: `@frappe.whitelist()`, kiểm quyền tường minh ở đầu hàm (`frappe.has_permission(..., throw=True)` hoặc phạm vi khoa), thông báo tiếng Việt qua `_()`. Logic mới nằm trong module thuần có test pytest không cần site.

### 4.1 Kiểm tra nội dung quy trình (G1, G35; ASM-NORM115-03)

| Hàm | Vị trí | Hợp đồng |
| :-- | :-- | :-- |
| `submit_warnings(sections, steps, resources)` | `normcore/procedure/validation.py` (thuần) | Trả `{"empty_sections": [{"key", "label"}], "steps_without_resources": [{"step_id", "step_title"}]}`. `sections`: dict khóa → chữ (khóa và nhãn lấy từ `procedure/ai_draft.py::SECTION_KEYS` và nhãn sẵn có của trình soạn); trống = `None` hoặc chỉ khoảng trắng hoặc HTML không có chữ. Bước không có dòng nguồn lực nào có `step_id` trùng là "chưa có nguồn lực" |
| `get_submit_check(procedure)` | `normcore/api/procedure_workflow.py` | Quyền: đọc quy trình. Trả `{"errors": submit_errors(...), "warnings": submit_warnings(...), "identity": {"name", "service", "service_name", "department", "department_name", "version_no"}}` |
| `apply_action` (sửa) | như trên | Thêm: với `action` ∈ {"Đồng ý", "Thông qua", "Ban hành"}, nếu `submit_errors` khác rỗng → `frappe.throw("<br>".join(errors), title=_("Quy trình còn lỗi, chưa duyệt được"))`. Cảnh báo không chặn. Hành vi "Gửi duyệt" giữ nguyên |

Test: `normcore/tests/unit/test_norm115_submit_check.py` (thuần: phần trống, HTML rỗng `<p></p>`, bước không nguồn lực); `normcore/tests/test_norm115_workflow.py` (site: Đồng ý trên quy trình có lỗi bị chặn; `get_submit_check` của người không đọc được → PermissionError).

### 4.2 Sổ sự kiện (L2, G3, G10; AMD-NORM115-02, ASM-09, ASM-10)

- `api/audit.py::get_events(..., order="asc", start=0)`: `order` ∈ {"asc","desc"} (giá trị khác → ValidationError); `start` ≥ 0 → `limit_start`. Mặc định giữ như cũ. Mỗi dòng thêm `event_label` từ `core/audit_labels.py::event_label(row)` (thuần).
- `api/audit.py::count_events(ref_doctype=None, ref_name=None, user=None, from_time=None, to_time=None)` cùng kiểm quyền và bộ lọc (tách hàm dựng bộ lọc dùng chung), trả số nguyên.
- `core/audit_labels.py::event_label(row)`: `event_type == "Chuyển trạng thái"`, `to_state == "Nháp"`, `from_state` ∈ {"Chờ trưởng khoa duyệt", "Chờ hội đồng thẩm định", "Chờ ban hành"} → `"Từ chối (cấp trưởng khoa)"`, `"(cấp hội đồng)"`, `"(cấp giám đốc)"` (dùng `procedure/approval.py::reject_level` nếu khớp); còn lại trả `event_type`.
- Ghi "Sửa nội dung" (G3) trong `api/procedure.py`, sau khi lưu thành công, một sự kiện mỗi lần gọi:

| API | `detail` |
| :-- | :-- |
| `save_sections` | `Lưu phần: <nhãn các phần có thay đổi, cách nhau dấu phẩy>` (không đổi gì → không ghi) |
| `add_step` / `update_step` / `delete_step` | `Thêm bước S004 — <tên>` / `Sửa bước S004 — <tên>` / `Xóa bước S004 — <tên>` |
| `reorder_steps` | `Sắp lại bước: S002, S001, S003` |
| `add_resource` / `update_resource` / `delete_resource` | `Thêm | Sửa | Xóa nguồn lực R0003 — <tên mục> (bước S002)` |
| `accept_suggestions` / `reject_suggestion` | `Chấp nhận | Bỏ đề xuất AI <mã>` |

Test: `normcore/tests/unit/test_norm115_audit_labels.py`; `normcore/tests/test_norm115_audit.py` (site: thêm bước sinh đúng một sự kiện "Sửa nội dung"; `get_events(order="desc", limit=1)` trả sự kiện mới nhất; `count_events` khớp số dòng; từ chối có `event_label` "Từ chối (cấp trưởng khoa)" và `detail` = lý do).

### 4.3 Lịch sử trả lại, gửi lại, hàng chờ hội đồng (G9, G24, G41, G42, G13; ASM-02)

- `procedure/approval.py::return_history(events)` (thuần): vào là các sự kiện "Chuyển trạng thái" của một quy trình theo thời gian; ra `{"returns": [{"level", "by", "at", "reason"}], "submit_count": n, "last_return": {...} | None}`. `submit_count` = số lần chuyển "Nháp" → "Chờ trưởng khoa duyệt"; `n ≥ 2` là "Gửi lại lần n".
- `get_review(procedure)` trả thêm `returns`, `submit_count`, `last_return` (có `level` và `by_name`), `secretary` = `{"user", "full_name"}`, và `identity` như 4.1. Giữ nguyên `last_reject` cũ.
- `procedure_hub.get_tasks` (hoặc nơi dựng thẻ `kind="approve"`): mỗi thẻ thêm `submit_count`, `last_return` (một truy vấn nhóm sự kiện theo danh sách tên, không truy vấn từng thẻ).
- `procedure_workflow.council_queue()` (mới): quyền: người giữ NC Council Member hoặc NC Auditor (chỉ đọc) hoặc Administrator; người khác → PermissionError. Trả `{"secretary": {...}, "is_secretary": bool, "can_change_secretary": "NC Admin" in roles, "items": [{"name", "service", "service_name", "department", "department_name", "version_no", "since", "submit_count", "last_return", "comment_count", "actions"}]}` cho mọi quy trình "Chờ hội đồng thẩm định". `actions` lấy từ `_available_actions` (thư ký mới có Thông qua, Từ chối). Không đổi `_actor_error`, `pending_for`.

Test: `test_norm115_review_history.py` (thuần), `test_norm115_workflow.py` (site: thành viên không phải thư ký thấy quy trình trong `council_queue` với `actions == []`, ghi được ý kiến; thư ký có `["Thông qua", "Từ chối"]`; người chỉ giữ NC Clinician → PermissionError; sau hai lần từ chối ở hai cấp `returns` có hai dòng đúng cấp).

### 4.4 Định mức và bấm giờ (G15, G34, L9; ASM-14)

- `api/time_study.py::get_entry` trả thêm cho mỗi bước `job_title_options` = chức danh trong dòng nhân lực của bước ở bộ định mức hoặc quy trình nguồn (`[{"value": mã, "label": tên}]`), và `all_job_titles` (mọi NC Job Title đang dùng) cho trường hợp bước chưa khai. Không đổi cách lưu (client `save` NC Time Study, controller kiểm).
- `norm/validation.py::lock_warnings(lines, steps)` (thuần): `{"lines_missing_price": [{"line_id", "item_label"}], "steps_without_resources": [{"step_id", "step_title"}]}`. Đơn giá thiếu = đơn giá hiệu lực mà `get_norm_set` đang trả cho dòng là rỗng.
- `api/norm.py::get_norm_set` trả thêm `warnings = lock_warnings(...)`. `confirm_set`, `lock_set` không đổi (không chặn).
- L9: Dev kiểm `get_norm_set` với `DM-AB-XN-GLU-…-MUA-v1`: nếu API không trả đơn giá cho dòng hóa chất, vật tư, máy của bộ có `test_system` thì bổ sung đơn giá hiệu lực bằng hàm sẵn có (`item.get_effective_price`, `equipment.get_indicative_rate`) trong cùng API; nếu thật sự chưa có giá thì dòng ghi "Chưa có đơn giá" và vào `lines_missing_price`. Tổng tạm tính hiện ở `/nc` phải là số API trả (không cộng ở client), kèm câu "Chưa gồm <n> dòng thiếu đơn giá".

Test: `test_norm115_norm_warnings.py` (thuần), `test_norm115_time_study.py` (site: `job_title_options` của bước có nhân lực THU-DD trả `{"value": "THU-DD", "label": "THU Điều dưỡng"}`; ghi ca với mã chức danh thành công).

### 4.5 Tính giá, phương án giá, tổng quan (L4, L5, L6, G20, G44, G45, T11; ASM-05, ASM-06, CF-NORM115-01)

- `benchmark/proposal.py::below_cost_reason(item)` (thuần): `None` khi không dưới giá thành; `"rounding"` khi dưới giá thành, `proposed_price == rounded_price` và `calculated_price >= full_cost`; còn lại `"price"`. `api/price_proposal.get_proposal` thêm mỗi dòng `below_cost_reason`, `below_cost_gap` = `full_cost − proposed_price` (Decimal, chỉ để hiển thị), `diff_vs_cost` và `diff_vs_cost_pct` = `(proposed − full_cost)`, `(proposed − full_cost) / full_cost × 100` làm tròn 2 chữ số (G45, chỉ hiển thị, không lưu). Cờ `below_cost` và việc xác nhận riêng dòng **giữ nguyên** (FR-PRICE-003, TC-PRICE-03).
- `api/price_proposal.py`: hàm danh sách phương án dùng cho `#gd.pa`, `#tk.pa` nhận `status` (mặc định "Chờ phê duyệt" ở `gd.pa`, "Chờ khoa xác nhận" ở `tk.pa`) và trả `status` để lọc (G44). Nếu hiện đang đọc bằng `frappe.client.get_list` thì client truyền `filters`; không cần API mới.
- `api/home.py::_service_flags` (L5): cờ giá = dịch vụ có `NC Price Proposal Item` thuộc `NC Price Proposal` ở "Đã duyệt" hoặc "Đã được cấp thẩm quyền duyệt", lọc theo khoa như các cờ khác, chỉ khi người gọi đọc được NC Price Proposal. Giữ `readable_stages`, nhãn giả định của mức này, `chain.stage_of`.
  **[Quyết định BA 30/12/2026, ASM-NORM115-17]** Cờ giá lấy bằng **đúng một** truy vấn dữ liệu cố định, không phụ thuộc số dịch vụ: một câu `frappe.qb` nối `NC Price Proposal Item` với `NC Price Proposal` (lọc `status` ∈ {"Đã duyệt", "Đã được cấp thẩm quyền duyệt"}), trả `technical_service`, `department`; chạy sau `_can_read("NC Price Proposal")` (không đọc được thì không truy vấn, cờ sai); lọc khoa bằng `keep()` như các cờ khác. Không dùng chuỗi hàm SQL trong `fields` (quét v16, CF-005), không truy vấn theo từng phương án. Số đếm trong `api/test_home.py::test_FR_OUT_010_so_truy_van_get_home` đổi 10 → 11, vẫn `assertEqual`, chú thích dẫn ASM-NORM115-17; không đổi assertion nào khác của tệp đó.
- `api/costing.py::get_explanation` (L6): `structure` thêm dòng `{"component": "ALLOCATION", "label": "Chi phí phân bổ", "amount": alloc_total, "share_pct": ...}` khi `alloc_total > 0`; tổng `amount` của `structure` = `full_cost` (kiểm bằng test; nếu dịch vụ là cận lâm sàng, phần trực tiếp lấy `direct_total` bình quân như hiện nay). Dòng phân bổ thêm `component_label`, `basis_label` tiếng Việt từ bảng nhãn sẵn có (`costing/engine.py::COMPONENT_LABEL`; nhãn căn cứ phân bổ: Dev tìm bảng sẵn có trong `costing/allocation.py`, không có thì thêm hằng `BASIS_LABEL` ở đó, chỉ là nhãn). `direct_groups[].steps` đã chia theo bước: client hiển thị đủ (mục ui-design 3.5).
- `api/costing.py::get_run_results` hoặc danh sách lần tính (G20): mỗi lần tính trả `name`, `creation`, `owner_name`; `duplicate_run(run, new_title=None)` nhận tên mới (không có thì giữ "(bản sao)" như cũ). T11: mỗi kết quả dịch vụ trả `warnings` = danh sách chuỗi cảnh báo đã lưu (`calc_message`, cảnh báo dòng) tách dòng.

Test: `test_norm115_below_cost.py` (thuần: 91.942 → 91.900 với giá tính ≥ giá thành → "rounding"; giá đề xuất 280.000 < 287.745,46 → "price"); `test_norm115_home_price.py` (site: tạo phương án "Đã duyệt" cho một dịch vụ test → mức "price_approved" của dịch vụ đó; không đụng dữ liệu test FEAT-002); `test_norm115_explanation.py` (site: tổng `structure.amount` = `full_cost` trên một lần tính có phân bổ; nhãn không còn mã `LABOR`, `DRUG_SUPPLY`…).

### 4.6 AI tách bước (G48; ASM-07) — **[sửa 29/12/2026, quyết định BA cho câu hỏi T18 của Dev]**

**Tệp mẫu (có sẵn, không cần site):** `docs/features/NORM-115/mau-g48-2633-qt10-steps.txt` là phần `steps` của mục "10 Plasmodium (Ký sinh trùng sốt rét) nhuộm soi định tính", sinh từ PDF có trong kho mã `normcore/procedure/data/qtkt/QD-2633-BYT-Vi-sinh-Tap-1.pdf` qua đúng đường nạp của hệ thống (`library.extract.extract_pages` → `library.sections.split_sections(pages, True)` → `Section.parts["steps"]`). Mục 10 có mẫu xét nghiệm (`layout_of` = LAB). Dev chép nguyên tệp sang `normcore/tests/unit/data/norm115_2633_qt10_steps.txt`. Lệnh sinh lại (bench python có `pypdf`, không chạm CSDL):

```
~/frappe-bench/env/bin/python -c "import sys;sys.path.insert(0,'.');from normcore.library import extract,sections;p=extract.extract_pages(open('normcore/procedure/data/qtkt/QD-2633-BYT-Vi-sinh-Tap-1.pdf','rb').read(),'x.pdf');s=[x for x in sections.split_sections(p,True) if x.section_no=='10' and 'Plasmodium' in x.heading][0];print(s.parts['steps'],end='')"
```

**Cấu trúc thật của phần (khác giả định ban đầu):** bảng không phải một phần riêng; nó nằm trong mục `4.1. Các bước thực hiện`, mỗi dòng bảng là một dòng chữ `<số> <nội dung>`, dòng tiêu đề `Các bước Nội dung` lặp lại sau mỗi lần sang trang (kèm dòng trống). "Nhận định kết quả" là mục `4.2`, "Trả kết quả và lưu trữ hồ sơ" là mục `4.3`, cùng phần `steps`. Cách cũ cắt theo `4.n` nên cho 3 bước, bước 4.1 chứa cả 6 thao tác và hai dòng tiêu đề bảng (đúng hiện tượng G48).

**Cách tách mới** (hàm thuần trong `procedure/ai_draft.py`):

- `split_table_rows(chunk)`: trong một đoạn bước (đoạn đã cắt theo `6.n`/`4.n`), nếu có ít nhất một dòng khớp `^\s*Các bước\s+Nội dung\s*$` thì: dòng trước tiêu đề bảng đầu tiên (bỏ dòng đầu mục, ví dụ `4.1. Các bước thực hiện`) là phần mở đầu; mỗi dòng khớp `^\s*(\d{1,2})\s+(\S.*)$` sau tiêu đề bảng mở một dòng bảng; dòng không trống, không khớp số và không phải tiêu đề bảng nối vào dòng bảng đang mở (nội dung ngắt dòng); bỏ dòng trống và mọi dòng tiêu đề bảng. Không có tiêu đề bảng → `None`.
- `split_steps` (sửa): với đoạn có `split_table_rows` khác `None`: phần mở đầu (nếu có chữ) thành một bước giai đoạn "Chuẩn bị", tên = dòng đầu của phần mở đầu bỏ số mục (ví dụ "Xử lý bệnh phẩm: theo quy trình của phòng xét nghiệm."), cắt 140 ký tự; mỗi dòng bảng thành một bước giai đoạn "Thực hiện", tên = nội dung dòng đã gộp khoảng trắng (cắt 140), mô tả = chuỗi con nguyên văn của dòng (có thể gồm dòng nối). Đoạn không có bảng giữ nguyên cách cũ. Đoạn có tiêu đề bắt đầu "Nhận định kết quả" lấy giai đoạn "Kết thúc" (ASM-NORM115-07); quy tắc "kết thúc", "vô cảm" cũ giữ nguyên.
- Kết quả với tệp mẫu (thứ tự): 1 "Xử lý bệnh phẩm…" (Chuẩn bị); 2–7 sáu thao tác "Làm tiêu bản giọt máu đặc và giọt máu đàn để khô.", "Cố định giọt máu đàn bằng cồn 96°.", "Pha dung dịch Giemsa…", "Nhuộm lam…", "Rửa nước, để khô.", "Quan sát kính hiển vi vật kính 100X." (Thực hiện); 8 "Nhận định kết quả" (Kết thúc); 9 "Trả kết quả và lưu trữ hồ sơ" (giai đoạn theo quy tắc cũ, "Thực hiện"). Đạt tiêu chí phiếu: 6 bước thực hiện riêng đúng thứ tự và một bước nhận định kết quả; bước 1 và 9 là nội dung có thật của hướng dẫn, giữ để không mất chữ.
- DI-08 giữ: mọi mô tả là chuỗi con của phần nguồn (`reflow` áp sau như hiện nay).

Test: `normcore/tests/unit/test_norm115_ai_split.py` đọc tệp mẫu: (a) đúng 9 bước theo thứ tự và giai đoạn trên; (b) đúng 6 bước "Thực hiện" và tên của chúng; (c) không tên, mô tả nào chứa "Các bước Nội dung" hay "Các bước thực hiện"; (d) mỗi mô tả là chuỗi con của tệp mẫu; (e) một đoạn tự viết có dòng bảng ngắt sang dòng thứ hai được nối vào đúng dòng; (f) văn bản kiểu `6.1`, `6.2` không bảng cho kết quả như cũ (test cũ của `split_steps`, `ai_draft` vẫn xanh). Không gọi AI thật, không cần site.

### 4.7 Khởi động `/nc` (G26, T8, C13; AMD-NORM115-02 mục 3, ASM-12, ASM-13)

- `core/nc_personas.py::desk_base(major, override=None)` (thuần): `override` nếu có, `"/desk"` khi `major >= 16`, ngược lại `"/app"`. `nc_portal.get_boot()` thêm `desk_base = desk_base(int(frappe.__version__.split(".")[0]), frappe.conf.get("nc_desk_base"))`.
- Persona `tc` thêm khóa `subnav`: `{"Đầu vào": ["tc.dv.ts", "tc.dv.kt", "tc.dv.sl", "tc.dv.cls", "tc.tg.thieu"], "Tính giá": ["tc.kh", "tc.tg.kq", "tc.tg.gt", "tc.tg.dn", "tc.tg.ss"], "Đối soát": ["tc.ds.cp", "tc.ds.vc"], "So sánh và giá": ["tc.gia.tc", "tc.gia.ss", "tc.gia.pa", "tc.gia.xh"]}`; khóa `nav` giữ nguyên.
- C13: `get_boot` trả thêm `persona_cards` đã gộp: mỗi khóa persona một thẻ (thẻ "Hội đồng chuyên môn" đổi nhãn "Hội đồng chuyên môn" thống nhất với màn hình), chỉ các persona người dùng có.

Test: `test_norm115_boot.py` (thuần: `desk_base(15)` = "/app", `desk_base(16)` = "/desk", override thắng; `subnav` của `tc` chứa đủ 10 màn hình của T8 và mọi mã có trong `VIEWS`).

## 5. Bảng xử lý 93 việc

Cột "Tệp chính": `nc_app/` viết tắt cho `normcore/public/js/nc_app/`. "Kiểm": test tự động (tên tệp) hoặc kiểm tay trên site dev theo kịch bản ở `ui-design.md`, ghi ảnh hoặc kết quả vào `implementation-log.md`.

### Đợt 1

| Mã | Cách làm | Tệp chính | Task | Kiểm |
| :-: | :-- | :-- | :-: | :-- |
| G1 | Trước khi gửi: gọi `get_submit_check`; lỗi → liệt kê, tắt nút; cảnh báo → hiện trong hộp xác nhận | 4.1; `BsDraft.vue` | T03, T10 | `test_norm115_submit_check.py`, `test_norm115_workflow.py` |
| G2 | Hộp xác nhận "Gửi trưởng khoa" ghi tên dịch vụ, khoa, phiên bản, số cảnh báo. Không làm "Rút lại" (ASM-04) | `BsDraft.vue`, `NcConfirm.vue` | T10 | tay |
| G4 | Nút Sửa (gọi `update_step`), Lên/Xuống (gọi `reorder_steps`); danh sách hiển thị xếp theo giai đoạn Chuẩn bị → Thực hiện → Kết thúc rồi theo thứ tự bước | `BsDraft.vue` | T10 | tay |
| G9 | Khung "Bị trả lại" ở đầu trình soạn từ `get_review.last_return` | 4.3; `BsDraft.vue` | T04, T11 | `test_norm115_review_history.py` |
| G13 | `hd.td` đọc `council_queue`; thành viên thấy danh sách, nút "Ghi ý kiến"; thư ký thấy Thông qua, Từ chối; dải tiêu đề ghi thư ký | 4.3; `TkApprove.vue` → `HdCouncil.vue` | T04, T12 | `test_norm115_workflow.py` |
| G32 | Thông qua qua hộp xác nhận có tên quy trình và ô kết luận (lưu bằng `add_review_comment` trước khi `apply_action`); danh sách không dồn dòng khi hộp còn mở, làm mới sau khi đóng hộp | `HdCouncil.vue` | T12 | tay |
| G35 | Đồng ý, Thông qua, Ban hành: chặn ở server nếu có lỗi; hộp xác nhận hiện cảnh báo | 4.1; `TkApprove.vue` | T03, T12 | `test_norm115_workflow.py` |
| G41 | Như G9 cho cả ba cấp; tab "Bị trả lại" ở `bs.ds` (nháp có `last_return`) | `BsDraft.vue`, `BsProcedures.vue` | T11 | tay |
| L3 | `get_procedure` trả `sections_html` đã làm sạch; trình soạn hiện bản định dạng, ô sửa chữ thuần (ASM-11) | `api/procedure.py`, `BsDraft.vue` | T05, T11 | `test_norm115_workflow.py` (HTML có `<script>` bị loại) |
| L2 | `ks.nk` gọi `get_events(order="desc", start, limit=50)` + `count_events`; phân trang, tổng số dòng | 4.2; `KsAudit.vue` | T06, T13 | `test_norm115_audit.py` |
| G3 | Ghi "Sửa nội dung" | 4.2; AMD-NORM115-02 | T06 | `test_norm115_audit.py` |
| G10 | `event_label` + cột "Ghi chú" | 4.2 | T06, T13 | `test_norm115_audit_labels.py` |
| G15 | Chức danh là ô chọn từ `job_title_options`, điền sẵn; lỗi lưu hiện câu dễ hiểu ("Chọn chức danh trong danh sách") | 4.4; `DdSheet.vue` | T07, T14 | `test_norm115_time_study.py` |
| G33 | Hộp xác nhận cho Xác nhận chuyên môn (`tk.dm`) và Khóa (`tc.kh`) nêu hậu quả, kèm cảnh báo G34 | `NormSet.vue`, `TcNormLock.vue` | T14 | tay |
| L4 | Nhãn "Dưới giá thành do làm tròn (−42 đ)" (vàng) khác "Dưới giá thành" (đỏ); vẫn phải xác nhận dòng | 4.5; `PriceProposal.vue` | T08, T15 | `test_norm115_below_cost.py` |
| L5 | Đếm cờ giá | 4.5 | T08 | `test_norm115_home_price.py` |
| L6 | Cơ cấu đủ 100%, nhãn tiếng Việt, bảng theo bước | 4.5; `TcExplain.vue` | T08, T15 | `test_norm115_explanation.py` |
| G21 | Hộp xác nhận "Chạy tính giá" và "Khóa lần tính" (nêu: khóa xong không chạy lại, không sửa; số liệu được chụp) | `TcRuns.vue` | T15 | tay |
| T8 | Thanh mục con từ `boot.personas[tc].subnav` | 4.7; `NcTopBar.vue` | T09, T16 | `test_norm115_boot.py` |
| L1 | `tk.ss` in câu "Phần: thêm 0, bỏ 0, sửa 0 · Bước: … · Nguồn lực: …" và danh sách khác nhau từ `compare_versions` | `TkCompare.vue` | T16 | tay |
| G26 | `desk.js::deskUrl(target, name)` dùng `boot.desk_base`; thay mọi `/app/` trong `nc_app/`; tái hiện trên site rà soát, nguyên nhân ngoài mã ghi vào log (ASM-12) | 4.7; `screens.js`, `NcList.vue`, các màn hình | T09, T17 | `test_norm115_boot.py`; `grep -rn "\"/app/" nc_app/` rỗng |
| G48 | Tách dòng bảng "Các bước / Nội dung" thành bước | 4.6 | T18 | `test_norm115_ai_split.py` |

### Đợt 2

| Mã | Cách làm | Tệp chính | Task | Kiểm |
| :-: | :-- | :-- | :-: | :-- |
| C1 | Thành phần `NcName` "Tên · mã nhỏ" dùng ở mọi tiêu đề, cột quy trình, định mức, phiếu bấm giờ, giải trình, khoa; API đọc đã trả hoặc bổ sung `*_name` (dùng `frappe.client.get_list` với trường tên của Link) | `components/NcName.vue`, các màn hình | T20 | tay |
| C2 | Thành phần `NcPicker` (ô chọn có tìm theo tên, gọi `frappe.client.get_list` với `or_filters` tên/mã, 20 dòng) thay ô gõ mã ở So sánh phiên bản, Lập phiếu, Kết quả bấm giờ, So hai lần tính, hai màn Đối soát, Nhật ký, Soạn mới | `components/NcPicker.vue`, `NcReport.vue`, … | T20 | tay |
| L7, G8 | `BsNew`: tính "Còn thiếu" từ giá trị thật của ô (dịch vụ điền sẵn từ hash được tính là đã chọn); tự điền khoa khi người dùng chỉ thuộc một khoa | `BsNew.vue` | T21 | tay |
| L8 | `bs.soan` không tham số: danh sách bản nháp của tôi + câu hướng dẫn; ẩn thanh hành động | `BsDraft.vue` | T21 | tay |
| G5 | Dấu `*` cho Tên bước; Mô tả bắt buộc theo FR (`submit_errors` báo "thiếu mô tả") nên cũng `*`; câu "Còn thiếu: …" cạnh nút | `BsDraft.vue` | T21 | tay |
| G6 | Lưu, thêm bước cập nhật tại chỗ từ dữ liệu API trả về, không tải lại trang, giữ vị trí cuộn | `BsDraft.vue` | T21 | tay |
| G7 | Ô bước theo lưới rộng; Mô tả là `textarea` nhiều dòng | `BsDraft.vue`, CSS | T21 | tay |
| G12 | Nút Xem của người duyệt mở `#tk.xem/<tên>` (màn xem chỉ đọc dùng lại phần hiển thị của `BsDraft`, thanh hành động là Đồng ý/Từ chối theo `get_review.actions`) | `views/clinical/ReviewView.vue` | T22 | tay |
| G14 | Đồng ý qua `NcConfirm` có ô ý kiến tùy chọn (ý kiến lưu vào `reason` của `apply_action`, hiện ở nhật ký) | `TkApprove.vue` | T22 | tay |
| G24, G42 | Nhãn "Gửi lại lần n" và khung lý do trả lại lần trước (cấp, người, lúc) ở hàng chờ và màn xem của mọi cấp, từ `submit_count`, `last_return` | `TkApprove.vue`, `ReviewView.vue` | T22 | tay |
| G36, G43, C6 | `NcConfirm` có khối nhận diện (tên dịch vụ, khoa, phiên bản, mã nhỏ); Từ chối thêm câu "Quy trình trả về người soạn, duyệt lại từ trưởng khoa"; Ban hành, Thu hồi giữ trường bắt buộc như cũ | `NcConfirm.vue`, `TkApprove.vue`, `BsProcedures.vue` | T22 | tay |
| G37 | `gd.ds` thêm cột Số quyết định, Ngày hiệu lực; bộ lọc đủ 7 trạng thái luồng (Nháp, Chờ trưởng khoa, Chờ hội đồng, Chờ ban hành, Đã ban hành, Đã thu hồi, Bị thay thế nếu có) | `BsProcedures.vue` | T22 | tay |
| G38 | Câu trạng thái thanh dưới theo trạng thái thật của bộ; bỏ " · v1" lặp; khoảng cách 8px giữa nút | `NormSet.vue`, `TkApprove.vue`, CSS | T22 | tay |
| G39 | Lỗi hiện trong `.note.e` ngay trên thanh hành động và cuộn tới; mỗi lỗi một dòng (`<ul>`; `api.js::serverMessage` tách theo `<br>` thay vì nối liền) | `api.js`, `BsDraft.vue` | T21 | tay |
| L9 | Như 4.4 | `api/norm.py`, `NormSet.vue` | T23 | `test_norm115_norm_warnings.py` |
| L12 | Không hiện dòng nhân lực 0 người 0 phút; bước chưa khai ghi "Chưa khai nhân lực" | `DdSheet.vue` | T23 | tay |
| G17 | Mọi số thập phân qua `format.js::n2` (dấu phẩy) | `DdSheet.vue` | T23 | tay |
| G34 | Như 4.4, hiện trong hộp xác nhận G33 | `NormSet.vue`, `TcNormLock.vue` | T07, T23 | `test_norm115_norm_warnings.py` |
| C4 | Đơn vị đơn giá: nhân công "đ/giờ", thiết bị dùng nhiều lần "đ ÷ <n> lần dùng", lấy đơn vị, số lần dùng từ API (bổ sung trường nếu API chưa trả, không tính ở client) | `NormSet.vue`, `api/norm.py` | T23 | tay |
| C5 | Ô chọn từng dòng + "Xác nhận các dòng đã chọn" / "Xác nhận tất cả" (gọi `confirm_line` tuần tự, dừng ở dòng lỗi và báo); câu "còn n dòng chưa xác nhận" | `NormSet.vue` | T23 | tay |
| C8 | Phiếu bấm giờ dạng máy tính bảng: nút ≥ 48px, chức danh chọn sẵn (G15), "Bước kế" một chạm, danh sách ca đã ghi để sửa | `DdSheet.vue` | T23 | tay ở 1024 × 768 |
| L11 | Bỏ dấu chấm đầu dòng; chọn lần tính đổi hash `#tc.tg.kq/<mã>`; mở hash sâu chọn đúng lần | `TcRuns.vue` | T24 | tay |
| G18 | Bố cục hai cột: danh sách lần tính cuộn riêng (cao tối đa khung nhìn), kết quả và thanh nút cạnh bên; thông báo hiện cạnh nút | `TcRuns.vue` | T24 | tay |
| G19 | Nút "Kiểm tra số liệu đã khóa" chỉ bật khi lần tính "Đã khóa" | `TcRuns.vue` | T24 | tay |
| G20 | Danh sách lần tính hiện mã, ngày tạo, người tạo; Nhân bản hỏi tên mới | 4.5; `TcRuns.vue` | T08, T24 | tay |
| G25 | Màn chậm: hiện khung chờ giữ bố cục (`NcState` loading dạng khung); Dev đo thời gian API của `tk.pa`, Kế hoạch chất lượng, Số liệu kế toán, Phương án giá, ghi vào log; truy vấn từng dòng trong vòng lặp thì gộp | các API liên quan | T24 | đo trước/sau ghi log |
| G44 | Như 4.5; bộ lọc trạng thái, mặc định đang chờ | `PriceProposal.vue` | T24 | tay |
| G45 | Cột "Chênh với giá thành" (đ và %); "Cần căn cứ" là nút mở khung xem căn cứ (`basis` của dòng); thanh dưới ghi việc kế tiếp theo trạng thái ("Chờ Giám đốc phê duyệt", …); nút "Tạo phương án giá" gọi `price_proposal.create_proposal` sẵn có | `PriceProposal.vue` | T24 | tay |
| T11 | Bấm nhãn "Cảnh báo" mở danh sách cảnh báo của dịch vụ | 4.5; `TcRuns.vue` | T24 | tay |
| C9 | `tc.nay` gọi `home.get_home` lọc thẻ việc theo vai đang mở (persona hiện hành); mỗi dòng việc là liên kết tới màn hình `/nc` tương ứng | `NcHome.vue` | T24 | tay |
| C11 | Bàn so sánh giá: thanh thấp nhất – trung vị – cao nhất có mốc giá của viện (dữ liệu từ `price_compare.get_comparison`), nhận xét bằng chữ, lý do khi 0 cơ sở | `PriceCompare.vue` | T24 | tay |
| C3 | Lớp CSS `.form-grid` (nhãn trên ô, ô ≥ 280px, lưới 2 cột ở ≥ 1024px) cho Soạn mới, Trình soạn, Lập phiếu, Xuất hồ sơ, thanh lọc | CSS, các màn hình | T25 | tay |
| C7 | Thanh ba chặng Quy trình → Định mức → Giá cho từng dịch vụ (từ `home.get_service_stages`); `gd.tq` thêm bảng phễu theo khoa (số dịch vụ từng mức, từ `home.get_home(department)`) | `components/NcChain.vue`, `BsServices.vue`, `NcHome.vue` | T25 | tay |
| C10 | `NcList`, `NcReport` và các danh sách: lọc theo cột, sắp xếp, phân trang 50 dòng (`limit_start`), mặc định lọc khoa của người dùng khi DocType có `department` | `NcList.vue`, `components/NcPager.vue` | T25 | tay |
| C12 | Bảng thay từ (ui-design mục 2.6): bỏ "server", "Desk" (→ "trang quản trị"), "SCR-DSK", mã hash, "Kiểm ảnh chụp", "Phương sai" → "Chênh lệch", tên vai tiếng Anh | toàn `nc_app/`, `vi.d/NORM-115.csv` | T25 | `grep` danh sách từ cấm ghi log |
| C13 | Màn chọn vai dùng `persona_cards` | 4.7; `NcRolePicker.vue` | T09, T25 | tay |
| L10 | `qt.ts` hiện nhãn, mô tả tiếng Việt lấy từ meta của NC Settings (`frappe.client.get` meta qua `frappe.desk.form.load.getdoctype`) kèm đơn vị; bỏ "FR-ADM-003" | `NcSettings.vue` | T25 | tay |
| G23 | Ở < 768px: menu gom vào nút "Menu"; bảng cuộn ngang trong `.tw` với cột đầu cố định (`position: sticky`); bộ lọc khoa dạng ô chọn | CSS, `NcTopBar.vue`, `NcHome.vue` | T25 | tay ở 500px |
| G47 | Thông báo nổi tắt khi đổi hash; nội dung luôn kèm mã bản ghi | `load.js`, `NcApp.vue` | T25 | tay |
| T12 | Thêm cột: Mặt hàng (đơn giá hiệu lực), Thiết bị (đơn giá tham khảo từ API sẵn có), Danh mục kỹ thuật (mã dịch vụ, tên chuyên khoa thay số), Định mức một kết quả (hệ số k từ API) | `views/index.js`, `NormSet.vue` | T25 | tay |
| G27 | Desk: thêm `standard_queries`/`global_search_doctypes` trong `hooks.py` cho NC Clinical Procedure, NC Technical Service, NC Norm Set (tìm theo mã, tên); bỏ danh mục không liên quan khỏi bộ lọc tìm kiếm nếu là cấu hình của app | `hooks.py` | T26 | tay trên Desk |
| G28 | Menu "Thao tác khác" của trình soạn Desk đóng khi bấm ra ngoài và khi đổi tuyến | `nc_procedure/page/procedure_editor/*.js` | T26 | tay |
| G29 | Bỏ mục "Tạo quy trình" trong "Thao tác khác"; trỏ về "Soạn quy trình mới" (trình hướng dẫn) | như trên | T26 | tay |
| G30 | Ô chọn dịch vụ, khoa của trình hướng dẫn tắt `create_new`/`advanced_search` (`only_select: 1` hoặc tùy chọn tương đương của control Link) | như trên | T26 | tay |
| G49 | Bước Nguồn: một danh sách nguồn duy nhất, ghi rõ nguồn được dùng; ẩn bảng khi rỗng | trình hướng dẫn AI Desk | T26 | tay |

Năm việc G27–G30, G49 sửa tệp Desk: phiếu cho phép (mục 2); NORM-114 kiểm "không ghi đè Desk" một lần trong log, không có test thường trực nên không phải sửa test.

### Đợt 3 (chờ Q1)

| Mã | Cách làm | Task |
| :-: | :-- | :-: |
| T15 | Hợp nhất: các màn soạn, duyệt trên `/nc` gọi đủ API sẵn có của trình soạn Desk (danh sách ở NORM-114 `tasks.md` "Việc tiếp theo"); không viết logic mới. Giải quyết cùng T1, T2, T7, G40 | T40 |
| T1 | `bs.moi`/`bs.soan`: nút "Nhờ AI soạn dự thảo" chạy trình hướng dẫn 3 bước ngay trên `/nc` (`procedure.prepare_ai_draft`, `start_ai_draft`, `get_ai_draft_status`) | T40 |
| T2 | Sửa bước (đã có ở G4), gán nguồn lực theo bước (`add_resource/update_resource/delete_resource`, ô chọn mục từ `norm.search_resources`) | T41 |
| G40 | Bước, dòng nguồn lực có `ai_suggested`: nút Chấp nhận (`accept_suggestions`), Sửa, Bỏ (`reject_suggestion`) | T41 |
| T7 | Phiên bản mới (`create_revision`), Sao chép (`copy_procedure`), Tải PDF/DOCX (`download_pdf/docx`) ở trình soạn và `bs.ds` | T41 |
| T3 | `hd.td`: ý kiến theo bước (`add_review_comment` với `target_step_id`), đánh dấu đã xử lý (`set_comment_resolved`), kết luận của thư ký | T42 |
| T6 | `bs.dm`: tạo bộ (`create_norm_set`/`copy_norm_set`), thêm bớt dòng, sửa hao hụt (`save_line`, `delete_line`, `save_head`) | T43 |
| T4 | `tc.dv.kt`, `tc.dv.sl`: nạp tệp (`importer.import_file`), xem lỗi ánh xạ, `reapply_mapping`, `finalize` | T44 |
| T5 | `tc.gia.ss`: gợi ý (`generate_suggestions`), chọn (`decide_suggestion`), kịch bản (`scenario.*`) | T44 |
| T10 | Phương án giá: giá hiện hành (từ `NC Service Price History`), % thay đổi, tác động doanh thu (= chênh × sản lượng kỳ, **chỉ khi** có hàm sẵn có hoặc BR; không có BR thì hiện giá hiện hành và % thay đổi, tác động doanh thu chờ chủ dự án cung cấp công thức). Chủ dự án chốt công thức ngày 30/12/2026: (giá đề xuất − giá hiện hành) × sản lượng (ASM-NORM115-24) | T44 |
| T9, G11 | Chuông thông báo đọc `Notification Log` của người dùng (thông báo sẵn có của `core.notify`), hộp việc cần làm từ `procedure_hub.get_tasks`/`home.get_home`; ô tìm chung (tìm quy trình, dịch vụ, bộ định mức theo tên, mã qua `frappe.client.get_list`); trợ giúp theo màn hình (văn bản tĩnh trong `screens.js`) | T45 |
| T14 | Lập kế hoạch (tệp `docs/features/NORM-115/ke-hoach-t14.md`) đưa việc của Kỹ thuật viên trưởng, Quản lý nguồn lực, Quản lý văn bản, Quản trị lên `/nc` sau T1–T7; không làm mã trong NORM-115 | T46 |

### Đợt 4

| Mã | Cách làm | Task |
| :-: | :-- | :-: |
| K1 | Đọc `validity_status` và ngày hiệu lực của 2643, 3074, 2532, 3376/QĐ-BYT; kiểm hàm tính trạng thái (`library` FR-LIB-*). Kết luận: lỗi thật (sửa + test) hoặc dữ liệu thiếu ngày hiệu lực (ghi giải thích) | T50 |
| G16 | Tra `Deleted Document` và `naming_series` của NC Time Study; kết luận lý do nhảy số | T50 |
| G22 | `NcReport` cho "Dữ liệu còn thiếu" thêm ô chọn lần tính (`NcPicker`) và truyền bộ lọc của báo cáo `NC Missing Data`; nếu báo cáo không có bộ lọc lần tính thì ghi kết luận | T50 |
| G31 | Kiểm khung AI khi dịch vụ là xét nghiệm và không có văn bản: dùng mẫu xét nghiệm và có sẵn một bước "Thực hiện" (`ai_draft` khung) — sửa + test nếu lỗi thật | T50 |
| G46 | Trang nhập Excel: ô chọn danh mục, tệp mẫu theo danh mục; chạy thử nạp một tệp thật trên site dev, ghi kết quả | T51 |
| G50 | Đối chiếu tách mục với văn bản gốc; phần chuyên môn (cồn 70/90/96°, thiết bị y tế gồm thuốc nhuộm) giao người có chuyên môn xét nghiệm — Dev ghi các chỗ nghi do tách mục, sửa cách tách nếu đúng là lỗi trích | T51 |
| D1, C14 | Sau xác nhận của chủ dự án (ASM-08), người có quyền xóa trên site rà soát; ghi danh sách đã xóa vào log | T52 |

## 6. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | Mã |
| :-: | :-- | :-- |
| 1 | Mọi test mới `test_norm115_*` xanh; toàn bộ test cũ xanh, không sửa test cũ; golden, `check_conventions.py`, `build_rtm.py` (0 vấn đề) xanh | phiếu mục 5, mục 7 |
| 2 | Có test tự động cho đủ 10 mã phiếu yêu cầu: L4, L5, G1, G3, G10, G13, G15, G34, G35, G48 (tên tệp ở mục 4) | phiếu mục 5 |
| 3 | Gửi duyệt, Đồng ý, Thông qua, Ban hành, Từ chối, Thu hồi, Xác nhận chuyên môn, Khóa bộ định mức, Chạy tính giá, Khóa lần tính trên `/nc` đều qua hộp xác nhận ghi đối tượng (tên, khoa, phiên bản hoặc mã) và hậu quả | G2, G14, G21, G32, G33, G36, G43, C6, ux A5 |
| 4 | Quy trình có lỗi `submit_errors` không qua được bất kỳ cấp nào (server từ chối); cảnh báo hiện số lượng ở hộp xác nhận | G1, G35 |
| 5 | Người soạn thấy cấp, người, thời điểm, lý do trả lại; người duyệt thấy "Gửi lại lần n" và lý do lần trước | G9, G24, G41, G42 |
| 6 | Thành viên hội đồng không phải thư ký thấy hàng chờ và ghi ý kiến; màn hình ghi họ tên thư ký | G13 |
| 7 | Nhật ký mặc định mới nhất trước, có phân trang và tổng số; có sự kiện "Sửa nội dung"; từ chối hiện "Từ chối (cấp …)" và lý do | L2, G3, G10 |
| 8 | Không còn cờ dưới giá thành **không giải thích**: dòng do làm tròn mang nhãn riêng; cờ và xác nhận riêng dòng vẫn theo FR-PRICE-003 (TC-PRICE-03 vẫn xanh) | L4, CF-NORM115-01 |
| 9 | "Đã duyệt giá" đếm dịch vụ có phương án đã duyệt (ASM-05) | L5 |
| 10 | Giải trình: tổng cơ cấu = giá thành toàn bộ (100%), không còn mã tiếng Anh, chi phí trực tiếp chia theo bước | L6 |
| 11 | `grep -rn "\"/app/\|'/app/" normcore/public/js/nc_app/` rỗng; liên kết Desk dựng từ `desk_base`; trên site rà soát mở đúng bản ghi hoặc có kết luận nguyên nhân ngoài mã | G26 |
| 12 | Tách bước từ tệp mẫu 2633 quy trình 10 (mục 4.6): 6 bước "Thực hiện" đúng thứ tự + 1 bước "Nhận định kết quả" (tổng 9 bước), không còn "Các bước Nội dung" | G48 |
| 13 | Kịch bản đầu cuối phiếu mục 7 chạy được trên dữ liệu THU, Khoa K01 ở site dev (tạo nháp → … → khóa lần tính), ghi vào `implementation-log.md` | phiếu mục 7 |
| 14 | 1366 × 768 không cuộn ngang ở khung chính; 500px dùng được ở `tk.dm`, `tc.gia.ss`, `gd.tq`; bàn phím, tương phản như NORM-114 | G23, NFR-USE-004 |
| 15 | Không con số tiền nào tính ở client (`diff_vs_cost`, cơ cấu, tổng tạm tính đều do API trả) | CLAUDE.md mục 3 luật 2 |

## 7. Rủi ro

- **Khối lượng lớn (93 việc).** Giảm: làm theo đợt, điểm dừng sau mỗi đợt; dùng chung `NcConfirm`, `NcPicker`, `NcName`, `NcPager`, `desk.js` để một sửa áp nhiều màn hình.
- **Test cũ đếm theo dữ liệu site** (`api/test_home.py` khẳng định `price_approved == 0` trên toàn site): test L5 phải tự dọn phương án đã duyệt nó tạo (`tearDown` xóa trong giao dịch test); nếu test cũ đỏ vì dữ liệu của test khác, sửa cách dọn của test mới, không sửa test cũ.
- **G26 có thể nằm ngoài kho mã** (nginx của site rà soát). Mã chỉ bảo đảm địa chỉ đúng theo `desk_base`; việc cấu hình máy chủ ghi rõ cho người vận hành (ASM-12).
- **Văn bản nguồn G48**: tệp mẫu sinh từ PDF trong kho mã (mục 4.6); văn bản của tập khác có thể trình bày bảng khác, nên cách tách chỉ bật khi thấy dòng tiêu đề "Các bước Nội dung", còn lại giữ cách cũ.
- **Đợt 3 phụ thuộc Q1.** Không bắt đầu khi chưa chốt; nếu chủ dự án chọn Desk là bề mặt chính, Đợt 3 đổi thành sửa trình soạn Desk (AMD mới).
