# NORM-114 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | Commit |
| :-- | :-- | :-- | :-- |
| T01 | `python3 docs/tools/build_rtm.py docs` | `VAN DE: 0` | xem git log |
| T02 | `pytest normcore/tests/unit/test_norm114_personas.py`; `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm114_portal'` | 10 passed; `OK` (6 test) | xem git log |
| T03 | `scripts/with_bench.sh 'bench build --app normcore && ... --module normcore.tests.test_norm114_portal'` | build xong; `OK`; GET /nc khách → redirect `/login?redirect-to=/nc`, đã đăng nhập có `nc-app` | xem git log |
| T13 | `pytest normcore/tests/unit/test_norm114_no_override.py` | 4 passed (whitelist thêm `core/nc_personas.py`, ghi ASM-NORM114-10) | xem git log |
| T04 (một phần) | Playwright 1366×768 qua `with_bench.sh` (server `bench serve` + user NC Department Head + NC Finance) | `#chon`, `#ban-do` hiện đúng; thanh trên theo vai; chưa kiểm user một vai và Administrator trên trình duyệt | xem git log |
| T05 (một phần) | cùng cách | `bs.viec`, `bs.ds`, `tk.duyet`, `tk.rs` mở được, gọi API không lỗi (site test rỗng nên hiện trạng thái rỗng). Chỉ có lỗi 404 socket.io của server dev, không liên quan. Chưa có `bs.moi`, `bs.soan`, `tk.ss` | xem git log |
| T13 (kiểm phạm vi diff, một lần, ASM-NORM114-13) | `git fetch origin develop && git diff --name-only origin/develop...HEAD` | 39 tệp, toàn bộ trong danh sách cho phép (docs/features/NORM-114, docs/decisions, architecture/design/ux-foundations, rtm, verification-report, `normcore/www/nc.*`, `nc_app/**`, `api/nc_portal.py`, `core/nc_personas.py`, `vi.d/NORM-114.csv`, `test_norm114_*`); không có `hooks.py`, `normcore.css`, `.js` Desk, DocType, fixtures, patches | xem git log |
| T13 (test) | `pytest normcore/tests/unit/test_norm114_no_override.py` | 3 passed, không skip | xem git log |
| T09/T08/T12 (một phần) | Playwright qua `with_bench.sh` | `tc.nay` hiện 5 ô số bước chuỗi + việc chờ với user NC Finance; `ks.nk`, `gd.tq` với user không giữ vai tương ứng hiện đúng trạng thái "Không có quyền" (chưa kiểm với NC Auditor/NC Director) | xem git log |
| T09/T10/T11 (một phần) | Playwright qua `with_bench.sh` | `NcReport` (báo cáo chỉ đọc): `tc.tg.thieu`, `tv.thieu`, `tc.ds.cp`, `tc.ds.vc`, `tc.tg.ss`, `nl.hs` — 4 màn đầu mở được với user NC Finance, cột đúng theo báo cáo Desk, site test rỗng nên hiện trạng thái rỗng; chưa kiểm với dữ liệu thật | xem git log |
| T05/T08 (một phần) | Playwright qua `with_bench.sh` | `tk.duyet` (lọc trạng thái Chờ trưởng khoa), `tk.ss` mở được; `hd.td`, `gd.qd` dùng chung `TkApprove` (Thông qua; Ban hành có hộp số quyết định, ngày hiệu lực) — `hd.td` với user không giữ vai hiện đúng "Không có quyền"; chưa chạy thao tác Ban hành/Thông qua thật vì site test chưa có quy trình ở các trạng thái này | xem git log |
| T07/T09/T11/T12 (một phần) | Playwright qua `with_bench.sh` | `NcList` (danh sách chỉ đọc qua `frappe.client.get_list`, sửa ở Desk): `xn.ht`, `nl.tb`, `nl.mh`, `vb.dm`, `qt.mau`, `tc.dv.ts`, `tc.dv.sl`. Kiểm mở được `tc.dv.ts`, `tc.dv.sl` với user NC Finance (rỗng); chưa có thao tác ghi trong `/nc` cho các màn này | xem git log |
