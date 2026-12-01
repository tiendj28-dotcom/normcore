# NORM-100 — Email Account gửi đi mặc định và email cho từng bước duyệt (thiết kế kỹ thuật)

Nguồn: issue NORM-100 (ISSUE-07, hạng mục H-03 của biên bản nghiệm thu, mức Trung bình). Đối chiếu: `srs.md` FR-NOTI-001, FR-NOTI-002, FR-NOTI-003, FR-WF-001..013, FR-PRICE-003..005; `test-cases.md` TC-NOTI-01; ASM-002-14 (FEAT-002), ASM-007-01 (FEAT-007), NORM-94 mục 1.2 (H-03 xếp vào việc vận hành) và YC-10 (`notify.close_for_doc`); As-Built FEAT-002, FEAT-007, FEAT-027, NORM-94.

Giả định: `docs/decisions/assumptions/NORM-100.md` (ASM-NORM100-01..07). Không có DocType mới, không đổi data-model, không có AMD. Không chạm công thức giá, `docs/golden/`.

## 1. Hiện trạng (đã khảo sát mã trên `origin/develop` b255cce, Frappe v15.128 của bench dev)

- `core/notify.notify` tạo Notification Log (Alert) và gọi `_email` → `send_notification_email` của Frappe (ASM-002-14). Lỗi gửi bị `try/except` nuốt và ghi Error Log.
- Nhưng khi site không có Email Account gửi đi, `frappe.sendmail` → `QueueBuilder.get_outgoing_email_account` → `EmailAccount.find_outgoing(_raise_error=True)` gọi `frappe.throw("Please setup default outgoing Email Account…")`. `frappe.throw` ghi vào `message_log` **trước** khi ném lỗi, nên dù `_email` bắt lỗi, người bấm nút duyệt vẫn thấy hộp "Vui lòng cấu hình Tài khoản Email đi mặc định" ở mỗi bước. Đây là triệu chứng của issue.
- Thông báo trong ứng dụng đã có cho mọi bước chuyển trạng thái cần người xử lý:
  - Quy trình (`api/procedure_workflow._after_action`): Gửi duyệt → trưởng khoa; Đồng ý → NC Council Member; Thông qua → NC Director; Ban hành → người soạn; Từ chối → người soạn; Thu hồi → người soạn; nhắc hạn `send_approval_reminders`.
  - Phương án giá (`api/price_proposal.apply_action`): Gửi duyệt → trưởng các khoa có dòng; khoa cuối cùng xác nhận → NC Director; Phê duyệt → người lập; Từ chối → người lập.
- Liên kết trong email do `frappe.utils.get_url_to_form` dựng từ `host_name` của site (hoặc host của request nếu không đặt). HTTPS và tên miền là cấu hình site (H-01).
- Frappe đọc sẵn cấu hình SMTP từ `site_config.json` (`mail_server`, `mail_port`, `mail_login`, `mail_password`, `use_tls`, `use_ssl`, `auto_email_id`, `email_sender_name`) qua `EmailAccount.find_from_config`, nhưng không tạo bản ghi Email Account nên không thấy trên Desk và không gán được cho Email Queue.

## 2. Phạm vi

### 2.1 Dev làm (nhánh `feat/NORM-100-email-gui-di`, một PR)

| Mã | Việc | Mục |
| :-- | :-- | :-- |
| A | Đồng bộ Email Account gửi đi mặc định từ `site_config.json` (bí mật chỉ nằm ở site, không ở repo), chạy ở `after_migrate`, idempotent, không làm hỏng migrate | 3.1 |
| B | `_email` kiểm tài khoản gửi đi trước khi gọi `send_notification_email`: không có thì bỏ qua yên lặng (một Error Log), không có hộp thông báo cho người dùng | 3.2 |
| C | Hàm kiểm tình trạng `email_setup.status()` cho người vận hành và QA (tài khoản, `host_name` HTTPS, scheduler, Email Queue lỗi) | 3.3 |
| D | Test tích hợp: mỗi bước chuyển trạng thái của quy trình và phương án giá tạo đúng một email (Email Queue) đến đúng người, liên kết `https://<tên miền>/app/<doctype>/<tên>`, không có Email Queue lỗi | 4 |

### 2.2 Việc của người vận hành (không làm trong PR; ghi vào As-Built)

