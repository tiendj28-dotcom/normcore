"""Thông báo và việc chờ xử lý dùng chung (FR-NOTI-001..003, FEAT-002).

Email (FR-NOTI-002): Frappe bỏ qua email cho Notification Log loại "Alert" (hook notification_skip_email_types),
nên `notify` tự gọi `send_notification_email` của Frappe (cùng mẫu thư, liên kết mở giao diện /nc) khi người nhận
chưa tắt email trong Notification Settings. Không có Email Account gửi đi thì chỉ ghi log lỗi, thông báo
trong ứng dụng vẫn có (ASM-002-14).
"""

import frappe

SKIP_USERS = ("Administrator", "Guest")
HOOK = "normcore_pending_sources"


def notify(users, subject, ref_doctype, ref_name, from_user=None, repeat=False):
	"""Notification Log (Alert) cho từng người; bỏ người trống, Administrator, Guest, user tắt; gộp trùng;
	không tạo nếu đã có cùng (người nhận, DocType, bản ghi, tiêu đề), kể cả đã đọc. Trả số thông báo đã tạo.
	`repeat=True` cho lần chuyển trạng thái: mỗi lần gọi là một việc mới nên luôn báo, dù tiêu đề trùng lần trước
	(NORM-116 YC-02). Tác vụ hằng ngày giữ mặc định để không nhắc lặp. Email theo đúng quy tắc này."""
	created = 0
	for user in dict.fromkeys(users or []):
		if not user or user in SKIP_USERS or not frappe.db.get_value("User", user, "enabled"):
			continue
		if not repeat and frappe.db.exists(
			"Notification Log",
			{"for_user": user, "document_type": ref_doctype, "document_name": ref_name, "subject": subject},
		):
			continue
		log = frappe.get_doc(
			{
				"doctype": "Notification Log",
				"type": "Alert",
				"document_type": ref_doctype,
				"document_name": ref_name,
				"subject": subject,
				"for_user": user,
				"from_user": from_user or frappe.session.user,
			}
		).insert(ignore_permissions=True)
		_email(log)
		created += 1
	return created


def close_for_doc(ref_doctype, ref_name, users=None) -> int:
	"""NORM-94 YC-10: đánh dấu đã đọc mọi thông báo chưa đọc (loại Alert) của một bản ghi khi nó chuyển trạng thái,
	để thông báo "chờ duyệt" của bước trước không còn treo. Không xóa. Trả số bản ghi đã đóng.
	NORM-101: `users` (danh sách) chỉ đóng thông báo của những người đó; None = mọi người nhận."""
	filters = {"type": "Alert", "document_type": ref_doctype, "document_name": ref_name, "read": 0}
	if users is not None:
		filters["for_user"] = ["in", list(users) or [""]]
	names = frappe.get_all("Notification Log", filters, pluck="name")
	for name in names:
		frappe.db.set_value("Notification Log", name, "read", 1, update_modified=False)
	return len(names)


def record_url(doctype, name):
	"""Địa chỉ mở một bản ghi trên giao diện /nc (NcApp.vue đọc `mo` rồi chọn màn theo vai của người mở)."""
	from urllib.parse import quote

	if not (doctype and name):
		return None
	return frappe.utils.get_url("/normcore/home?mo=" + quote(f"{doctype}:{name}", safe=""))


def _email(log):
	from frappe.desk.doctype.notification_log.notification_log import send_notification_email
	from frappe.desk.doctype.notification_settings.notification_settings import is_email_notifications_enabled

	if not is_email_notifications_enabled(log.for_user):
		return
	# NORM-100: frappe.throw ghi message_log trước khi ném lỗi; cắt về độ dài cũ để người duyệt không thấy hộp
	# "Vui lòng cấu hình Tài khoản Email đi mặc định" (thông báo trong ứng dụng vẫn có, ASM-002-14).
	n_msgs = len(frappe.local.message_log or [])
	# NORM-115 T61: thư mở thẳng giao diện /nc; chỉ đặt trên bản trong bộ nhớ, không ghi vào Notification Log.
	log.link = record_url(log.document_type, log.document_name)
	try:
		send_notification_email(log)
	except Exception:
		del frappe.local.message_log[n_msgs:]
		if not frappe.flags.get("normcore_no_outgoing_logged"):
			frappe.flags.normcore_no_outgoing_logged = True
			frappe.log_error(
				title="NORM-100: không gửi được email thông báo (thông báo chỉ hiện trong ứng dụng)"
			)


def register_pending_sources():
	"""Hàm nguồn việc chờ đăng ký ở hook `normcore_pending_sources`; đường dẫn lỗi bị bỏ và ghi log."""
	sources = []
	for path in frappe.get_hooks(HOOK) or []:
		try:
			sources.append(frappe.get_attr(path))
		except Exception:
			frappe.log_error(title=f"Nguồn việc chờ lỗi: {path}")
	return sources


def pending_for(user=None):
	"""Gộp việc chờ của `user` từ mọi nguồn, việc chờ lâu nhất lên đầu. Nguồn lỗi không làm hỏng nguồn khác."""
	user = user or frappe.session.user
	items = []
	for source in register_pending_sources():
		try:
			items.extend(source(user) or [])
		except Exception:
			frappe.log_error(title=f"Nguồn việc chờ lỗi: {getattr(source, '__name__', source)}")
	return sorted(items, key=lambda i: i.get("since") or "")
