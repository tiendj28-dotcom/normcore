// SCR-DSK-006: form chuẩn + thẻ tình trạng chuỗi (FR-SVC-004). Dữ liệu và quyền do máy chủ quyết định.
const CHAIN_API = "normcore.api.service.get_chain_status";

// Bản 1.2 (AMD-UX12-01): thanh chuỗi 4 bước + khối "Việc tiếp theo" với đúng một nút chính theo tình trạng.
// Hiển thị do normcore.chain (public/js/nc_chain_bar.js) đảm nhận; mọi chuỗi đi qua frappe.utils.escape_html ở đó.
function price_summary(frm) {
	// Giá đã duyệt lấy từ bảng approved_prices của chính bản ghi (không gọi thêm API)
	const rows = (frm.doc.approved_prices || []).filter((r) => r.effective_date);
	if (!rows.length) return null;
	const today = frappe.datetime.get_today();
	const active = rows.filter((r) => r.effective_date <= today).sort((a, b) => (a.effective_date < b.effective_date ? 1 : -1));
	if (active.length) return __("In effect since {0}", [frappe.datetime.str_to_user(active[0].effective_date)]);
	const first = rows.map((r) => r.effective_date).sort()[0];
	return __("Approved, in effect from {0}", [frappe.datetime.str_to_user(first)]);
}

// Nhãn của khối trên form (chỉ đổi chữ hiển thị, không đổi DocType)
function set_section_label(frm, fieldname, label) {
	const sec = frm.fields_dict[fieldname];
	const node = sec && sec.head && sec.head.contents().get(0);
	if (node && node.nodeType === 3) node.nodeValue = label;
}

function scroll_to_prices(frm) {
	frm.scroll_to_field("approved_prices");
	const el = frm.fields_dict.approved_prices.$wrapper.find("#nc-chain-price").get(0);
	if (el) el.focus();
}

// Việc tiếp theo của dịch vụ: bước đầu tiên chưa xong trong chuỗi. Trả {what, label, run, hint}.
function next_step(frm, steps, ctx) {
	const key = normcore.chain.next_key(steps);
	const norm_sources = ctx.norm_sources;
	if (key === "procedure") {
		if (ctx.open_procedure) return { what: __("Continue the procedure in progress"), label: __("Open procedure"), run: () => frappe.set_route("procedure-editor", ctx.open_procedure) };
		if (frappe.model.can_create("NC Clinical Procedure")) return { what: __("Draft the procedure for this service"), label: __("Draft procedure"), run: () => draft_procedure(frm) };
		return { what: __("Draft the procedure for this service"), hint: __("The performing department does this step.") };
	}
	if (key === "norm_set") {
		if (ctx.open_norm_set) return { what: __("Continue the norm set in progress"), label: __("Open norm grid"), run: () => frappe.set_route("norm-grid", ctx.open_norm_set) };
		if (norm_sources.length) return { what: __("Create the norm set from the published procedure"), label: __("Create norm set"), run: () => nc_norm_pick_source(norm_sources) };
		return { what: __("Create the norm set from the published procedure"), hint: __("The performing department does this step.") };
	}
	if (key === "cost") {
		if (frappe.model.can_read("NC Costing Run")) return { what: __("Calculate the cost of this service"), label: __("Open costing runs"), run: () => frappe.set_route("List", "NC Costing Run") };
		return { what: __("Calculate the cost of this service"), hint: __("Finance does this step.") };
	}
	if (key === "price") {
		if (frappe.model.can_read("NC Price Proposal")) return { what: __("Prepare a price proposal for approval"), label: __("Open price proposals"), run: () => frappe.set_route("List", "NC Price Proposal") };
		return { what: __("Prepare a price proposal for approval"), hint: __("Finance does this step.") };
	}
	return { what: __("This service has an approved price"), label: __("View approved prices"), run: () => scroll_to_prices(frm) };
}

