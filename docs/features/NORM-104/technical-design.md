# NORM-104 — H-06: đổi Thư ký Hội đồng trong NC Settings (thiết kế kỹ thuật)

Nguồn: NORM-104 (ISSUE-11, hạng mục H-06 của biên bản nghiệm thu, đã liệt kê ở `docs/features/NORM-94/technical-design.md` mục 1.2 là "dữ liệu site"). Đối chiếu: FR-WF-004, FR-NOTI-001, `data-model.md` 3.1 (NC Settings), 5.1, AMD-007-01, ASM-002-04, As-Built FEAT-007, NORM-94 (YC-10).

Giả định: `docs/decisions/assumptions/NORM-104.md` (ASM-NORM104-01..03). Không có AMD, CF, DEF mới. Không chạm `docs/golden/`, không có công thức.

## 1. Hiện trạng (đã khảo sát mã trên `origin/develop` `b255cce`)

| Điểm | Mã | Kết luận |
| :-- | :-- | :-- |
| Ai thao tác bước hội đồng | `api/procedure_workflow.py::_actor_error`, trạng thái "Chờ hội đồng thẩm định": phải có vai trò NC Council Member **và** `user == NC Settings.council_secretary` | Đang đặt `Administrator` → chỉ Administrator "Thông qua"/"Từ chối" được; thư ký thật không làm được |
| Ai nhận thông báo "chờ hội đồng thẩm định" | `_recipients(WAIT_COUNCIL)` = `_users_with_role("NC Council Member")` (User bật, bỏ Administrator, Guest); `core/notify.notify` cũng bỏ Administrator | Administrator **không bao giờ** nhận thông báo cấp hội đồng; thư ký nhận khi có vai trò NC Council Member (ASM-002-04: thông báo gửi mọi Council Member, danh sách việc chỉ của thư ký) |
| Kiểm khi lưu NC Settings | `nc_settings.py::validate`: `council_secretary` phải có vai trò NC Council Member | Tài khoản thư ký phải được gán vai trò trước khi đặt vào NC Settings |
| Quyền đọc quy trình của thư ký | NC Council Member: `read` trên NC Clinical Procedure, không thuộc vai trò giới hạn theo khoa | Thư ký đọc được quy trình mọi khoa, không cần User Permission NC Department |

→ **Không cần sửa mã sản phẩm.** Lỗi ở biên bản là cấu hình site (`council_secretary = Administrator`): thông báo không đến ai có thể thao tác, người thao tác duy nhất là Administrator.

## 2. Phạm vi

### 2.1 Dev (một nhánh `feat/NORM-104-thu-ky-hoi-dong`, một PR)

Thêm test hồi quy khóa hành vi mà tiêu chí nghiệm thu dựa vào (chưa có assertion nào kiểm Administrator không nhận thông báo, và thành viên hội đồng không phải thư ký bị chặn):

- `normcore/api/test_procedure_workflow.py`, lớp `TestApplyAction`, test mới `test_H06_thu_ky_rieng_nhan_thong_bao_va_thao_tac`. Dùng sẵn `WorkflowBase` (`self.sec` là thư ký, `self.member` là Council Member khác). Kiểm:
  1. Sau `to_council()`: `_notified(self.sec, self.name)` đúng; `frappe.get_all("Notification Log", {"for_user": "Administrator", "document_name": self.name})` rỗng.
  2. `self.act(self.member, "Thông qua")` ném `frappe.ValidationError` hoặc `frappe.PermissionError` (cùng cách `test_chua_cau_hinh_thu_ky`); trạng thái giữ "Chờ hội đồng thẩm định".
  3. `self.act("Administrator", "Thông qua")` cũng bị chặn khi thư ký là `self.sec` (Administrator có mọi vai trò nhưng không phải thư ký); trạng thái giữ nguyên.
  4. `self.act(self.sec, "Thông qua")` → "Chờ ban hành".
- Test đi qua đường thật `apply_action`. Không sửa test cũ, không sửa mã sản phẩm. Nếu test đỏ thì đó là lỗi mã thật: ghi vào implementation-log, sửa tối thiểu trong `procedure_workflow.py` và báo trong PR.

