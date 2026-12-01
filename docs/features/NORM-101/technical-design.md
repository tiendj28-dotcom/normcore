# NORM-101 — ISSUE-08 (YC-10): thông báo "chờ …" cũ không tự đánh dấu đã đọc (thiết kế kỹ thuật)

Nguồn: mô tả issue NORM-101 (ISSUE-08, mức Thấp; YC-10 của biên bản nghiệm thu, tiếp theo NORM-94). Đối chiếu: `srs.md` FR-NOTI-001 (thông báo khi bản ghi đến bước cần người xử lý, kèm liên kết), FR-NOTI-003; `test-cases.md` TC-NOTI-01, TC-WF-01; As-Built `docs/as-built/NORM-94.md` mục YC-10; mã `normcore/core/notify.py`, `normcore/api/procedure_workflow.py`, `normcore/api/price_proposal.py`.

Giả định: `docs/decisions/assumptions/NORM-101.md` (ASM-NORM101-01..05). Không có DocType mới, không đổi data-model, không AMD. Không chạm công thức giá, `docs/golden/`.

## 1. Hiện trạng và phạm vi

NORM-94 (đã merge vào `develop`, commit `61c681f`) đã thêm `notify.close_for_doc(ref_doctype, ref_name)` và gọi ở mọi lần chuyển trạng thái của quy trình (`_after_action`, `_withdraw`, `supersede_due`) và phương án giá (`_transition`). Vì vậy:

| Việc trong issue | Tình trạng | Làm trong NORM-101 |
| :-- | :-- | :-- |
| Khi chuyển trạng thái: đánh dấu `read = 1` thông báo của bước trước cho cùng chứng từ (mọi người nhận) | Đã có từ NORM-94 cho chuyển trạng thái thật. Có một lỗi phụ: khi một trưởng khoa "Xác nhận" phương án giá nhiều khoa mà phương án **vẫn** ở "Chờ khoa xác nhận", `_transition` cũng đóng thông báo "chờ khoa xác nhận" của các trưởng khoa **chưa** xác nhận (họ còn phải xử lý). | Mục 2.1: không đổi trạng thái thì chỉ đóng thông báo của người vừa thao tác. Thêm test hồi quy cho luồng ban hành quy trình đúng tiêu chí 1 |
| Patch một lần: đánh dấu đã đọc thông báo "chờ …" của chứng từ đã qua bước đó | Chưa có. Thông báo tạo trước khi NORM-94 lên site (ví dụ "QT-AB-NGO-THAYBANG-AB-NGOAI-v1: chờ ban hành" của bản đã "Đã thay thế", v2, PAG-2026-105/106 đã duyệt) vẫn chưa đọc | Mục 2.2, 2.3: hàm thuần + patch `post_model_sync` |
| Đặt `host_name` (gộp với ISSUE-01) | Việc vận hành trên site, không phải mã (As-Built NORM-94 "Việc vận hành") | Ngoài PR (ASM-NORM101-04). Liên kết trong ứng dụng là route tương đối của Desk, không phụ thuộc `host_name`; chỉ liên kết trong email cần |
| Bấm thông báo mở đúng chứng từ | Notification Log có `document_type`, `document_name` → Desk mở `/app/<doctype>/<name>` | Mục 2.4: test khẳng định cặp này đúng chứng từ cho mọi thông báo bước duyệt; kiểm tay trên site |

Không trong phạm vi: thông báo không thuộc luồng duyệt (bộ định mức cần xác nhận lại `scenario_norm.py`, cần rà soát `review.py`, yêu cầu sửa quy trình `scenario.py`, đóng gói hồ sơ `export.py`) — không phải "chờ bước", không có trạng thái để so (ASM-NORM101-02). Thông báo kết quả gửi người lập ("đã ban hành", "đã duyệt", "bị từ chối …", "đã thu hồi", "đã duyệt nội bộ, chờ trình") không bị patch đụng tới.

## 2. Thiết kế

### 2.1 Phương án giá: xác nhận một phần không đóng thông báo của khoa khác

`core/notify.py::close_for_doc(ref_doctype, ref_name, users=None) -> int`: thêm tham số tùy chọn `users` (danh sách). `None` → như hiện tại (mọi người nhận). Có danh sách → thêm điều kiện `for_user in users`. Giữ `set_value(..., update_modified=False)`, không xóa, trả số bản ghi đã đóng.

`api/price_proposal.py::_transition(doc, action, new_state, reason=None)`: sau `save`:
- `old != new_state` → `notify.close_for_doc(DT, doc.name)` (như hiện tại).
- `old == new_state` (chỉ xảy ra khi "Xác nhận" mà còn khoa chưa xác nhận) → `notify.close_for_doc(DT, doc.name, users=[frappe.session.user])`.

Không đổi người nhận, tiêu đề, chống trùng của `notify` (TC-NOTI-01, TC-WF-01, `TestYC10*` hiện có phải xanh).

### 2.2 Hàm thuần nhận diện thông báo "chờ …" đã cũ

