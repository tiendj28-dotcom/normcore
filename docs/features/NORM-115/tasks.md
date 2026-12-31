# NORM-115 — Danh sách việc

Thiết kế: `technical-design.md` (TD), `ui-design.md` (UI), AMD-NORM115-01 (phiếu), AMD-NORM115-02, ASM-NORM115-01..15, CF-NORM115-01. Mỗi task một commit `NORM-115 Txx: ...`. Mọi lệnh bench qua `scripts/with_bench.sh '<lệnh>'`, migrate và test trong cùng một lần gọi. Không sửa test cũ, không đổi golden, không tính tiền ở client. Thử trên dữ liệu THU, Khoa K01; không ghi lên dữ liệu vàng GV, demo An Bình.

Viết tắt lệnh: `RT <module>` = `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module <module>'`.

## Chung

- [x] T01 Tài liệu theo AMD-NORM115-02 mục 4: `docs/data-model.md` (dòng `event_type` của NC Audit Event thêm "Sửa nội dung **[AMD-NORM115-02]**"), `docs/architecture.md` ADR-010 thêm đoạn **[NORM-115]** — done-when: `python3 docs/tools/build_rtm.py docs` in `VAN DE: 0`
- [x] T02 Thành phần dùng chung client (UI mục 2): `components/NcConfirm.vue` (dựa `NcDialog`, khối nhận diện, danh sách cảnh báo, ô ý kiến tùy chọn/bắt buộc), `components/NcName.vue`, `nc_app/desk.js::deskUrl`; `api.js::serverMessage` tách lỗi theo `<br>` thành mảng (G39); bản dịch `normcore/translations/vi.d/NORM-115.csv` — done-when: `scripts/with_bench.sh 'bench build --app normcore'` thành công, `python3 scripts/check_conventions.py` xanh

## Đợt 1 — lỗi mức Cao và an toàn thao tác (22 việc)

