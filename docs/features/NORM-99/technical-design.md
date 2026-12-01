# NORM-99 — Đặt ngôn ngữ hệ thống tiếng Việt (H-04, thiết kế kỹ thuật)

Nguồn: issue NORM-99 (ISSUE-06, mức Trung bình, hạng mục H-04 của biên bản nghiệm thu đính kèm NORM-94). Đối chiếu: `srs.md` NFR-USE-001 ("100% nhãn, thông báo và tệp xuất bằng tiếng Việt", Must), NFR-LOC-001; CLAUDE.md mục 4 (chuỗi giao diện qua `_()`, bản dịch `normcore/translations/`); ASM-NORM86-01, ASM-NORM94-10 (trước đây coi ngôn ngữ là cấu hình site); DEF-NORM94-01 (site nghiệm thu chạy Frappe v16, bench dev v15).

Giả định và quyết định: `docs/decisions/assumptions/NORM-99.md` (ASM-NORM99-01..05). Không có AMD (không đổi DocType, ADR, UX), không có DEF.

Không đụng công thức, tiền, golden. Không thêm DocType, không đổi quyền.

## 1. Hiện trạng (đã khảo sát)

| Điểm | Hiện trạng | Nguồn |
| :-- | :-- | :-- |
| Ngôn ngữ site nghiệm thu | `System Settings.language = en` → trang đăng nhập hiện "Password", "Continue" | Issue NORM-99 |
| Mã normcore | Không có chỗ nào đặt `language`, `app_name`; không có `before_request` (dòng 286 `hooks.py` đang là chú thích) | `grep -rn language normcore/` |
| Thứ tự chọn ngôn ngữ cho **khách** (chưa đăng nhập) | `frappe.translate.get_language`: (1) `_lang` trên URL, (2) cookie `preferred_language`, (3) **tiêu đề `Accept-Language` của trình duyệt**, (4) cuối cùng mới đến ngôn ngữ hệ thống. Giống nhau ở v15.127 (bench dev) và nhánh `version-16` | `frappe/translate.py:33-80` |
| Hệ quả | Chỉ đặt `language = vi` **chưa đủ**: trình duyệt gửi `Accept-Language: en-US,en` (Windows/Chrome tiếng Anh, Playwright mặc định) vẫn thấy trang đăng nhập tiếng Anh | như trên |
| Bản dịch Frappe v15 | Mọi chuỗi của `www/login.html`, `login.js`, `login.py`, `update-password.html`, email `password_reset`, `login_with_email_link`, `new_user` đã có trong `frappe/locale/vi.po` | đối chiếu bằng script, 01/12/2026 |
| Bản dịch Frappe v16 | Trang đăng nhập v16 đổi giao diện (nút "Continue", "Sign In", "Forgot password?", thước độ mạnh mật khẩu…): **35 chuỗi chưa có bản dịch** trong `frappe/locale/vi.po` nhánh `version-16` (bảng mục 2.4) | GitHub `frappe/frappe@version-16`, 01/12/2026 |
| Tên ứng dụng trên trang đăng nhập | `login.py`: `app_name = Website Settings.app_name or System Settings.app_name or _("Frappe")`; `vi.po` dịch "Frappe" thành **"sinh tố"** → tiêu đề "Đăng nhập vào sinh tố" nếu `app_name` trống | `frappe/www/login.py:52` |
| Tiêu đề tab trang đăng nhập | `login.py` đặt `context["title"] = "Login"`; `base.html` in `<title>{{ title | striptags }}</title>` **không qua `_()`** → tab luôn "Login" ở cả v15, v16 | `frappe/www/login.py:45`, `templates/base.html:13` |
| Site test `normcore.test` (bench dev) | Đã có `lang = vi` → test hiện có không đổi hành vi khi patch chạy | `frappe.db.get_default("lang")` |

## 2. Thiết kế

### 2.1 Hàm đặt ngôn ngữ site — `normcore/core/site_locale.py` (mới)

Phụ thuộc `frappe` (là cấu hình site, không phải logic nghiệp vụ), mỏng, có test tích hợp.