Module mới `normcore/core/notify_stale.py` (thuần Python, không import `frappe`; chỉ import hằng từ `normcore/procedure/approval.py` và `normcore/benchmark/proposal.py`, cả hai đều thuần):

```python
PROCEDURE = "NC Clinical Procedure"
PROPOSAL = "NC Price Proposal"
DOCTYPES = (PROCEDURE, PROPOSAL)

def waiting_state(doctype: str, name: str, subject: str) -> str | None:
    """Trạng thái chờ mà thông báo loan báo; None nếu không phải thông báo "chờ …" của luồng duyệt."""

def is_stale(waiting: str | None, current_state: str | None, exists: bool,
             confirmed_by_user: bool = False) -> bool:
    """True khi thông báo "chờ …" đã cũ: chứng từ không còn, hoặc không còn ở trạng thái đó,
    hoặc (phương án giá "Chờ khoa xác nhận") người nhận đã xác nhận phần của mình."""
```

Quy tắc `waiting_state` — khớp **đúng** mẫu tiêu đề mà mã hiện hành tạo (không dò chữ "chờ" chung chung):

| DocType | Tiêu đề (nguồn tạo) | Trạng thái chờ trả về |
| :-- | :-- | :-- |
| NC Clinical Procedure | `f"{name}: {s[0].lower()}{s[1:]}"` với `s` ∈ `approval.PENDING_STATES` (`procedure_workflow._after_action`) — ví dụ "QT-…-v1: chờ ban hành" | `s` |
| NC Clinical Procedure | bắt đầu bằng `f"Nhắc duyệt: {name} chờ ở '"`, phần giữa hai dấu `'` là `s` ∈ `PENDING_STATES` (`send_approval_reminders`) | `s` |
| NC Price Proposal | `f"{name}: chờ khoa xác nhận"` (`apply_action` Gửi duyệt) | `proposal.WAIT_DEPT` |
| NC Price Proposal | `f"{name}: chờ phê duyệt"` (`apply_action` Xác nhận cuối) | `proposal.WAIT_DIRECTOR` |
| khác | mọi tiêu đề khác, DocType khác | `None` |

Quy tắc `is_stale`: `waiting is None` → False. `not exists` → True (ASM-NORM101-03). `current_state != waiting` → True. `waiting == proposal.WAIT_DEPT and confirmed_by_user` → True. Còn lại False.

Test đơn vị `normcore/tests/unit/test_notify_stale.py`: mỗi dòng của bảng trên (có, không khớp), tên chứng từ chứa dấu `:` và `-`, tiêu đề "đã duyệt nội bộ, chờ trình" → None, "bị từ chối ở cấp giám đốc — …" → None, nhắc duyệt có trạng thái lạ → None; `is_stale` đủ nhánh. Độ phủ 100% module.

### 2.3 Patch một lần `normcore/patches/close_stale_notifications.py`

Đăng ký cuối mục `[post_model_sync]` của `normcore/patches.txt`. Chạy một lần khi `bench migrate`; chạy lại (gọi tay `execute()`) không đổi gì thêm.

```text
execute():
  logs = Notification Log {type: "Alert", read: 0, document_type in DOCTYPES}
         fields name, for_user, document_type, document_name, subject
  với mỗi log:
    waiting = notify_stale.waiting_state(log.document_type, log.document_name, log.subject)
    nếu waiting is None: bỏ qua
    state = frappe.db.get_value(log.document_type, log.document_name, "workflow_state")   # None nếu không còn
    exists = frappe.db.exists(log.document_type, log.document_name)
    confirmed = (log.document_type == PROPOSAL and waiting == WAIT_DEPT and
                 frappe.db.exists("NC Proposal Dept Confirmation", {parent: name, parenttype: PROPOSAL, confirmed_by: for_user}))
    nếu notify_stale.is_stale(waiting, state, exists, confirmed): set_value(read = 1, update_modified=False)
  ghi một dòng frappe.logger("normcore").info với số đã đóng
```

Bảng con `department_confirmations` là `NC Proposal Dept Confirmation` (trường `confirmed_by`, `nc_price_proposal.json`). Gom truy vấn trạng thái theo `(document_type, document_name)` (một `get_all` cho mỗi DocType với `name in [...]`) thay vì truy vấn từng dòng — số thông báo có thể lớn.

Không xóa, không đổi `modified` của Notification Log, không đụng thông báo đã đọc, không đụng thông báo `None` (kết quả, không thuộc luồng duyệt). Không gửi email, không tạo thông báo.

### 2.4 Liên kết thông báo mở đúng chứng từ

Không đổi mã: `notify.notify` đặt `document_type`, `document_name` = chứng từ; Desk mở form theo hai trường này (route tương đối, không phụ thuộc `host_name`). Thêm khẳng định vào test tích hợp ở 2.5: mọi thông báo bước duyệt tạo ra có `document_type == DT` và `document_name == name` của đúng chứng từ (không phải bản cũ/bản mới khác phiên bản). Liên kết trong email dùng `get_url()` → cần `host_name` đúng (ISSUE-01, vận hành).