- [x] T03 Kiểm tra nội dung quy trình (TD 4.1; G1, G35): `validation.submit_warnings`, `procedure_workflow.get_submit_check`, chặn lỗi ở Đồng ý/Thông qua/Ban hành — done-when: `pytest normcore/tests/unit/test_norm115_submit_check.py` xanh; `RT normcore.tests.test_norm115_workflow` in `OK` (phần G1, G35)
- [x] T04 Lịch sử trả lại, gửi lại, hàng chờ hội đồng (TD 4.3; G9, G13, G24, G41, G42): `approval.return_history`, mở rộng `get_review` và thẻ `get_tasks`, `procedure_workflow.council_queue` — done-when: `pytest normcore/tests/unit/test_norm115_review_history.py` xanh; `RT normcore.tests.test_norm115_workflow` in `OK` (thành viên không phải thư ký: thấy hàng chờ, `actions == []`, ghi được ý kiến; thư ký có Thông qua, Từ chối; NC Clinician bị PermissionError)
- [x] T05 `procedure.get_procedure` trả `sections_html` đã làm sạch (ASM-11; L3) — done-when: test site trong `test_norm115_workflow.py`: phần `<p>a</p><script>x</script>` trả `sections_html` không có `<script>`; `RT normcore.tests.test_norm115_workflow` in `OK`
- [x] T06 Sổ sự kiện (TD 4.2; AMD-NORM115-02; L2, G3, G10): lựa chọn "Sửa nội dung" trong `nc_audit_event.json`, ghi sự kiện ở các API nội dung của `api/procedure.py`, `core/audit_labels.py`, `get_events(order, start)`, `count_events` — done-when: `pytest normcore/tests/unit/test_norm115_audit_labels.py` xanh; `RT normcore.tests.test_norm115_audit` in `OK`
- [x] T07 Định mức, bấm giờ phía server (TD 4.4; G15, G34): `get_entry.job_title_options`, `all_job_titles`; `norm/validation.lock_warnings`; `get_norm_set.warnings` — done-when: `pytest normcore/tests/unit/test_norm115_norm_warnings.py` xanh; `RT normcore.tests.test_norm115_time_study` in `OK`
- [x] T08 Tính giá, phương án giá, tổng quan phía server (TD 4.5; L4, L5, L6, G20, T11): `proposal.below_cost_reason`, trường hiển thị của `get_proposal`, cờ giá ở `home._service_flags`, `structure` đủ 100% và nhãn tiếng Việt ở `get_explanation`, mã/ngày/người tạo lần tính, `duplicate_run(new_title)`, `warnings` từng dịch vụ — done-when: `pytest normcore/tests/unit/test_norm115_below_cost.py` xanh; `RT normcore.tests.test_norm115_home_price` và `RT normcore.tests.test_norm115_explanation` in `OK`; `RT normcore.api.test_price_proposal` và `RT normcore.api.test_home` vẫn `OK` (test cũ không sửa)
- [x] T09 Khởi động `/nc` (TD 4.7; G26, T8, C13): `nc_personas.desk_base`, `get_boot.desk_base`, `subnav` của `tc`, `persona_cards` — done-when: `pytest normcore/tests/unit/test_norm115_boot.py normcore/tests/unit/test_norm114_personas.py` xanh
- [x] T10 Trình soạn: gửi duyệt và bước (UI 3.1; G1, G2, G4) — done-when: trên site dev, người soạn THU/K01: quy trình có lỗi thấy danh sách lỗi, nút tắt; hết lỗi thì hộp xác nhận hiện tên dịch vụ, khoa, phiên bản và số cảnh báo; sửa và lên/xuống bước được, danh sách xếp theo giai đoạn; ghi vào `implementation-log.md`
- [x] T11 Trình soạn: khung "Bị trả lại", nội dung HTML, tab "Bị trả lại" (UI 3.1, 3.2; G9, G41, L3) — done-when: trên site dev, từ chối ở trưởng khoa, hội đồng, giám đốc lần lượt; người soạn thấy đúng cấp, người, thời điểm, lý do; `bs.ds` có tab "Bị trả lại"; quy trình demo An Bình hiện chữ định dạng, không lộ thẻ (chỉ xem); ghi log
- [x] T12 Hàng chờ duyệt và hội đồng (UI 3.3, 3.4; G13, G32, G35) — done-when: trên site dev, tài khoản thành viên hội đồng không phải thư ký thấy hàng chờ, ghi ý kiến; thư ký Thông qua qua hộp có ô kết luận, danh sách không dồn khi hộp mở; Đồng ý/Thông qua/Ban hành hiện số cảnh báo; ghi log
- [x] T13 Nhật ký (UI 3.10; L2, G10) — done-when: trên site dev `#ks.nk` mở mặc định thấy sự kiện mới nhất đầu bảng, có tổng số và phân trang; dòng từ chối hiện "Từ chối (cấp …)" và lý do; ghi log
- [x] T14 Phiếu bấm giờ, xác nhận và khóa bộ định mức (UI 3.6, 3.7; G15, G33, G34) — done-when: trên site dev ghi được một ca với chức danh chọn từ danh sách trên phiếu THU; Xác nhận chuyên môn và Khóa đều qua hộp xác nhận nêu hậu quả và cảnh báo dòng thiếu đơn giá, bước chưa có nguồn lực; ghi log
- [x] T15 Tính giá, giải trình, phương án giá (UI 3.8, 3.9; L4, L6, G21) — done-when: trên site dev: Chạy và Khóa lần tính qua hộp xác nhận; giải trình một dịch vụ THU có cơ cấu cộng 100% và không còn mã tiếng Anh; phương án có dòng do làm tròn hiện nhãn "Dưới giá thành do làm tròn (−x đ)"; ghi log
- [x] T16 Menu con Tài chính, So sánh phiên bản (UI 2.1, 3.5; T8, L1) — done-when: trên site dev mười màn hình T8 mở được từ menu con; `#tk.ss` hiện câu chữ và danh sách khác nhau, không có `{`; ghi log
- [x] T17 Liên kết Desk (TD 4.7; G26) — done-when: `grep -rn "\"/app/\|'/app/" normcore/public/js/nc_app/` không có kết quả; trên site dev mọi nút "Mở trên trang quản trị" mở đúng bản ghi; tái hiện trên site rà soát (hoặc ghi lý do không truy cập được) và ghi kết luận nguyên nhân vào log (ASM-12)
- [x] T18 AI tách bước theo bảng (TD 4.6, sửa 29/12/2026; G48): chép `docs/features/NORM-115/mau-g48-2633-qt10-steps.txt` sang `normcore/tests/unit/data/norm115_2633_qt10_steps.txt`; `split_table_rows`, sửa `split_steps` — done-when: `pytest normcore/tests/unit/test_norm115_ai_split.py` xanh (đủ 6 ý a–f ở TD 4.6) và `pytest normcore/tests/unit -k "split_steps or ai_draft"` xanh
- [x] T19 **Điểm dừng Đợt 1** — done-when: chạy các lệnh của T60, đẩy nhánh, mở hoặc cập nhật PR; bình luận trên issue: mã đã xong (22), mã chưa xong kèm lý do, bằng chứng; chờ chủ dự án rà soát trên site rồi mới làm T20

