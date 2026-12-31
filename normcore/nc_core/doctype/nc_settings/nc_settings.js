// Thư ký hội đồng: máy chủ kiểm vai trò NC Council Member khi lưu (AMD-007-01, FR-WF-004).
const GROUP_NOTE = {
	"Nhóm 1": "Nhóm 1, 2: đơn vị tự quyết mức chi phẫu thuật, thủ thuật theo quy chế chi tiêu nội bộ",
	"Nhóm 3": "Nhóm 3, 4: mức chi phẫu thuật, thủ thuật không vượt Nghị định 192/2026/NĐ-CP",
};
GROUP_NOTE["Nhóm 2"] = GROUP_NOTE["Nhóm 1"];
GROUP_NOTE["Nhóm 4"] = GROUP_NOTE["Nhóm 3"];

function show_group_note(frm) {
	const text = GROUP_NOTE[frm.doc.autonomy_group];
	frm.get_field("autonomy_note_html").$wrapper.html(text ? `<p class="text-muted">${__(text)}</p>` : "");
}

frappe.ui.form.on("NC Settings", {
	setup(frm) {
		frm.set_query("council_secretary", () => ({
			query: "frappe.core.doctype.user.user.user_query",
			filters: { ignore_user_type: 1 },
		}));
	},
	refresh(frm) {
		show_group_note(frm);
		if (frappe.model.can_read("NC AI Settings")) {
			frm.set_intro(
				`${__("New values apply to the next operation, no restart needed.")} ${__("AI call timeout is set in AI settings.")} <a href="/app/nc-ai-settings">${__("AI settings")}</a>`,
				"blue"
			);
		}
	},
	autonomy_group(frm) {
		show_group_note(frm);
	},
	after_save() {
		frappe.show_alert({
			message: __("Saved. New values apply to the next operation."),
			indicator: "green",
		});
	},
});