| Việc | Lệnh |
| :-- | :-- |
| Đặt SMTP do chủ dự án cung cấp vào site (không commit) | `bench --site <site> set-config mail_server <smtp>`; `set-config mail_port 587`; `set-config use_tls 1`; `set-config mail_login <tài khoản>`; `set-config mail_password '<mật khẩu>'`; `set-config auto_email_id <địa chỉ gửi>`; `set-config email_sender_name "NormCore"` |
| Tạo/cập nhật Email Account | `bench --site <site> migrate` (hoặc `bench --site <site> execute normcore.core.email_setup.ensure_outgoing_account`) |
| Xóa mật khẩu khỏi site_config sau khi đồng bộ (tùy chọn, ASM-NORM100-03) | `bench --site <site> set-config mail_password ''` — Email Account vẫn giữ mật khẩu đã mã hóa |
| Liên kết HTTPS, tên miền | `set-config host_name https://<tên miền>` (H-01, NORM-94 mục 1.2) |
| Bật scheduler để Email Queue được gửi | `bench --site <site> enable-scheduler` |
| Kiểm | `bench --site <site> execute normcore.core.email_setup.status` → mọi mục `ok: true` |

### 2.3 Không làm

- Không thêm DocType, không thêm trường NC Settings: cấu hình SMTP dùng khóa chuẩn của Frappe trong `site_config.json` (ASM-NORM100-01).
- Không đổi người nhận, tiêu đề, chống trùng của thông báo (ASM-007-01, YC-10 giữ nguyên). Không thêm thông báo cho bước "Ghi nhận phê duyệt cấp có thẩm quyền" của phương án giá (người thao tác chính là người lập, không có ai chờ xử lý — FR-NOTI-001 chỉ đòi khi bản ghi "chuyển đến bước cần người xử lý").
- Không tự viết mẫu thư: dùng mẫu `new_notification` của Frappe như ASM-002-14.
- Không gửi email thật trong test: test chạy với `mute_emails` của bench test (Email Queue vẫn được tạo, không mở kết nối SMTP).

## 3. Thiết kế

### 3.1 A — `normcore/core/email_setup.py` (mới)

```text
ACCOUNT_NAME = "NormCore"            # tên mặc định khi site_config không có email_sender_name; bản ghi của app nhận diện bằng tên (ASM-NORM100-02)

def account_spec(conf: dict) -> dict | None      # thuần, không gọi frappe
def ensure_outgoing_account() -> str             # after_migrate; trả "skipped" | "created" | "updated" | "unchanged" | "kept" | "error"
def status() -> dict                             # mục 3.3
```

**`account_spec(conf)`** — hàm thuần (pytest không cần site):
- `conf.get("mail_server")` rỗng → `None` (site chưa cấu hình; không làm gì).
- Trả dict trường Email Account:
  - `email_account_name` = `conf.email_sender_name` hoặc `"NormCore"`.
  - `email_id` = `conf.auto_email_id` hoặc `conf.mail_login`; không có cả hai hoặc không phải địa chỉ email hợp lệ (`frappe.utils.validate_email_address` không dùng được trong hàm thuần → kiểm bằng biểu thức `^[^@\s]+@[^@\s]+\.[^@\s]+$`) → ném `ValueError("Thiếu auto_email_id/mail_login hợp lệ")`.
  - `smtp_server` = `mail_server`; `smtp_port` = `int(mail_port)` nếu có, mặc định 587 khi `use_tls`, 465 khi `use_ssl`, 25 khi không có cả hai.
  - `use_tls` = `cint(use_tls)`; `use_ssl_for_outgoing` = `cint(use_ssl)`; cả hai cùng bật → `ValueError("Chỉ bật một trong use_tls, use_ssl")`.
  - `login_id` = `mail_login` nếu khác `email_id`, ngược lại `None`; `login_id_is_different` = 1 khi khác.
  - `no_smtp_authentication` = `cint(disable_mail_smtp_authentication)`.
  - `password` = `mail_password` hoặc `None`. Không có mật khẩu và có xác thực → `awaiting_password = 1`.
  - Cố định: `enable_outgoing = 1`, `default_outgoing = 1`, `enable_incoming = 0`, `service = ""`, `auth_method = "Basic"`, `always_use_account_email_id_as_sender = 1`, `always_use_account_name_as_sender_name = 1`.