## Đợt 2 — dễ dùng trên các màn hình đang có (49 việc)

- [x] T20 Tên trước mã, ô chọn có tìm (UI 2.2, 2.3; C1, C2): `NcName`, `NcPicker` áp vào mọi màn hình nêu ở TD mục 5 — done-when: trên site dev các màn So sánh phiên bản, Lập phiếu, Kết quả bấm giờ, So hai lần tính, hai màn Đối soát, Nhật ký, Soạn mới không còn ô gõ mã; tiêu đề quy trình là tên dịch vụ; ghi log
- [x] T21 Soạn mới, trình soạn (UI 3.1, 3.2; L7, G8, L8, G5, G6, G7, G39) — done-when: trên site dev mở `#bs.moi/THU-F002-B` chỉ báo "Còn thiếu: khoa"; `#bs.soan` không tham số hiện danh sách nháp, không có nút gửi; thêm bước không tải lại trang; lỗi hiện cạnh nút, mỗi lỗi một dòng; ghi log
- [x] T22 Các màn duyệt (UI 3.3, 3.4; G12, G14, G24, G36, G37, G38, G42, G43, C6) — done-when: trên site dev Xem của trưởng khoa mở `#tk.xem/<tên>` có Đồng ý/Từ chối; Đồng ý có hộp, ý kiến tùy chọn; quy trình gửi lại hiện "Gửi lại lần 2" kèm lý do ở mọi cấp; các hộp Từ chối, Ban hành, Thu hồi có khối nhận diện; `gd.ds` có cột số quyết định, ngày hiệu lực, đủ bộ lọc; ghi log
- [x] T23 Định mức và bấm giờ (UI 3.6, 3.7; L9, L12, G17, G34, C4, C5, C8) — done-when: trên site dev `#xn.dm` bộ GLU hiện đơn giá hoặc "Chưa có đơn giá" từng dòng; đơn giá có đơn vị; "Xác nhận tất cả" xác nhận được 3 dòng của một bộ THU; phiếu bấm giờ dùng được ở 1024 × 768, nút ≥ 48px; số thập phân dùng dấu phẩy; ghi log
- [x] T24 Tính giá, phương án giá, Hôm nay, so sánh giá (UI 3.8, 3.9, 3.11; L11, G18, G19, G20, G25, G44, G45, T11, C9, C11) — done-when: trên site dev `#tc.tg.kq/<mã>` mở đúng lần tính; nút kiểm số liệu chỉ bật khi đã khóa; danh sách có mã, ngày, người tạo; `#gd.pa` mặc định chỉ "Chờ phê duyệt"; có cột chênh với giá thành; nhãn Cảnh báo mở danh sách cảnh báo; `#tc.nay` chỉ việc của Tài chính; thời gian tải trước/sau của 4 màn chậm ghi vào log
- [x] T25 Toàn bộ `/nc` (UI 2.4–2.7; C3, C7, C10, C12, C13, L10, G23, G47, T12) — done-when: trên site dev danh sách có lọc, sắp xếp, phân trang; `grep -rn -i "server\|SCR-DSK\|Phương sai\|Kiểm ảnh chụp" normcore/public/js/nc_app/` không còn chuỗi hiện lên giao diện (ghi kết quả); `#qt.ts` nhãn tiếng Việt; 500px dùng được ở `tk.dm`, `tc.gia.ss`, `gd.tq` (ảnh chụp); ghi log
- [x] T26 Trình soạn Desk và trình hướng dẫn AI (UI 4; G27, G28, G29, G30, G49) — done-when: trên Desk site dev ô Tìm ra `QT-...` theo mã và tên dịch vụ; menu Thao tác khác tự đóng; chỉ còn một đường tạo quy trình; ô chọn không còn "Tạo …", "Tìm Kiếm Nâng Cao"; bước Nguồn một danh sách; `RT normcore.api.test_procedure_hub` vẫn `OK`; ghi log
- [ ] T27 **Điểm dừng Đợt 2** — done-when: như T19 cho 49 mã của Đợt 2; chờ chủ dự án rà soát và **chốt Q1** rồi mới làm T40