```python
SITE_LANGUAGE = "vi"
APP_NAME = "Normcore"

def ensure_site_language() -> dict:
    """H-04: đặt ngôn ngữ hệ thống tiếng Việt. Trả {"language": (cũ, mới), "app_name": (cũ, mới)} để ghi log."""
```

Việc làm, theo thứ tự:
1. `Language` "vi" tồn tại và `enabled = 1` (bật nếu đang tắt; không tạo mới nếu thiếu — thiếu thì `frappe.throw` tiếng Việt "Thiếu ngôn ngữ vi trên site").
2. `System Settings.language` khác `"vi"` → `frappe.db.set_single_value("System Settings", "language", "vi")` và `frappe.translate.set_default_language("vi")` (đặt `defaults.lang`, như `SystemSettings.set_defaults` làm khi lưu form).
3. `Website Settings.app_name` **và** `System Settings.app_name` đều trống → `System Settings.app_name = "Normcore"` (ASM-NORM99-03). Có giá trị thì giữ.
4. Xóa cache: `frappe.cache.delete_value("system_settings")`, `frappe.clear_cache()` (bản dịch, `get_system_settings` của v16 đọc cache).

Không dùng `get_single("System Settings").save()`: bản lưu đầy đủ chạy `validate` của mọi trường (mật khẩu, phiên…) và có thể lỗi trên site có dữ liệu cũ; chỉ ghi hai trường cần ghi.

Không đổi `User.language` của người dùng hiện có (ASM-NORM99-04).

### 2.2 Patch và cài mới

- Patch `normcore/patches/set_system_language_vi.py`, `execute()` gọi `site_locale.ensure_site_language()` và in kết quả. Khai báo cuối mục `[post_model_sync]` của `normcore/patches.txt`. Patch chạy **một lần** mỗi site (Patch Log) → sau đó quản trị viên đổi lại ngôn ngữ trên System Settings thì migrate sau không ghi đè (đảo ngược được, ASM-NORM99-01).
- Site cài mới: `install-app` đánh dấu mọi patch đã chạy mà không chạy → thêm `normcore.core.site_locale.ensure_site_language` vào `after_install` qua tệp `normcore/hook_registry/NORM-99.json` (không sửa danh sách `after_install` gốc trong `hooks.py`).

### 2.3 Khách dùng ngôn ngữ hệ thống — hook `before_request`

`frappe.app.init_request` chạy `HTTPRequest.set_lang()` (gọi `get_language`) **trước** các hook `before_request` → hook ghi đè được `frappe.local.lang`.

```python
def guest_language():
    """H-04, NFR-USE-001: khách chưa tự chọn ngôn ngữ thì dùng ngôn ngữ hệ thống, không theo Accept-Language."""
```

Quy tắc (ASM-NORM99-02):

| Điều kiện | `frappe.local.lang` |
| :-- | :-- |
| `frappe.session.user != "Guest"` | Không đổi (ngôn ngữ của User, rồi System Settings — hành vi Frappe) |
| Khách, URL có `_lang` hợp lệ | Không đổi (người dùng tự chọn) |
| Khách, có cookie `preferred_language` thuộc ngôn ngữ đang bật | Không đổi (người dùng tự chọn bằng bộ chọn ngôn ngữ của website) |
| Khách, còn lại (chỉ có `Accept-Language` hoặc không có gì) | `frappe.get_system_settings("language") or frappe.db.get_default("lang") or "en"` |
| Không có `frappe.local.request` (job nền, CLI, test không request), hoặc `OPTIONS` | Không làm gì |

Đăng ký: mở rộng sổ hook NORM-60:
- `normcore/core/hook_registry.py`: thêm `"before_request"` vào `LIST_KEYS`, cập nhật docstring.
- `normcore/hooks.py`: thêm một dòng `before_request = _reg["before_request"]` cạnh `before_migrate = _reg["before_migrate"]` (đúng cách NORM-60 đã làm cho `before_migrate`); không xóa dòng chú thích 286.
- `normcore/hook_registry/NORM-99.json`:
  ```json
  {"after_install": ["normcore.core.site_locale.ensure_site_language"],
   "before_request": ["normcore.core.site_locale.guest_language"],
   "update_website_context": ["normcore.core.site_locale.translate_login_title"]}
  ```