function render_chain(frm, wrapper, items, ctx) {
	const text = price_summary(frm);
	const steps = normcore.chain.steps(items, { price_done: !!text });
	const next = next_step(frm, steps, ctx);
	wrapper.html(normcore.chain.next_html(next.what, next.label, next.hint) + normcore.chain.bar_html(steps, { price_text: text }));
	if (next.run) wrapper.find(".nc-next__btn").on("click", next.run);
	wrapper.find(".nc-chain-price-link").on("click", (e) => {
		e.preventDefault();
		e.stopPropagation(); // Frappe gắn handler trên body cho mọi thẻ a href="#..." và gọi set_route
		scroll_to_prices(frm);
	});
}

function load_chain(frm) {
	const wrapper = frm.fields_dict.chain_status_html.$wrapper;
	if (frm.is_new()) {
		frm.set_df_property("chain_section", "hidden", 1);
		return;
	}
	frm.set_df_property("chain_section", "hidden", 0);
	set_section_label(frm, "chain_section", __("Where this service is in the chain"));
	const service = frm.doc.name;
	wrapper.html(`<div class="text-muted" role="status">${__("Loading chain status…")}</div>`);
	const fail = () => {
		if (frm.doc.name !== service) return;
		wrapper.html(
			`<div class="text-muted" role="alert">${__("Could not load chain status.")} ` +
				`<button class="btn btn-xs btn-default nc-chain-retry">${__("Retry")}</button></div>`
		);
		wrapper.find(".nc-chain-retry").on("click", () => load_chain(frm));
	};
	frappe.call({
		method: CHAIN_API,
		args: { service },
		callback(r) {
			if (frm.doc.name !== service || !r.message || r.message.service !== frm.doc.name) return;
			// Việc đang làm dở (bản đang soạn) và nguồn để khởi tạo bộ định mức. Máy chủ áp quyền và phạm vi khoa;
			// truy vấn nào lỗi hoặc không có quyền thì coi như không có.
			const quiet = (p) => Promise.resolve(p).catch(() => null);
			const open_list = (doctype, filters) =>
				frappe.model.can_read(doctype)
					? quiet(frappe.db.get_list(doctype, { filters, fields: ["name"], order_by: "modified desc", limit: 1 }))
					: Promise.resolve(null);
			Promise.all([
				quiet(frappe.xcall("normcore.api.norm_sources.service_norm_sources", { service })),
				open_list("NC Norm Set", { technical_service: service, status: ["in", ["Nháp", "Đã xác nhận chuyên môn"]] }),
				open_list("NC Clinical Procedure", { technical_service: service, workflow_state: ["not in", ["Đã ban hành", "Đã thay thế", "Đã thu hồi"]] }),
			]).then(([sources, norm_sets, procedures]) => {
				if (frm.doc.name !== service) return;
				render_chain(frm, wrapper, r.message.items, {
					norm_sources: sources || [],
					open_norm_set: norm_sets && norm_sets.length ? norm_sets[0].name : null,
					open_procedure: procedures && procedures.length ? procedures[0].name : null,
				});
			});
		},
		error: fail,
	});
}

// FEAT-031: khối "Cận lâm sàng" — danh sách hệ thống xét nghiệm của dịch vụ (FR-CLS-002).
const SYSTEMS_API = "normcore.api.test_system.get_service_systems";

