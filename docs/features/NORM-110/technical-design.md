# NORM-110 — H-06: đặt Thư ký Hội đồng demo bằng patch (thiết kế kỹ thuật)

Nguồn: NORM-110 (ISSUE-16, H-06), tiếp NORM-104 (mã workflow đã đúng, còn cấu hình). Đối chiếu: FR-WF-004, FR-NOTI-001, TC-WF-01, AMD-007-01, ASM-002-04, `data-model.md` 3.1 (NC Settings.council_secretary), ASM-NORM104-01..03.

Giả định: `docs/decisions/assumptions/NORM-110.md` (ASM-NORM110-01..04). Không AMD, CF, DEF mới. Không đổi DocType, quyền, workflow, golden, công thức.

## 1. Hiện trạng

- Staging: `NC Settings.council_secretary = Administrator` → chỉ Administrator thao tác bước Hội đồng; thông báo bước Hội đồng không tới người thao tác được.
- `api/procedure_workflow.py` đã đúng (NORM-104): chỉ `council_secretary` (có vai trò NC Council Member) "Thông qua"/"Từ chối"; thông báo gửi mọi NC Council Member, bỏ Administrator.
- `NCSettings.validate`: `council_secretary` phải có vai trò NC Council Member.
- Deploy staging (`.github/workflows/deploy-staging.yml`) chạy `bench --site $SITE migrate` → patch trong `patches.txt` tự chạy, không cần sửa tay trên site.
- ASM-NORM104-02 (không đưa tài khoản demo vào app) được thay một phần bởi ASM-NORM110-01: app **không tạo** user, chỉ **trỏ** cấu hình tới user demo khi site đã có user đó.

## 2. Thiết kế

### 2.1 Module `normcore/core/demo_council.py` (mới)

```python
DEMO_SECRETARY = "thuky.hd@anbinh.demo"
COUNCIL_ROLE = "NC Council Member"
_REPLACEABLE = (None, "", "Administrator")

def ensure_demo_council_secretary(user: str = DEMO_SECRETARY) -> dict:
    """Trả {"status": <mã>, "old": <giá trị cũ>, "new": <giá trị sau>}. Chạy lại không đổi thêm."""
```

Thứ tự kiểm (mỗi nhánh trả ngay, không ném lỗi — patch không được làm hỏng migrate):

| # | Điều kiện | Hành động | `status` |
| :-- | :-- | :-- | :-- |
| 1 | `frappe.db.exists("User", user)` sai | Không đổi gì | `no_user` |
| 2 | User `enabled = 0` | Không đổi gì | `user_disabled` |
| 3 | `council_secretary == user` và user đã có vai trò | Không đổi gì | `already_set` |
| 4 | `council_secretary` hiện tại không thuộc `_REPLACEABLE` (đã có thư ký thật khác) | Không ghi đè | `kept_existing` |
| 5 | Còn lại | Nếu user thiếu vai trò `NC Council Member`: `frappe.get_doc("User", user).add_roles(COUNCIL_ROLE)`. Rồi `settings = frappe.get_single("NC Settings"); settings.council_secretary = user; settings.save(ignore_permissions=True)` (đi qua `validate`, AMD-007-01) | `set` |

Ghi chú:
- Bước 3: nếu `council_secretary == user` mà user thiếu vai trò → thêm vai trò, trả `set` (trường hợp ai đó đặt bằng `set_single_value` bỏ qua validate).
- Dùng `save()` thay `set_single_value` để giữ kiểm vai trò của `validate`; `on_update` chỉ gọi `refresh_all_statuses` khi `compliance_reminder_days` đổi — không đổi ở đây.
- Không `frappe.db.commit()` trong hàm (patch do Frappe commit; test rollback được).

### 2.2 Patch `normcore/patches/set_demo_council_secretary.py` (mới)

```python
from normcore.core import demo_council

def execute():
    print("NORM-110:", demo_council.ensure_demo_council_secretary())
```

Thêm dòng `normcore.patches.set_demo_council_secretary` cuối mục `[post_model_sync]` của `normcore/patches.txt`.