Hàm phải rẻ: không truy vấn CSDL ngoài `get_system_settings` (đã cache) và `get_all_languages` (đã cache); bọc toàn bộ trong `try/except Exception` **chỉ** để không làm hỏng request (ghi `frappe.log_error` một lần), không bọc assertion nào.

### 2.4 Bản dịch bổ sung — `normcore/translations/vi.d/NORM-99.csv`

Chỉ thêm chuỗi Frappe v16 chưa có bản dịch (bản dịch của app ghi đè bản dịch framework; trên v15 các chuỗi này không xuất hiện, vô hại). Không dịch lại chuỗi Frappe đã có bản dịch. Sau khi thêm: `python3 scripts/build_generated.py` (sinh `vi.csv`, không commit theo NORM-60), `check_conventions.py` không báo NC-09/NC-10.

| Nơi (v16) | Chuỗi gốc | Bản dịch |
| :-- | :-- | :-- |
| login.html | Welcome! Please sign in to continue. | Xin chào! Vui lòng đăng nhập để tiếp tục. |
| login.html | Sign In | Đăng nhập |
| login.html | Sign Up | Đăng ký |
| login.html | Login with password | Đăng nhập bằng mật khẩu |
| login.html | Forgot password? | Quên mật khẩu? |
| login.html | Back to sign in | Quay lại đăng nhập |
| login.html | Please enter your email, we'll send you password reset link | Nhập email của bạn, hệ thống sẽ gửi liên kết đặt lại mật khẩu |
| login.html | Send Link | Gửi liên kết |
| login.html | Create Account | Tạo tài khoản |
| login.html | Let's setup your account. | Hãy thiết lập tài khoản của bạn. |
| login.html | Didn't receive the link? | Chưa nhận được liên kết? |
| login.html | Resend | Gửi lại |
| login.js | Invalid credentials, try again. | Thông tin đăng nhập không đúng, vui lòng thử lại. |
| login.js | Please enter a valid email. | Vui lòng nhập email hợp lệ. |
| login.js | Please check your email. | Vui lòng kiểm tra email. |
| login.js | Reset link emailed | Đã gửi liên kết đặt lại mật khẩu qua email |
| login.js | Full name is required. | Cần nhập họ và tên. |
| login.py | No active user found with email address {0} | Không có người dùng đang hoạt động với địa chỉ email {0} |
| update-password.html, macros.html | Your password has expired. Please set a new password. | Mật khẩu đã hết hạn. Vui lòng đặt mật khẩu mới. |
| update-password.html | Minimum 8 characters, including at least one number or special character. | Tối thiểu 8 ký tự, có ít nhất một chữ số hoặc ký tự đặc biệt. |
| update-password.html | Use strong passwords. | Hãy dùng mật khẩu mạnh. |
| update-password.html | Strength: | Độ mạnh: |
| update-password.html | Poor | Yếu |
| update-password.html | Good | Tốt |
| email password_reset | Reset password | Đặt lại mật khẩu |
| email password_reset | Click below to reset your password. | Bấm nút dưới đây để đặt lại mật khẩu. |
| email password_reset | If you didn't request this, you can safely ignore this email. Your password won't be changed. | Nếu bạn không yêu cầu, hãy bỏ qua email này. Mật khẩu của bạn sẽ không thay đổi. |
| email login_with_email_link | Click below to login. | Bấm nút dưới đây để đăng nhập. |
| email login_with_email_link | If you didn't request this, you can safely ignore this email. Your account is safe. | Nếu bạn không yêu cầu, hãy bỏ qua email này. Tài khoản của bạn vẫn an toàn. |
| email (chung) | The link expires in 1 minute. | Liên kết hết hạn sau 1 phút. |
| email (chung) | The link expires in {0} minutes. | Liên kết hết hạn sau {0} phút. |
| email (chung) | Or copy and paste: | Hoặc sao chép và dán: |
| email new_user | Complete registration | Hoàn tất đăng ký |
| email new_user | Hi {0}, an account has been created for you at {1}. Before you can log in, you'll need to set your password. | Chào {0}, tài khoản của bạn đã được tạo tại {1}. Trước khi đăng nhập, bạn cần đặt mật khẩu. |
| email new_user | If you weren't expecting this account, you can safely ignore this email. | Nếu bạn không chờ đợi tài khoản này, hãy bỏ qua email này. |

