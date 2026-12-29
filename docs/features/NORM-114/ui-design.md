# NORM-114 — Thiết kế giao diện (bề mặt `/nc` theo vai trò)

Chuẩn bố cục, câu chữ, luồng: bản mẫu `ban-mau-giao-dien-theo-vai-tro.html` cùng thư mục (mở bằng trình duyệt, vào `#ban-do` để xem đủ màn hình). Dev dựng **đúng bố cục và câu chữ** của bản mẫu, thay dữ liệu mẫu bằng dữ liệu API (ASM-NORM114-07). Thiết kế kỹ thuật: `technical-design.md` (TD). Desk `/app` không đổi.

Loại hiện thực của mọi màn hình: **trang web Vue 3 trong `/nc`** (AMD-NORM114-01), không phải Form/List Desk.

## 1. Khung chung

- **Chọn vai** `#chon`: dải đầu tối (`.pick`, sóng xanh), tiêu đề "Bạn làm việc với vai trò nào?", 5 nhóm thẻ như bản mẫu (`NHOM`), chỉ hiện vai trong `boot.personas` (ASM-NORM114-03). Một vai → vào thẳng màn hình đầu. Chân trang: "Bản đồ nghiệp vụ", "Mở Desk", "Đăng xuất" (`/api/method/logout` rồi `/login`).
- **Thanh trên** `.top` (56px, nền `--bar`): logo NormCore → `#chon`; menu của vai (mục đang mở gạch dưới `--acc`, `aria-current="page"`); bên phải "<Vai>: <Họ tên>" → `#chon`.
- **Dải tiêu đề** `.band`: tiêu đề một câu nói kết quả ("20 trên 48 dịch vụ đã có giá thành 2027"), dòng phụ, khối số `.stats`, ghi chú `.note` (vàng = cảnh báo, đỏ = lỗi, xanh nhạt = thông tin).
- **Thân** `.cols`: cột trái hàng chờ `.q` (216px), giữa nội dung, phải chi tiết/đối chiếu (320–380px). Dưới 1366px tự xuống hàng theo `flex-wrap` của bản mẫu.
- **Thanh hành động** `.act` cuối màn hình: một câu nói việc sẽ xảy ra + một nút chính (`--acc`) + tối đa 2 nút phụ. Nút chính tắt khi chưa đủ điều kiện và câu bên trái nói còn thiếu gì (`thieu()` của bản mẫu: "Còn thiếu: …").
- **Thông báo** `.toast` trên cùng, `role="status"`, 4,2 giây. Lỗi server hiện ở `.note.e` trong màn hình, không chỉ toast.
- **Chuỗi 4 bước** Quy trình → Định mức → Giá thành → Giá duyệt (`.tk`, `.tkl`) lấy mức từ `service.get_chain_status` / `home.get_service_stages`.
- **Hộp thoại** `NcDialog` cho lý do (Từ chối, Trả lại, Thu hồi), xác nhận dòng dưới giá thành (Giám đốc), khóa lần tính: bẫy tiêu điểm, Esc đóng, nút chính ở phải.
- **In** `@media print` của bản mẫu: ẩn thanh trên, thanh hành động, cột trái.

## 2. Bảng màu và chữ (chỉ trong `/nc`, ASM-NORM114-06)

| Biến | Giá trị | Dùng cho |
| :-- | :-- | :-- |
| `--bar` / `--bar-2` / `--bar-mut` | `#333E48` / `#46515C` / `#D5DBE0` | Thanh trên, thanh hành động, chữ phụ trên nền tối |
| `--pri` / `--pri-d` | `#007366` / `#005B50` | Nút chính trên nền sáng, liên kết, bước đã xong |
| `--acc` / `--acc-2` | `#34D9C3` / `#7EEDDA` | Nút chính trên nền tối (chữ `#1E262D`), bước hiện tại, viền tiêu điểm |
| `--tint` / `--tint-2` | `#CCFFF6` / `#E6FAF7` | Ô chọn, dòng đang chọn, ghi chú thông tin |
| `--bg` / `--card` / `--ink` / `--mut` | `#F3F7FA` / `#FFF` / `#1E262D` / `#5C6771` | Nền, thẻ, chữ, chữ phụ |
| `--warn-bg` / `--warn` | `#FFF4E6` / `#764400` | Cảnh báo (luôn kèm chữ) |
| `--err-bg` / `--err` | `#FFE5DE` / `#A20C0C` | Lỗi (luôn kèm chữ) |