Patch Frappe chạy một lần mỗi site. Site chưa có user lúc migrate (`no_user`) mà về sau mới tạo user: chạy lại bằng
`bench --site <site> execute normcore.core.demo_council.ensure_demo_council_secretary` (idempotent). Không thêm `after_migrate` (ASM-NORM110-03).

### 2.3 Không làm

- Không tạo user `thuky.hd@anbinh.demo`, không đặt mật khẩu (dữ liệu site, ASM-NORM104-02 vẫn giữ phần này).
- Không đổi `_recipients`, `_actor_error`, NC Settings, quyền, test cũ.
- Không thêm màn hình.

## 3. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR | Cách kiểm |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Site không có user demo: gọi hàm → `status = no_user`, `council_secretary` giữ nguyên | — (H-06) | FR-WF-004 | Test `test_NORM110_khong_co_user_khong_doi` |
| 2 | Có user (đủ vai trò), `council_secretary = Administrator` → sau gọi: `council_secretary = thuky.hd@anbinh.demo`, `status = set` | TC-WF-01 (cấu hình) | FR-WF-004 | Test `test_NORM110_dat_thu_ky_khi_la_administrator` |
| 3 | Có user, `council_secretary` rỗng → `set`, đúng giá trị | — | FR-WF-004 | Test `test_NORM110_dat_thu_ky_khi_rong` |
| 4 | Gọi lần hai → `status = already_set`, giá trị không đổi (idempotent) | — | — | Test `test_NORM110_chay_lai_khong_doi` |
| 5 | User thiếu vai trò NC Council Member → sau gọi có vai trò đó và `council_secretary` đặt được (không ném lỗi validate) | — | AMD-007-01 | Test `test_NORM110_them_vai_tro_khi_thieu` |
| 6 | `council_secretary` đang là thư ký khác (có vai trò) → `kept_existing`, không ghi đè | — | — | Test `test_NORM110_giu_thu_ky_that` |
| 7 | User bị khóa (`enabled = 0`) → `user_disabled`, không đổi | — | — | Test `test_NORM110_user_bi_khoa` |
| 8 | Patch `execute()` gọi đúng hàm; dòng patch có trong `patches.txt` | — | — | Test `test_NORM110_patch_khai_bao` (unit, `test_hook_registry.py`) + test tích hợp gọi `execute()` |
| 9 | Sau đặt: thư ký "Thông qua" quy trình ở "Chờ hội đồng thẩm định" → "Chờ ban hành", NC Director nhận thông báo; Administrator không có thông báo bước Hội đồng | TC-WF-01 | FR-WF-004, FR-NOTI-001 | Đã khóa bởi test NORM-104 (`test_H06_thu_ky_rieng_nhan_thong_bao_va_thao_tac`); trên staging QA kiểm thủ công với `QT-AB-XN-GLU-AB-XN-v2` |
| 10 | Toàn bộ test cũ xanh | — | — | `run-tests --app normcore` |

Tiêu chí "Trên staging: `council_secretary = thuky.hd@anbinh.demo`" chỉ kiểm được sau khi PR merge và workflow deploy staging chạy migrate (ngoài PR); QA ghi kết quả vào bình luận NORM-110.

## 4. Test (Dev viết, `normcore/core/test_demo_council.py`, `FrappeTestCase`)

- `setUp`: lưu `council_secretary` cũ; tạo user test **riêng** (vd `thuky.test.norm110@example.com`, truyền qua tham số `user`) để không đụng user demo nếu bench test có sẵn; gán/không gán vai trò tùy test.
- `tearDown`: `frappe.db.rollback()` và khôi phục `council_secretary` bằng `set_single_value`.
- Test tiêu chí 8: tạo user với email `DEMO_SECRETARY` nếu chưa có trong transaction, gọi `set_demo_council_secretary.execute()`, kiểm giá trị; rollback.

## 5. Rủi ro

- Staging chưa có user demo lúc deploy → patch `no_user`, đã ghi Patch Log, không chạy lại. Xử lý: lệnh `bench execute` ở 2.2 (người vận hành), hoặc tạo user trước khi merge. QA kiểm `council_secretary` trên staging sau deploy.
- Site production của bệnh viện không có user `@anbinh.demo` → patch không làm gì (nhánh 1); có thư ký thật → không ghi đè (nhánh 4).