## Đợt 3 — đưa việc đang làm trên Desk lên `/nc` (13 việc; chỉ bắt đầu khi Q1 đã chốt, ASM-NORM115-01)

- [x] T40 Hợp nhất trình soạn, AI soạn dự thảo trên `/nc` (TD mục 5 Đợt 3; T15, T1) — done-when: trên site dev tạo dự thảo AI cho một dịch vụ THU từ `/nc` (provider giả lập ở site test; site dev dùng cấu hình sẵn có), xem và sửa tại chỗ; ghi log
- [x] T41 Bước, nguồn lực, đề xuất AI, phiên bản, tải tệp (T2, G40, T7) — done-when: trên site dev bản nháp do AI tạo gửi được sau khi Chấp nhận/Bỏ hết đề xuất trên `/nc`; gán nguồn lực theo bước; tải PDF/DOCX; ghi log
- [x] T42 Ý kiến hội đồng theo bước (T3) — done-when: trên site dev thành viên ghi ý kiến vào một bước, thư ký thấy và đánh dấu đã xử lý; ghi log
- [x] T43 Tạo, sửa bộ định mức trên `/nc` (T6) — done-when: trên site dev tạo bộ cho dịch vụ THU có quy trình ban hành, thêm/bớt dòng, sửa hao hụt; ghi log
- [x] T44 Tài chính: nạp, chốt số liệu; gợi ý, kịch bản; phương án giá có giá hiện hành (T4, T5, T10) — done-when: trên site dev nạp một tệp mẫu kế toán, xem lỗi ánh xạ, chốt; tạo một kịch bản; phương án hiện giá hiện hành và % thay đổi; ghi log
- [x] T45 Thông báo, việc cần làm, tìm chung, trợ giúp (T9, G11) — done-when: trên site dev người soạn bị từ chối thấy thông báo trên chuông `/nc`; ô tìm ra quy trình theo tên; ghi log
- [x] T46 Kế hoạch T14 `docs/features/NORM-115/ke-hoach-t14.md` — done-when: tệp có danh sách việc của 4 vai, API sẵn có cho từng việc, thứ tự đề xuất; `python3 docs/tools/build_rtm.py docs` in `VAN DE: 0`

## Đợt 4 — kiểm tra và dọn dữ liệu (8 việc)

- [x] T50 Kiểm tra K1, G16, G22, G31 — done-when: mỗi mã có kết luận trong `implementation-log.md` (lỗi thật kèm commit sửa và test; hoặc đúng thiết kế kèm giải thích); lỗi thật có test xanh
- [x] T51 Kiểm tra G46, G50 — done-when: kết quả nạp một tệp Excel thật trên site dev ghi vào log; G50 có danh sách chỗ nghi do tách mục và phần cần người có chuyên môn xét nghiệm đối chiếu
- [ ] T52 Dọn dữ liệu kiểm thử D1, C14 (ASM-NORM115-08) — done-when: chủ dự án đã xác nhận danh sách trên issue; danh sách bản ghi đã xóa ghi vào log; không có thay đổi mã