Chuỗi quản trị trong `user.py` v16 (gán vai trò hàng loạt…) không thuộc trang khách/email, không thêm ở đây.

Danh sách trên đối chiếu nhánh `version-16` ngày 01/12/2026. Dev ghi vào implementation-log lệnh đối chiếu đã chạy (script so `_()`/`__()` của các tệp trên với `vi.po`); site nghiệm thu chạy bản v16 khác có chuỗi mới chưa dịch thì mở issue riêng (rủi ro R2).

### 2.5 Email hệ thống

Email đặt lại mật khẩu, liên kết đăng nhập, chào mừng người dùng mới do Frappe dựng bằng `_()` theo `frappe.local.lang` lúc gửi:
- Yêu cầu từ trang quên mật khẩu (khách) → `local.lang` là ngôn ngữ hệ thống nhờ mục 2.3.
- Quản trị tạo người dùng → ngôn ngữ của quản trị (User hoặc hệ thống).
Không cần mã riêng; có test (mục 3, dòng 7).

### 2.6 Tiêu đề tab — hook `update_website_context`

Hàm `site_locale.translate_login_title(context)`: khi `context.get("path")` (hoặc `frappe.local.request.path`) là `login` hoặc `update-password` và `context.title` là chuỗi tiếng Anh gốc ("Login", "Reset Password"), đặt `context.title = _(context.title)`; trả `context`. Trang khác không đổi. Đăng ký qua sổ hook: thêm `"update_website_context"` vào `LIST_KEYS`, dòng `update_website_context = _reg["update_website_context"]` trong `hooks.py`, khóa cùng tên trong `NORM-99.json`.

## 3. Tiêu chí nghiệm thu

Không có TC trong `docs/test-cases.md` cho hạng mục này (H-04 là hạng mục hạ tầng của biên bản). Tên test dùng tiền tố `test_NORM99_`. FR/NFR: NFR-USE-001.

