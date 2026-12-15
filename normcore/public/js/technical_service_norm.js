// NORM-94 YC-01: nút "Khởi tạo bộ định mức" trên form NC Technical Service (SCR-DSK-006).
// Danh sách nguồn lấy từ normcore.api.norm_sources.service_norm_sources (máy chủ áp phạm vi khoa và quyền);
// khởi tạo dùng lại normcore.norm.create (norm_create.js). Ẩn hiện nút chỉ là tiện ích giao diện.
frappe.ui.form.on("NC Technical Service", {
	refresh(frm) {
		if (frm.is_new()) return;
		frappe.call({
			method: "normcore.api.norm_sources.service_norm_sources",
			args: { service: frm.doc.name },
			callback(r) {
				const sources = r.message || [];
				if (!sources.length) return;
				// Bản 1.2: hành động phụ nằm trong menu; nút chính ở khối "Việc tiếp theo" của form khi đúng bước
				frm.page.add_menu_item(__("Create norm set"), () => nc_norm_pick_source(sources));
			},
		});
	},
});

function nc_norm_start(procedure) {
	frappe.require("/assets/normcore/js/norm_create.js", () => normcore.norm.create(procedure));
}

function nc_norm_pick_source(sources) {
	if (sources.length === 1) return nc_norm_start(sources[0].procedure);
	const label = (s) => `${s.department_name} · ${s.procedure} · v${s.version_no}`;
	const dialog = new frappe.ui.Dialog({
		title: __("Choose procedure"),
		fields: [
			{
				fieldname: "procedure",
				fieldtype: "Select",
				label: __("Department · Procedure · Version"),
				reqd: 1,
				options: sources.map((s) => ({ value: s.procedure, label: label(s) })),
				default: sources[0].procedure,
			},
		],
		primary_action_label: __("Create norm set"),
		primary_action(values) {
			dialog.hide();
			nc_norm_start(values.procedure);
		},
	});
	dialog.show();
}