function systems_html(data) {
	const esc = frappe.utils.escape_html;
	const pill = (label, indicator) =>
		`<span class="indicator-pill ${esc(indicator)}"><span>${esc(label)}</span></span>`;
	let html = "";
	(data.departments || []).forEach((d) => {
		const warn = d.warning ? " " + pill(__("Total share differs from 100%"), "orange") : "";
		const rows = d.systems
			.map(
				(s) =>
					`<tr><td><a href="${esc(frappe.utils.get_form_link("NC Test System", s.name))}">${esc(s.name)}</a></td>` +
					`<td>${esc(s.equipment_name || s.main_equipment)}</td>` +
					`<td>${frappe.format(s.volume_share_pct, { fieldtype: "Float", precision: 2 })}</td>` +
					`<td>${pill(s.status, s.status === "Đang dùng" ? "green" : "gray")}</td></tr>`
			)
			.join("");
		html +=
			`<div class="nc-cls-dept"><b>${__("Department")} ${esc(d.department_name || d.department)}` +
			` — ${__("total share")} ${frappe.format(d.total_share, { fieldtype: "Float", precision: 2 })}%</b>${warn}` +
			`<div class="table-responsive"><table class="table table-bordered"><thead><tr>` +
			`<th>${__("Code")}</th><th>${__("Main equipment")}</th><th>${__("Share (%)")}</th><th>${__("Status")}</th>` +
			`</tr></thead><tbody>${rows}</tbody></table></div></div>`;
	});
	if (!html) html = `<div class="text-muted">${__("No test system yet")}</div>`;
	return html;
}

function load_systems(frm) {
	// Phần hiện/ẩn theo is_paraclinical do depends_on của trường quyết định
	const wrapper = frm.fields_dict.cls_systems_html.$wrapper;
	if (frm.is_new()) {
		wrapper.html(`<div class="text-muted">${__("Save to add test systems")}</div>`);
		return;
	}
	if (!frm.doc.is_paraclinical) return;
	const service = frm.doc.name;
	wrapper.html(`<div class="text-muted">${__("Loading test systems…")}</div>`);
	frappe.call({
		method: SYSTEMS_API,
		args: { service },
		callback(r) {
			if (frm.doc.name !== service || !r.message) return;
			wrapper.html(systems_html(r.message));
			if (r.message.can_create) {
				const btn = $(`<button class="btn btn-xs btn-default">${__("Add test system")}</button>`);
				btn.on("click", () => frappe.new_doc("NC Test System", { technical_service: service }));
				wrapper.append(btn);
			}
		},
		error() {
			if (frm.doc.name !== service) return;
			wrapper.html(
				`<div class="text-muted">${__("Could not load test systems.")} ` +
					`<button class="btn btn-xs btn-default nc-cls-retry">${__("Retry")}</button></div>`
			);
			wrapper.find(".nc-cls-retry").on("click", () => load_systems(frm));
		},
	});
}

// FEAT-024: SCR-DSK-006 nút "Soạn quy trình" (UC-004). AI tắt → tạo bản nháp trống (1a), không có chữ AI.
function add_draft_button(frm) {
	if (frm.is_new() || !frappe.model.can_create("NC Clinical Procedure")) return;
	frm.page.add_menu_item(__("Draft procedure"), () => draft_procedure(frm));
}

function draft_procedure(frm) {
	if (normcore.ai.enabled()) {
		normcore.procedure.open_ai_draft_dialog({
			technical_service: frm.doc.name,
			service_name: frm.doc.service_name,
		});
		return;
	}
	frappe.prompt(
		[{ fieldname: "department", fieldtype: "Link", options: "NC Department", label: __("Department"), reqd: 1 }],
		(values) =>
			frappe.call({
				method: "normcore.api.procedure.create_procedure",
				args: { technical_service: frm.doc.name, department: values.department },
				callback(r) {
					frappe.set_route("procedure-editor", r.message.name);
				},
				error() {
					const existing = frappe.last_response && frappe.last_response.existing_procedure;
					if (existing) {
						frm.page.add_menu_item(__("Open existing procedure"), () =>
							frappe.set_route("procedure-editor", existing)
						);
					}
				},
			}),
		__("Draft procedure"),
		__("Create")
	);
}

