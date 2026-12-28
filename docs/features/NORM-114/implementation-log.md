# NORM-114 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | Commit |
| :-- | :-- | :-- | :-- |
| T01 | `python3 docs/tools/build_rtm.py docs` | `VAN DE: 0` | xem git log |
| T02 | `pytest normcore/tests/unit/test_norm114_personas.py`; `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm114_portal'` | 10 passed; `OK` (6 test) | xem git log |
| T03 | `scripts/with_bench.sh 'bench build --app normcore && ... --module normcore.tests.test_norm114_portal'` | build xong; `OK`; GET /nc khách → redirect `/login?redirect-to=/nc`, đã đăng nhập có `nc-app` | xem git log |
| T13 | `pytest normcore/tests/unit/test_norm114_no_override.py` | 4 passed (whitelist thêm `core/nc_personas.py`, ghi ASM-NORM114-10) | xem git log |
| T04 (một phần) | Playwright 1366×768 qua `with_bench.sh` (server `bench serve` + user NC Department Head + NC Finance) | `#chon`, `#ban-do` hiện đúng; thanh trên theo vai; chưa kiểm user một vai và Administrator trên trình duyệt | xem git log |
| T05 (một phần) | cùng cách | `bs.viec`, `bs.ds`, `tk.duyet`, `tk.rs` mở được, gọi API không lỗi (site test rỗng nên hiện trạng thái rỗng). Chỉ có lỗi 404 socket.io của server dev, không liên quan. Chưa có `bs.moi`, `bs.soan`, `tk.ss` | xem git log |