| # | Điều kiện kiểm được | Test | NFR |
| :-- | :-- | :-- | :-- |
| 1 | Site có `language = en`, `defaults.lang = en`, `app_name` trống: chạy `normcore.patches.set_system_language_vi.execute()` → `System Settings.language == "vi"`, `frappe.db.get_default("lang") == "vi"`, `System Settings.app_name == "Normcore"`, `Language vi` bật | `normcore/core/test_site_locale.py::test_NORM99_patch_dat_vi` | NFR-USE-001 |
| 2 | Chạy lại lần hai: không lỗi, không đổi gì; `app_name` đã có ("BV An Bình") được giữ | `test_NORM99_patch_chay_lai_giu_app_name` | |
| 3 | `patches.txt` có `normcore.patches.set_system_language_vi`; `hook_registry` trả `after_install` chứa `ensure_site_language`, `before_request` chứa `guest_language`, `update_website_context` chứa `translate_login_title`; `hooks.before_request`, `hooks.update_website_context` nhận đủ | `tests/unit/test_hook_registry.py::test_NORM99_before_request`, `test_NORM99_patch_khai_bao` | |
| 4 | Khách, `Accept-Language: en-US,en;q=0.9`, không cookie, không `_lang` → sau hook `frappe.local.lang == "vi"` | `test_NORM99_khach_accept_language_en_dung_vi` | NFR-USE-001 |
| 5 | Khách có cookie `preferred_language=en` hoặc URL `?_lang=en` → `local.lang == "en"` (giữ quyền tự chọn); người đã đăng nhập có `User.language = en` → giữ `en` | `test_NORM99_khach_tu_chon_giu_nguyen`, `test_NORM99_nguoi_dung_dang_nhap_khong_doi` | |
| 6 | Dựng trang `/login` và `/login#forgot` (cùng HTML) bằng khách với `Accept-Language: en-US` → HTML có "Mật khẩu" và "Quên mật khẩu?"; `<title>` là "Đăng nhập"; nội dung hiển thị (văn bản + `placeholder`, `title`, `aria-label`) **không** chứa chuỗi nào trong danh sách: "Password", "Continue", "Login", "Sign In", "Sign Up", "Sign up", "Forgot Password?", "Forgot password?", "Reset Password", "Back to Login", "Back to sign in", "Send login link", "Login with Email Link", "Don't have an account?", "Frappe", "sinh tố". So khớp nguyên cụm từ, không phân biệt hoa thường; tính cả `<title>`; bỏ qua thẻ `<script>`, `<style>`, giá trị thuộc tính `name`/`id`/`class`/`href` | `test_NORM99_trang_dang_nhap_khong_con_nhan_tieng_anh` | NFR-USE-001 |
| 7 | Khách yêu cầu đặt lại mật khẩu (`frappe.core.doctype.user.user.reset_password(user=...)` trong request khách có `Accept-Language: en-US`) → Email Queue mới có tiêu đề "Đặt lại mật khẩu", nội dung không chứa "Reset Password", "Click below", "Password Reset" | `test_NORM99_email_dat_lai_mat_khau_tieng_viet` | NFR-USE-001 |
| 8 | Mọi chuỗi của bảng 2.4 có trong `vi.d/NORM-99.csv`, bản dịch khác rỗng và khác chuỗi gốc; `vi.csv` ghép lại chứa đủ; không NC-09 | `tests/unit/test_norm99_login_vi.py::test_NORM99_ban_dich_v16_du` | NFR-USE-001 |
| 9 | Mọi chuỗi JS của trang đăng nhập (`__()` trong `frappe/templates/includes/login/login.js` của bench) có bản dịch `vi` khác chuỗi gốc theo `frappe.translate.get_all_translations("vi")` | `test_NORM99_chuoi_js_dang_nhap_co_ban_dich` | NFR-USE-001 |
| 10 | Toàn bộ test hiện có xanh (site test đã `lang = vi`, hook không đổi hành vi người đã đăng nhập) | `bench run-tests --app normcore` | |

Test tích hợp phải lưu và khôi phục `System Settings.language`, `app_name`, `defaults.lang` trong `setUp`/`tearDown` (site test dùng chung). Dựng request khách bằng `frappe.set_user("Guest")` + `frappe.utils.set_request(path="/login", headers={"Accept-Language": ...})` (hoặc `werkzeug.test.EnvironBuilder` nếu `set_request` không nhận header ở bản đang chạy), gọi `HTTPRequest().set_lang()`/`get_language()` rồi hook, và `frappe.website.serve.get_response("login")` để lấy HTML.

## 4. Không làm

- H-05 (`number_format`, `date_format`, `currency_precision`): issue riêng; ASM-NORM94-10 giữ nguyên cho H-05.
- Không đổi `User.language` của người dùng hiện có (ASM-NORM99-04); không tắt ngôn ngữ khác (`Language.enabled`).
- Không sửa mã/tệp của app `frappe`; không ghi đè template `login.html`.
- Không sửa `.github/`, CI (DEF-NORM94-01 vẫn chờ người).

## 5. Rủi ro

| # | Rủi ro | Giảm thiểu |
| :-- | :-- | :-- |
| R1 | Bench dev v15, site nghiệm thu v16: test 6, 9 chạy trên giao diện v15 | Bảng 2.4 đối chiếu nguồn v16; test 8 kiểm bản dịch v16 không cần site v16; người vận hành mở `/login` trên site nghiệm thu sau deploy (ui-design mục 3) |
| R2 | Bản vá v16 sau này thêm chuỗi mới chưa dịch | Issue riêng khi phát hiện; danh sách đối chiếu ghi ngày |
| R3 | Hook `before_request` lỗi làm hỏng mọi request | `try/except` chỉ quanh thân hook, ghi Error Log; test 4, 5 phủ các nhánh |
| R4 | Người dùng đã có `User.language = en` (tạo qua setup wizard tiếng Anh) vẫn thấy tiếng Anh sau đăng nhập | Nằm ngoài tiêu chí issue (khách); As-Built liệt kê lệnh cho người vận hành đổi nếu cần (ASM-NORM99-04) |