// FEAT-030: section "Giá đã duyệt" chỉ đọc, ngày áp dụng giảm dần, không thêm/xóa dòng
function show_approved_prices(frm) {
	const grid = frm.fields_dict.approved_prices && frm.fields_dict.approved_prices.grid;
	if (!grid) return;
	grid.cannot_add_rows = true;
	grid.cannot_delete_rows = true;
	frm.set_df_property("prices_section", "collapsible", 1);
	grid.refresh();
	if (!frm.fields_dict.approved_prices.$wrapper.find("#nc-chain-price").length) frm.fields_dict.approved_prices.$wrapper.prepend('<div id="nc-chain-price" tabindex="-1"></div>');
	if (!(frm.doc.approved_prices || []).length) frm.fields_dict.approved_prices.$wrapper.append(`<div class="text-muted nc-no-price">${__("No approved price yet")}</div>`);
}

// Bản 1.2 (nguyên tắc 4: ẩn bớt chứ không bỏ): khối ít dùng thu gọn, mặc định đóng khi chưa có dữ liệu.
function collapse_rare_sections(frm) {
	[
		["codes_section", (frm.doc.external_codes || []).length],
		["panel_section", frm.doc.is_panel],
	].forEach(([section, has_data]) => {
		if (!frm.fields_dict[section]) return;
		frm.set_df_property(section, "collapsible", 1);
		const sec = frm.fields_dict[section];
		if (sec.collapse) sec.collapse(!has_data);
	});
}

// NORM-89: vai trò không có quyền tạo không được thấy form trống qua URL /new (máy chủ vẫn chặn khi lưu).
function block_new_without_create(frm) {
	if (!frm.is_new() || frappe.model.can_create("NC Technical Service")) return false;
	frappe.show_alert({ message: __("You are not permitted to create a technical service"), indicator: "red" });
	frappe.set_route("List", "NC Technical Service");
	return true;
}

// AMD-SVC2538-01 (FR-SVC-013, FR-SVC-014): chọn chuyên khoa (chương) → chọn mã danh mục QĐ 2538 → tự điền.
// Máy chủ (apply_catalog) điền lại khi lưu; ở đây chỉ để người dùng thấy ngay.
const CATALOG_FIELDS = ["technique_name", "chapter", "moh_stt", "legacy_codes", "pttt_class"];

function clear_catalog(frm) {
	frm.set_value({ catalog_code: null, service_code: null, service_name: null, moh_stt: null, legacy_codes: null, pttt_class: null });
}

function fill_from_catalog(frm) {
	const code = frm.doc.catalog_code;
	if (!frm.is_new() || frm.doc.out_of_catalog) return;
	if (!code) {
		frm.set_value({ service_code: null, service_name: null, moh_stt: null, legacy_codes: null, pttt_class: null });
		return;
	}
	frappe.db.get_value("NC Technique Catalog", code, CATALOG_FIELDS).then((r) => {
		const c = r && r.message;
		if (!c || frm.doc.catalog_code !== code) return;
		frm.set_value({
			service_code: code,
			service_name: c.technique_name,
			specialty: c.chapter,
			moh_stt: c.moh_stt,
			legacy_codes: c.legacy_codes,
			pttt_class: c.pttt_class,
		});
	});
}

frappe.ui.form.on("NC Technical Service", {
	setup(frm) {
		frm.set_query("catalog_code", () => (frm.doc.specialty ? { filters: { chapter: frm.doc.specialty } } : {}));
	},
	specialty(frm) {
		// Đổi chương thì mã đã chọn của chương khác không còn hợp lệ
		if (!frm.is_new() || !frm.doc.specialty || !frm.doc.catalog_code || frm.doc.out_of_catalog) return;
		if (!frm.doc.catalog_code.startsWith(`${frm.doc.specialty}.`)) clear_catalog(frm);
	},
	catalog_code(frm) {
		fill_from_catalog(frm);
	},
	out_of_catalog(frm) {
		if (frm.is_new()) clear_catalog(frm);
	},
	refresh(frm) {
		if (block_new_without_create(frm)) return;
		show_approved_prices(frm);
		collapse_rare_sections(frm);
		load_chain(frm);
		load_systems(frm);
		add_draft_button(frm);
	},
	is_paraclinical(frm) {
		load_systems(frm);
	},
});