Phông Be Vietnam Pro 14px/1.45, số `tabular-nums`; h1 26px, h2 18px. Bo góc thẻ 10px, nút 8px, nút cao ≥ 44px (≥ 48px trên phiếu bấm giờ). Tương phản đã kiểm: `--ink`/`--bg` 14,9:1; `--mut`/`--card` 5,9:1; trắng/`--pri` 5,9:1; `--ink`/`--acc` 9,6:1; `--warn`/`--warn-bg2` ≥ 6:1; `--err`/`--err-bg` ≥ 6:1. Quy tắc tiếp cận, câu chữ, định dạng số của `design.md` mục 4–5 vẫn áp.

## 3. Trạng thái dùng chung (`NcState`)

| Trạng thái | Hiện |
| :-- | :-- |
| Đang tải | Khung xám nhạt giữ bố cục thẻ; `aria-busy="true"`; chữ "Đang tải…" cho trình đọc màn hình |
| Rỗng | Câu nói vì sao rỗng và việc làm tiếp (ví dụ "Khoa chưa có dịch vụ nào chờ soạn." + nút "Xem danh sách quy trình") |
| Lỗi | `.note.e` với thông báo server đã dịch + nút "Thử lại" |
| Không có quyền | "Bạn không có quyền xem phần này. Liên hệ Quản trị nếu cần." + liên kết `#chon`; không lộ dữ liệu |
| Chỉ đọc (NC Auditor, hoặc bản ghi đã khóa/ban hành) | Nhãn `.tag` "Chỉ đọc" ở dải tiêu đề; ẩn thanh hành động ghi; giữ nút xem, tải, truy vết |
| Trạng thái luồng | Nhãn `.tag`: Nháp (xám), Chờ trưởng khoa/hội đồng/ban hành, Chờ khoa xác nhận, Chờ Giám đốc (`t`), Đã ban hành/Đã khóa/Đã duyệt (`p`), Cần rà soát (`w`), Đã thu hồi/Từ chối (`e`) — chữ theo `CAP`, `TT_QT`, `TT_DM`, `PA_TT` của bản mẫu |

## 4. Màn hình (61) — đối chiếu SCR-DSK, API, đường ghi

"API đọc/ghi" là hàm whitelisted sẵn có (`normcore.api.<module>.<hàm>`; viết gọn `module.hàm`). "client" = `frappe.client.*`; "report" = `frappe.desk.query_report.run`. "Desk" = nút "Mở trên Desk" (ASM-NORM114-04). Vai: xem TD mục 2.3.

### 4.1 Khung

| Mã | Tên | SCR | API đọc | Hành động → API ghi |
| :-- | :-- | :-- | :-- | :-- |
| `chon` | Chọn vai | — | `nc_portal.get_boot` | — |
| `ban-do` | Bản đồ nghiệp vụ | 41 SCR | tĩnh (`screens.js`) + `boot.personas` | — |

### 4.2 Khoa lâm sàng (task T05, T06)