**`ensure_outgoing_account()`** — đăng ký `after_migrate` qua `normcore/hook_registry/NORM-100.json` (theo NORM-60, không sửa `hooks.py`):
1. `spec = account_spec(frappe.conf)`; `None` → `"skipped"`. `ValueError` → `frappe.log_error(title="NORM-100: cấu hình email gửi đi không hợp lệ")`, trả `"error"`.
2. Đã có Email Account khác (tên ≠ `spec.email_account_name`) với `enable_outgoing = 1, default_outgoing = 1` → `"kept"`: người vận hành đã tự cấu hình trên Desk; không đè (ASM-NORM100-02).
3. Chưa có bản ghi tên `email_account_name` → tạo mới với `spec`; đã có → so từng trường của `spec` trừ `password`; khác thì cập nhật (`"updated"`), giống thì `"unchanged"`. `password` chỉ đặt khi `spec.password` khác rỗng (để xóa `mail_password` khỏi site_config sau đó không làm mất mật khẩu, ASM-NORM100-03). Mật khẩu lưu bằng trường Password của Frappe (mã hóa bằng `encryption_key` của site, bảng `__Auth`), không bao giờ ghi log hay trả về.
4. `insert/save(ignore_permissions=True)`. Frappe kiểm kết nối SMTP khi lưu (`validate_smtp_conn`); lỗi (mạng, sai mật khẩu) → bắt, `frappe.db.rollback` phần Email Account, `frappe.log_error(title="NORM-100: không lưu được Email Account gửi đi")` (không có mật khẩu trong nội dung), trả `"error"`. **Không bao giờ ném lỗi ra ngoài** — migrate và deploy staging không được hỏng vì SMTP.
5. Sau khi lưu: `frappe.cache.delete_value("outgoing_email_account")` để `find_outgoing` (có cache) thấy tài khoản mới.

### 3.2 B — `core/notify._email`

Trước `send_notification_email(log)`:

```python
from frappe.email.doctype.email_account.email_account import EmailAccount
if not EmailAccount.find_outgoing():          # không raise; trả dummy khi mute_emails
    _log_no_account_once()
    return
```

- `_log_no_account_once()`: một Error Log "NORM-100: chưa có Email Account gửi đi; thông báo chỉ hiện trong ứng dụng" cho mỗi request/job (`frappe.flags.normcore_no_outgoing_logged`), không phải một log cho mỗi người nhận.
- Giữ `try/except` cũ cho lỗi khác. Thêm: sau khi bắt lỗi, bỏ khỏi `frappe.message_log` các thông điệp do lần gửi đó thêm vào (ghi độ dài `message_log` trước khi gọi, cắt về độ dài đó trong `except`) — người duyệt không thấy hộp lỗi email; thao tác duyệt vẫn thành công (FR-NOTI-002 là Should, ASM-002-14).
- Thông báo trong ứng dụng (FR-NOTI-001) và việc chờ (FR-NOTI-003) không đổi.

### 3.3 C — `email_setup.status()`

Không whitelisted (chạy bằng `bench execute`, ASM-NORM100-04). Trả:

```json
{
  "outgoing_account": {"ok": true, "name": "NormCore", "email_id": "...", "from_site_config": false},
  "host_name": {"ok": true, "value": "https://normcore.benhvien.vn"},
  "scheduler": {"ok": true},
  "email_queue_errors": {"ok": true, "count": 0, "since": "<7 ngày trước>"},
  "ok": true
}
```

- `outgoing_account.ok`: `EmailAccount.find_outgoing()` trả bản ghi thật (không phải dummy khi muted).
- `host_name.ok`: `frappe.conf.host_name` bắt đầu bằng `https://` và phần host không phải địa chỉ IP (kiểm bằng `ipaddress.ip_address` trên hostname; IP → `false`). Phần này tách thành hàm thuần `link_base_ok(host_name) -> bool`.
- `scheduler.ok`: `not frappe.utils.scheduler.is_scheduler_disabled()`.
- `email_queue_errors`: đếm `Email Queue` `status = "Error"` tạo trong 7 ngày.
- Không bao giờ trả mật khẩu.

