// Normcore 1.2 (AMD-UX12-01): quy ước nút và chỉ dẫn cho các form chuẩn, gom theo 4 luồng chính của
// docs/ux-foundations.md. Mỗi form: một nút chính theo trạng thái, nút phụ vào menu ⋯, thanh chuỗi 4 bước và
// khối "Việc tiếp theo" khi bản ghi gắn với một dịch vụ. Chỉ là lớp giao diện; quyền do máy chủ kiểm.

// ---------- Luồng 1: từ yêu cầu đến quy trình ban hành ----------
frappe.ui.form.on("NC Clinical Procedure", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-007 (form): việc chính là mở trình soạn; ban hành là nút chính khi tới lượt Giám đốc
		normcore.ui.actions(frm.page, { primary: [__("Publish"), __("Open editor")], keep: [] });
		normcore.ui.hints(frm, {
			needs_review: __("Set automatically when a cited legal text is no longer in force."),
			doctor_request: __("Describe what the procedure should cover; AI uses it to prepare the draft."),
		});
		normcore.ui.chain(frm, frm.doc.technical_service, "procedure");
	},
});