| Mã | Tên | SCR | API đọc | Hành động → API ghi |
| :-- | :-- | :-- | :-- | :-- |
| `bs.viec` | Dịch vụ của khoa | 005 | `procedure_hub.get_services`, `home.get_service_stages` | Soạn mới → `#bs.moi/<service>`; Mở quy trình → `#bs.soan/<name>` |
| `bs.moi` | Soạn quy trình mới | 008 | `procedure.find_existing`, `procedure.suggest_catalog`, `procedure.list_legal_documents`, `library.get_mappings` | Tạo nháp → `procedure.create_procedure`; Nhờ AI soạn → `procedure.prepare_ai_draft`, `start_ai_draft`, `get_ai_draft_status` (thăm dò 2 giây, tối đa theo `NC Settings`) |
| `bs.soan` | Trình soạn quy trình | 009 | `procedure.get_procedure`, `procedure.list_legal_sections`, `library.get_source_view` | Lưu mục → `save_sections`; bước → `add_step/update_step/delete_step/reorder_steps`; nguồn lực → `add_resource/update_resource/delete_resource`; trích dẫn → `add_citation/update_citation/delete_citation`; gợi ý AI (thẻ `.sp.ai` viền đứt) → `accept_suggestions/reject_suggestion`; Kiểm nhất quán → `check_consistency`; **Gửi trưởng khoa** (nút chính) → `procedure_workflow.apply_action` (Gửi duyệt) |
| `bs.ds` | Danh sách quy trình | 007 | `procedure.list_procedures`, `procedure.list_versions` | Tạo phiên bản mới → `create_revision`; Sao chép → `copy_procedure`; Tải PDF/DOCX → `procedure_workflow.download_pdf/download_docx` |
| `tk.ss` | So sánh phiên bản | 011 | `procedure.compare_versions`, `list_versions` | — (khối trước/sau `.df`) |
| `bs.dm` | Lưới định mức | 013, 014 | `norm.get_norm_set`, `norm.search_resources`, `norm.create_options`, `norm_sources.service_norm_sources`, `norm_link.list_link_suggestions` | Tạo bộ → `create_norm_set`/`copy_norm_set`; ô lưới → `save_line`, `save_head`, `delete_line`; gợi ý liên kết → `norm_link.accept_link_suggestions/reject_link_suggestion`; Gửi xác nhận → thông báo trưởng khoa (không đổi trạng thái; luồng 5.2 bắt đầu ở Trưởng khoa); Xuất → `export_norm_set` |
| `tk.dm` | Xác nhận định mức | 014 | `norm.get_norm_set` | Xác nhận dòng → `confirm_line`; **Xác nhận chuyên môn** → `confirm_set` |
| `dd.phieu` | Phiếu bấm giờ (máy tính bảng, lớp `.tab`) | 015 | `time_study.get_entry`, client `get_list` NC Time Study | Bấm giờ từng bước (đồng hồ `.clk` chạy ở client, chỉ ghi số phút đo được) → client `save` NC Time Study (controller kiểm) |
| `dd.kq`, `bs.kq`, `tk.kq`, `tv.bg` | Kết quả bấm giờ (một thành phần, 4 vai) | 016 | `time_study.get_result`, report `NC Time Study Result` | Áp vào định mức → `time_study.apply_to_norm_set` (chỉ vai có quyền ghi Bộ định mức) |
| `tk.duyet` | Cần quyết định (Trưởng khoa) | 001, 010 | `home.get_home`, `procedure_hub.get_tasks`, `procedure_workflow.get_review`, `price_proposal.get_proposal` | Đồng ý/Từ chối quy trình → `procedure_workflow.apply_action`; Xác nhận phương án giá của khoa → `price_proposal.apply_action` |
| `tk.rs` | Rà soát quy trình | 012 | `review.get_review_queue` | Bỏ qua → `dismiss_review`; Tạo phiên bản → `procedure.create_revision` |
| `tk.gt` | Giải trình giá (dùng `tc.tg.gt`, chỉ đọc, phạm vi khoa) | 023 | `costing.get_explanation` | — |

### 4.3 Khoa xét nghiệm (task T07)

| Mã | Tên | SCR | API đọc | Hành động → API ghi |
| :-- | :-- | :-- | :-- | :-- |
| `xn.ht` | Hệ thống xét nghiệm | 032 | client `get_list/get` NC Test System | Sửa → client `save` NC Test System; nhập tệp → `#qt.xl` |
| `xn.cl` | Kế hoạch chất lượng | 033 | `qc_plan.estimate_tests`, `qc_plan.missing_iqc_warning` | Sửa dòng kế hoạch → client `save` (bảng con của NC Test System) |
| `xn.nk` | Chương trình ngoại kiểm | 034 | `qc_plan.eqa_summary` | Desk (NC EQA Program) |
| `xn.dm` | Định mức một kết quả | 013 (CLS) | `norm.get_norm_set` (bộ có `test_system`), `cls_norm_ai.list_cls_norm_suggestions` | ô lưới như `bs.dm`; gợi ý AI → `start_cls_norm_suggestion`, `get_cls_norm_suggestion_status`, `accept_/reject_/link_cls_norm_suggestion` |

### 4.4 Thẩm định và ban hành (task T08)

| Mã | Tên | SCR | API đọc | Hành động → API ghi |
| :-- | :-- | :-- | :-- | :-- |
| `hd.td` | Thẩm định | 010 | `procedure_workflow.get_review`, `procedure.get_procedure` | Ý kiến theo bước → `add_review_comment`; Đã xử lý → `set_comment_resolved`; **Thông qua**/Từ chối → `apply_action` (chỉ thư ký `NC Settings.council_secretary`; người khác thấy "Chỉ thư ký hội đồng kết luận") |
| `gd.qd` | Cần quyết định (Giám đốc) | 001, 010, 027 | `home.get_home`, `procedure_workflow.get_review`, `price_proposal.get_proposal` | **Ban hành** (hỏi số quyết định, ngày hiệu lực) → `procedure_workflow.apply_action`; **Phê duyệt giá** → `price_proposal.apply_action` với `acknowledged_rows` (dòng dưới giá thành phải tick riêng, trục giá `.ax`) |
| `gd.tq` | Toàn viện | 001 | `home.get_home`, `home.services_in_stage` | — |
| `gd.ds` | Quy trình đã ban hành | 007 | `procedure.list_procedures` (Đã ban hành) | Thu hồi (lý do) → `procedure_workflow.apply_action`; Tải PDF/DOCX |