## 4. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR |
| :-- | :-- | :-- | :-- |
| 1 | `account_spec({})` = `None`; với `mail_server`, `mail_login`, `mail_password`, `use_tls=1` → dict có `enable_outgoing=1`, `default_outgoing=1`, `smtp_port=587`, `password` = giá trị vào; `use_tls` và `use_ssl` cùng bật → `ValueError`; thiếu email hợp lệ → `ValueError` | — (H-03) | FR-NOTI-002 |
| 2 | Site có `mail_server` (patch `frappe.conf`, SMTP giả không kiểm kết nối vì `in_test`) → `ensure_outgoing_account()` = `"created"`; gọi lần hai = `"unchanged"`; đổi `mail_port` = `"updated"`; Email Account có `default_outgoing=1`; `get_password("password")` đúng; đọc `frappe.get_doc` dạng dict không lộ mật khẩu rõ | — (H-03) | FR-NOTI-002 |
| 3 | Đã có Email Account mặc định khác → `"kept"`, không tạo thêm bản ghi; không có `mail_server` → `"skipped"`; lỗi lưu (patch `insert` ném lỗi) → `"error"`, có Error Log, không ném ra ngoài | — (H-03) | FR-NOTI-002 |
| 4 | `grep -rn "mail_password\|smtp_password" normcore/ docs/` không có giá trị mật khẩu nào (chỉ tên khóa); không có `site_config.json` trong repo | — (H-03) | NFR-SEC (bí mật ngoài repo) |
| 5 | Không có Email Account gửi đi (patch `EmailAccount.find_outgoing` → `None`): Gửi duyệt một quy trình thành công; trưởng khoa có Notification Log (TC-NOTI-01 giữ nguyên); `frappe.message_log` không có thông điệp "outgoing Email Account"; đúng một Error Log NORM-100 cho request đó; không có Email Queue mới | TC-NOTI-01 | FR-NOTI-001, FR-NOTI-002 |
| 6 | Có tài khoản (mute_emails, `host_name = "https://normcore.example.vn"`): Gửi duyệt quy trình → đúng một Email Queue mới, người nhận = email trưởng khoa của khoa quy trình; nội dung chứa `https://normcore.example.vn/app/nc-clinical-procedure/<tên>` | TC-NOTI-01 | FR-NOTI-001, FR-NOTI-002 |
| 7 | Đi hết luồng quy trình: Đồng ý → email đến mọi NC Council Member đang bật; Thông qua → mọi NC Director; Ban hành → người soạn; nhánh Từ chối → người soạn. Mỗi bước: người nhận đúng tập hợp mong đợi (so bằng `assertEqual` trên tập email), không thừa không thiếu | TC-NOTI-01 | FR-NOTI-001, FR-NOTI-002, FR-WF-001..004 |
| 8 | Đi hết luồng phương án giá (2 khoa): Gửi duyệt → email đến trưởng 2 khoa; khoa thứ nhất xác nhận → không có email mới; khoa thứ hai xác nhận → NC Director; Phê duyệt → người lập; nhánh Từ chối → người lập. Liên kết `https://normcore.example.vn/app/nc-price-proposal/<tên>` | TC-NOTI-01 | FR-NOTI-001, FR-NOTI-002, FR-PRICE-003..005 |
| 9 | Sau mỗi kịch bản 6–8: không có Email Queue `status = "Error"` tạo trong test | TC-NOTI-01 | FR-NOTI-002 |
| 10 | `link_base_ok("https://normcore.benhvien.vn")` = True; `"http://normcore.benhvien.vn"`, `"https://112.213.88.40:8100"`, `""` = False. `status()` có đủ khóa ở mục 3.3, không có khóa `password` | — (H-03) | FR-NOTI-002 |
| 11 | Toàn bộ test hiện có xanh (gồm `test_home.py` TC-NOTI-01, `core/test_notify.py`, YC-10 của NORM-94) | TC-NOTI-01 | — |

Nghiệm thu trên máy nghiệm thu (người vận hành, sau khi merge và làm mục 2.2): `status()` trả `ok: true`; gửi duyệt một quy trình thật → trưởng khoa nhận email, bấm liên kết mở đúng quy trình qua HTTPS tên miền; Email Queue không có bản ghi lỗi. Ghi kết quả vào As-Built.

## 5. Giả định và rủi ro

Xem `docs/decisions/assumptions/NORM-100.md`. Rủi ro:
- SMTP của chủ dự án chặn cổng 587 từ máy chủ → `ensure_outgoing_account` trả `"error"`, migrate vẫn xong; người vận hành xem Error Log và `status()`.
- Nhà cung cấp email (Gmail, Microsoft 365) cần mật khẩu ứng dụng hoặc OAuth: ngoài phạm vi; Basic + mật khẩu ứng dụng là đủ.
- Frappe v16 (ASM-NORM94-01): `EmailAccount.find_outgoing`, `find_from_config` có ở cả v15 và v16; Dev kiểm lại trên bench và ghi vào implementation-log.