## Đợt 5 — bỏ hẳn giao diện Frappe khỏi `/nc`

- [x] T61 `/nc` đủ chức năng của Desk, không còn liên kết sang Desk (AMD-NORM115-05) — done-when: `test_norm115_t61.py`, `test_nc_users.py`, `test_nc_form.py` xanh; nhập trên `/nc` đọc và sửa được ở Desk và ngược lại; ghi log
- [x] T62 Bù mọi chức năng Desk còn thiếu trên `/nc` (AMD-NORM115-06) — done-when: `test_nc_data.py` tự so mọi DocType, trường, bộ lọc chuẩn của Desk với `/nc`; `test_norm115_t62_*.py` xanh; ghi log
- [x] T63 Enter để nhập liền tay ở phiếu bấm giờ (như Desk) và form dòng định mức; thử trên trình duyệt bộ hồ sơ nén, thay tệp kế toán, xóa nhiều dòng — done-when: Playwright đạt; test liên quan xanh; ghi log
- [x] T64 (2.1) Phần văn bản bắt buộc còn trống chặn Gửi duyệt, Đồng ý, Thông qua, Ban hành ở máy chủ, `/nc` và trình soạn Desk — done-when: test bốn hành động × 7 phần, Từ chối, "Không có", bước không nguồn lực xanh
- [x] T65 (2.2) Nhãn "Thấp hơn sổ, đã phân bổ gián tiếp" ở `/nc` và báo cáo Desk — done-when: test hàm thuần và báo cáo xanh; golden không đổi
- [x] T66 (N1) Hỏi trước khi rời màn soạn còn nội dung chưa lưu — done-when: Playwright đạt
- [x] T67 (N2) Khung xét nghiệm lưu được; lỗi báo bằng tiếng Việt — done-when: test xanh
- [x] T68 (N3) "Dữ liệu còn thiếu" đúng phạm vi lần tính, luôn có dịch vụ đang lỗi — done-when: test xanh
- [x] T69 (N4) Mỗi thao tác một bước, đúng thứ tự và giai đoạn — done-when: test trên văn bản thật quy trình 1 của 2633/QĐ-BYT xanh
- [x] T70 Test tự động cho việc hỏi trước khi rời màn soạn (N1) — done-when: `test_norm115_nc_leave.py` xanh; bỏ phần hỏi thì test đỏ
- [x] T71 Phần máy chủ của các mục không gấp: N9, N10, N13, N15, N16, N17, N18, L6, C10, C12 (AMD-NORM115-08) — done-when: `test_norm115_t71.py`, `test_norm115_t71_logic.py`, `test_nc_settings.py` xanh
- [x] T72 Phần giao diện: N6, N8, N11, N12, N15, N18, L4, G38, C1, C3, C12, Thông báo, tên gọi — done-when: `test_norm115_nc_small.py` xanh; Playwright đạt
- [x] T73 Tài liệu — done-when: `check_conventions.py`, `build_rtm.py docs` xanh
- [x] T74 Tự thử mục 7 của tệp yêu cầu (G11, G31, G33, G40, T3, T4, T5, T7, N14, N19); sửa lỗi thấy khi thử — done-when: Playwright đạt; `test_norm115_t74_nhap_mau.py`, `test_norm115_nc_small.py` xanh

## Kết thúc

- [ ] T60 Kiểm toàn bộ — done-when: `python3 docs/golden/golden_engine.py && python3 docs/golden/golden_cls.py`, `python3 docs/tools/build_rtm.py docs` (`VAN DE: 0`), `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark` (độ phủ ≥ 90%), `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore'`, `python3 scripts/check_conventions.py` đều xanh; kịch bản đầu cuối của phiếu mục 7 trên dữ liệu THU ghi vào log; có `docs/as-built/NORM-115.md`