### 4.5 Tài chính kế toán (task T09, T10)

| Mã | Tên | SCR | API đọc | Hành động → API ghi |
| :-- | :-- | :-- | :-- | :-- |
| `tc.nay` | Hôm nay | 001 | `home.get_home` | lối tới màn hình việc |
| `tc.dv.ts` | Bộ tham số | 019 | client `get_list/get` NC Costing Parameter Set | Sửa → client `save` (bộ chưa dùng cho lần tính đã khóa; controller kiểm) |
| `tc.dv.kt` | Số liệu kế toán | 020 | `accounting.get_import_summary` | Nạp tệp → `importer.import_file`; mẫu → `accounting.download_template`; sửa dòng → `update_line`; ánh xạ lại → `reapply_mapping`; nạp lại → `reload_file`; **Chốt** → `finalize` |
| `tc.dv.sl` | Sản lượng và phân bổ | 021 | client `get_list` NC Service Volume, NC Allocation Basis (theo data-model) | Nạp tệp → `importer.import_file`; sửa → Desk |
| `tc.dv.cls` | Cận lâm sàng và xuất kho | 037 | client `get_list` các DocType sản lượng CLS, phút khai thác, xuất kho | Nạp → `importer.import_file` |
| `tc.kh` | Khóa định mức | 014 | client `get_list` NC Norm Set (Đã xác nhận chuyên môn), `norm.get_norm_set` | **Khóa** → `norm.lock_set`; Trả lại (lý do) → `norm.return_set` |
| `tc.tg.kq` | Các lần tính giá | 022 | `costing.check_scope`, `get_progress`, `get_run_results` | Tạo/chạy → `start_costing` (thăm dò `get_progress`); **Khóa** → `lock_run`; Kiểm ảnh chụp → `verify_snapshot`; Nhân bản → `duplicate_run` |
| `tc.tg.gt` | Bảng giải trình | 023 | `costing.get_explanation` | Ghi giải trình → `save_explanation`; Xuất → `export.export_file` |
| `ks.gt` | Truy vết một con số (dùng `tc.tg.gt`, chỉ đọc, dạng `.tr`) | 023, 030 | `costing.get_explanation`, `audit.get_events` | — |
| `tc.tg.dn` | Thử giả định | 040 | `costing.get_sensitivity_base`, `run_sensitivity` | — (không lưu) |
| `tc.tg.thieu`, `tv.thieu` | Dữ liệu còn thiếu | 039 | report `NC Missing Data` | lối tới màn hình bổ sung (`nl.mh`, `xn.ht`, `tc.dv.*`) |
| `tc.tg.ss` | So hai lần tính | — | `costing.compare_runs`, report `NC Costing Run Comparison` | — |
| `tc.ds.cp` | Đối soát chi phí | 024 | `costing.get_reconciliation`, report `NC Reconciliation` | — |
| `tc.ds.vc` | Đối soát vật chất và sản lượng | 038 | `costing.get_physical_reconciliation`, report `NC Physical Reconciliation` | — |
| `tc.gia.tc`, `tv.gtc` | Giá tham chiếu | 025 | `benchmark.get_comparable_prices`, `get_adjusted_price`, `benchmark_ai.get_price_list_extraction_status` | Xác nhận/Loại/Mở lại → `confirm_prices/reject_prices/reopen_prices`; Trích bảng giá PDF → `start_price_list_extraction`; Tải phiếu khảo sát → `download_price_survey` |
| `tc.gia.ss` | Bàn so sánh giá | 026 | `price_compare.get_comparison`, `get_service_detail`, `scenario.get_open_scenario` | Gợi ý → `generate_suggestions`; Chọn/Bỏ → `decide_suggestion`; kịch bản → `scenario.create_scenario/accept_suggestion/request_procedure_change` |
| `tc.gia.pa` | Phương án giá | 027 | `price_proposal.get_proposal` | Tạo → `create_proposal`; Ngày áp dụng → client `set_value` NC Price Proposal `apply_from` (ô chỉ hiện ở Nháp; ngoài Nháp `NCPriceProposal.check_content_lock`, DI-07, từ chối); **Gửi khoa xác nhận** → `apply_action`; Ghi kết quả cơ quan thẩm quyền → `record_authority_result`; Xuất so sánh → `export_price_comparison` |
| `tc.gia.xh` | Xuất hồ sơ | 028 | `export.get_export_options` | Tải từng biểu → `export_file`; Tải bộ → `export_bundle` |