### 2.5 Test tích hợp (bench)

- `api/test_procedure_workflow.py::TestNORM101*`: luồng Gửi duyệt → Đồng ý → Thông qua → Ban hành; sau Ban hành, thông báo "…: chờ ban hành" của mọi NC Director cho quy trình đó `read = 1`; thông báo của quy trình **khác** đang "Chờ ban hành" vẫn `read = 0`; liên kết đúng (2.4).
- `api/test_price_proposal.py::TestNORM101PartialConfirm`: phương án hai khoa, trưởng khoa A "Xác nhận" → thông báo "chờ khoa xác nhận" của A `read = 1`, của B vẫn `read = 0`; B xác nhận → của B `read = 1`, giám đốc có "chờ phê duyệt" chưa đọc. Test phải đỏ trước khi sửa 2.1.
- `patches/test_close_stale_notifications.py` (hoặc `tests/test_norm101_patch.py`, theo chỗ test patch hiện có): dựng dữ liệu như hiện trạng trên site — tạo trực tiếp Notification Log chưa đọc (không qua `close_for_doc`) cho: quy trình v1 "Đã thay thế" có "chờ ban hành"; quy trình v2 "Đã ban hành" có "chờ ban hành" và "Nhắc duyệt: … chờ ở 'Chờ ban hành' …"; hai phương án giá "Đã duyệt" có "chờ phê duyệt"; một quy trình **đang** "Chờ ban hành" có "chờ ban hành"; một phương án "Chờ khoa xác nhận" hai khoa (A đã xác nhận, B chưa); một thông báo "…: đã ban hành" chưa đọc; một thông báo "chờ ban hành" trỏ tới tên chứng từ không còn. Gọi `execute()`: các thông báo cũ `read = 1`; thông báo của quy trình đang chờ, của trưởng khoa B, thông báo "đã ban hành" vẫn `read = 0`; chứng từ không còn → `read = 1`; `modified` của các log không đổi. Gọi `execute()` lần hai: số đã đóng = 0.

## 3. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | FR / nguồn | Test |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Sau khi Giám đốc ban hành một quy trình, thông báo "{tên}: chờ ban hành" của quy trình đó không còn chưa đọc (mọi NC Director); quy trình khác đang chờ không bị đóng | TC-NOTI-01, TC-WF-01 | FR-NOTI-001 / ISSUE-08 tiêu chí 1 | `api/test_procedure_workflow.py::TestNORM101*` |
| 2 | Xác nhận một phần phương án giá nhiều khoa chỉ đóng thông báo của trưởng khoa vừa xác nhận; khoa chưa xác nhận vẫn có thông báo chưa đọc | TC-NOTI-01 | FR-NOTI-001 | `api/test_price_proposal.py::TestNORM101PartialConfirm` |
| 3 | `waiting_state`, `is_stale` đúng bảng 2.2, phủ 100% | — | ISSUE-08 | `tests/unit/test_notify_stale.py` |
| 4 | Patch đóng thông báo "chờ …" của chứng từ đã qua bước (gồm bản "Đã thay thế", bản đã ban hành, phương án đã duyệt, chứng từ không còn); giữ nguyên thông báo còn hiệu lực và thông báo kết quả; không đổi `modified`; chạy lại đóng 0 | — | ISSUE-08 tiêu chí 2 | test patch ở 2.5 |
| 5 | Mọi thông báo bước duyệt có `document_type`, `document_name` đúng chứng từ (bấm mở đúng form) | TC-NOTI-01 | FR-NOTI-001 "kèm liên kết" / ISSUE-08 tiêu chí 3 | khẳng định trong test 1 |
| 6 | Test YC-10 của NORM-94 (`TestYC10CloseForDoc`, `TestYC10ThongBaoTuDong`, `TestYC10Notifications`), TC-NOTI-01, TC-WF-01 vẫn xanh, không đổi giá trị mong đợi | TC-NOTI-01, TC-WF-01 | FR-NOTI-001, 003 | bộ hiện có |
| 7 | Trên site nghiệm thu, sau `bench migrate`: hộp thư giamdoc@anbinh.demo không còn 10 thông báo nêu trong issue ở trạng thái chưa đọc; bấm một thông báo mở đúng chứng từ | — | ISSUE-08 tiêu chí 2, 3 | Kiểm tay sau triển khai (QA ghi trong acceptance, ngoài CI) |

## 4. Rủi ro

- Tiêu đề thông báo cũ trên site được dịch/đổi khác mẫu → không khớp, không bị đóng (an toàn: chỉ bỏ sót, không đóng nhầm). QA đếm lại ở tiêu chí 7; còn sót thì báo kèm tiêu đề thật.
- Đóng nhầm thông báo còn hiệu lực: chặn bằng so trạng thái hiện tại (không dựa vào thời điểm tạo).
- Patch chạy trên dữ liệu lớn: gom truy vấn theo DocType (2.3).