### 2.2 Người vận hành (không thuộc PR; agent không có quyền vào site nghiệm thu, CLAUDE.md mục 3)

Runbook mục 4. Thực hiện sau khi PR merge hoặc độc lập (không phụ thuộc mã mới).

### 2.3 Không làm

- Không đổi `_recipients` sang chỉ gửi thư ký: ASM-002-04, TC-WF-01 (`test_TC_WF_01_luong_bon_trang_thai_va_thong_bao` kiểm cả `self.member` nhận) đang khóa hành vi "mọi Council Member nhận". Tiêu chí của NORM-104 chỉ đòi thư ký nhận và Administrator không nhận — đã thỏa.
- Không thêm dữ liệu demo `thuky.hd@anbinh.demo` vào fixtures/patch: dữ liệu người dùng là của site, không phải của app (ASM-NORM104-02).
- Không đổi DocType, quyền, workflow fixture.

## 3. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR | Cách kiểm |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Quy trình sang "Chờ hội đồng thẩm định": thư ký (`council_secretary`) có Notification Log của bản ghi; Administrator không có | TC-WF-01 (mở rộng) | FR-NOTI-001, FR-WF-004 | Test 2.1 ý 1 (Dev); runbook bước 5 (site) |
| 2 | Council Member không phải thư ký, và Administrator, không "Thông qua" được ở cấp hội đồng | TC-WF-01 | FR-WF-004 (AMD-007-01) | Test 2.1 ý 2, 3 |
| 3 | Thư ký "Thông qua" được → "Chờ ban hành" | TC-WF-01 | FR-WF-004 | Test 2.1 ý 4; runbook bước 6 |
| 4 | Toàn bộ test cũ xanh | — | — | `run-tests --app normcore` |

## 4. Runbook cho người vận hành (site nghiệm thu)

Thay `<site>` bằng tên site. Tài khoản demo `thuky.hd@anbinh.demo`; bản thật thay bằng tài khoản thư ký của bệnh viện.

1. Tạo/kiểm người dùng: Desk → User `thuky.hd@anbinh.demo`, Enabled, User Type "System User", đặt mật khẩu, gán vai trò **NC Council Member** (chỉ vai trò này là đủ; không cần User Permission NC Department).
2. Desk → Cài đặt Normcore (NC Settings) → "Thư ký hội đồng" = `thuky.hd@anbinh.demo` → Lưu. Báo lỗi "Thư ký hội đồng phải là người dùng có vai trò NC Council Member" nghĩa là bước 1 chưa gán vai trò.
   Dòng lệnh tương đương: `bench --site <site> execute frappe.db.set_single_value --args '["NC Settings", "council_secretary", "thuky.hd@anbinh.demo"]'` (bỏ qua kiểm vai trò; chỉ dùng khi đã chắc bước 1).
3. Quy trình QT-AB-XN-GLU-AB-XN-v2 đang ở "Chờ hội đồng thẩm định": thông báo cũ đã gửi lúc chuyển trạng thái, không gửi lại. Để chạy lại bước Hội đồng có thông báo mới: thư ký (hoặc Administrator trước khi đổi) "Từ chối" kèm lý do "Chạy lại bước hội đồng theo H-06" → Nháp; người soạn "Gửi duyệt"; trưởng khoa "Đồng ý". Nếu chỉ cần thư ký thao tác (không cần kiểm lại thông báo), bỏ qua bước này.
4. Đăng nhập `thuky.hd@anbinh.demo`.
5. Kiểm: chuông thông báo có "QT-AB-XN-GLU-AB-XN-v2: chờ hội đồng thẩm định"; đăng nhập Administrator không có thông báo này.
6. Thư ký mở quy trình → "Thông qua" → trạng thái "Chờ ban hành", NC Director nhận thông báo.
7. Ghi kết quả (ảnh chụp bước 5, 6) vào bình luận NORM-104.

## 5. Rủi ro

- Thư ký thiếu vai trò NC Council Member mà đặt bằng dòng lệnh (bỏ `validate`) → không ai thao tác được cấp hội đồng. Runbook bước 1 trước bước 2.
- Email (H-03) chưa cấu hình thì chỉ có thông báo trong ứng dụng (ASM-002-14) — đủ cho tiêu chí.