### 4.6 Nguồn lực, văn bản, quản trị, kiểm soát (task T11, T12)

| Mã | Tên | SCR | API đọc | Hành động → API ghi |
| :-- | :-- | :-- | :-- | :-- |
| `nl.mh` | Mặt hàng và đơn giá | 017 | client `get_list` NC Item, `item.get_effective_price`, `get_equivalent_items` | Xác minh đơn giá → `item.verify_price`; thêm đơn giá → client `save`; nhập tệp → `#nl.xl` |
| `nl.tb` | Thiết bị và phòng | 018 | client `get_list` NC Equipment, NC Room, `equipment.get_indicative_rate`, `get_room_rate` | Sửa → client `save` |
| `nl.hs` | Hồ sơ tuân thủ thiết bị | 035, 036 | client `get_list` NC Equipment Compliance, report `NC Compliance Expiry` | Kiểm ngay → `compliance.run_compliance_check`; thêm hồ sơ → client `save` |
| `vb.tv` | Thư viện văn bản | 002, 003 | `library.search_sections`, `get_sections`, `get_source_view`, `get_supersessions` | Khai báo thay thế → `declare_supersession`; Lập chỉ mục lại → `reindex`; thêm văn bản (tải tệp) → Desk |
| `vb.dm` | Danh mục kỹ thuật | 006 | client `get_list` NC Technical Service, `service.get_chain_status` | Gán khoa → client `save` NC Technical Service |
| `vb.ax` | Ánh xạ hướng dẫn | 004 | `library.get_mappings`, `suggest_mappings` | Xác nhận → `confirm_mappings`, `confirm_exact`; sửa → `save_mapping`, `remove_mapping` |
| `qt.vt` | Vai trò và quyền | — | ma trận đọc từ client `get_list` DocPerm/Custom DocPerm của DocType `NC *` | chỉ đọc; Sửa → Desk `/app/permission-manager` |
| `qt.nd` | Khoa và người dùng | 031 | `access.list_department_users`, client `get_list` NC Department | Gán/Bỏ khoa → `access.assign_department/unassign_department`; tạo người dùng → Desk `/app/user/new` |
| `qt.xl`, `nl.xl`, `vb.xl` | Nhập từ Excel (một thành phần, nhóm theo `NHOM_XL`) | — | `importer.list_import_sets` | Tải mẫu → `importer.download_template`; Nạp → `import_file` |
| `qt.mau` | Mẫu định mức | 041 | client `get_list/get` NC Norm Template | Sửa → client `save` |
| `qt.ai` | AI và mẫu lệnh | 029 | `ai.get_ai_status`, `get_ai_usage`, client `get_list` NC Prompt Template | Thử kết nối → `ai.test_connection`; Phiên bản mẫu lệnh mới → `new_prompt_version`; khóa API → Desk (`NC AI Settings`, không hiện khóa) |
| `qt.ts` | Tham số vận hành | 031 | client `get` NC Settings | Sửa → client `save` NC Settings |
| `ks.nk` | Nhật ký | 030 | `audit.get_events`, `ai.get_ai_usage` | — (chỉ đọc, lọc người, loại, khoảng ngày) |

Tên DocType ở cột client lấy theo `data-model.md`; Dev kiểm tên thật trong `normcore/*/doctype/` trước khi gọi, sai tên thì sửa bảng này trong cùng commit (không đổi thiết kế).

## 5. Bàn phím, kích thước, câu chữ

- Thứ tự Tab: thanh trên → hàng chờ trái → nội dung → cột phải → thanh hành động. Phím `/` đưa tiêu điểm vào ô tìm của màn hình (nếu có). Esc đóng hộp thoại. Hàng chờ và ô lưới dùng nút thật (`button`), không `div` bấm được.
- Kiểm ở 1366 × 768 và 1024 × 768 (phiếu bấm giờ); ASM-NORM114-09.
- Câu chữ tiếng Việt lấy nguyên bản mẫu; chuỗi gốc tiếng Anh trong mã qua `__()`, bản dịch `vi.d/NORM-114.csv` (ASM-NORM114-05). Không mã kỹ thuật thay cho tên: luôn "Tên dịch vụ · mã".
