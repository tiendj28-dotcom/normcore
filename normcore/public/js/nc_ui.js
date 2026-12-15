// Normcore 1.2 (AMD-UX12-01): tiện ích giao diện dùng chung cho form, báo cáo và trang của Desk.
// Chỉ đổi cách trình bày: không gọi API ghi, không đổi quyền. Kiểu ở /assets/normcore/css/normcore.css.
frappe.provide("normcore.ui");

(function () {
	const esc = (v) => frappe.utils.escape_html(String(v == null ? "" : v));

	function label_of($btn) {
		try {
			return decodeURIComponent($btn.attr("data-label") || "");
		} catch (e) {
			return "";
		}
	}

	// Sắp lại thanh nút của một trang theo nguyên tắc "mỗi màn hình một nút chính":
	// nút trong `primary` (theo thứ tự ưu tiên) và `keep` ở lại thanh nút, nút đầu tiên có mặt trong `primary` được tô
	// là nút chính; mọi nút và nhóm nút khác lui vào menu ⋯ (Desk đã tạo sẵn mục menu tương ứng cho màn hình hẹp).
	function tidy(page) {
		const o = page.__nc_actions;
		if (!o || !page.inner_toolbar || !page.menu) return;
		const primary = o.primary || [];
		const keep = primary.concat(o.keep || []);
		const buttons = page.inner_toolbar
			.children("button[data-label]")
			.toArray()
			.map((b) => $(b));
		const chosen = primary.find((label) => buttons.some(($b) => label_of($b) === label));
		buttons.forEach(($b) => {
			const label = label_of($b);
			const stay = keep.includes(label);
			$b.toggleClass("nc-to-menu", !stay);
			if (stay) $b.toggleClass("btn-primary", label === chosen).toggleClass("btn-default", label !== chosen);
		});
		page.inner_toolbar.children(".inner-group-button").addClass("nc-to-menu");
		page.menu.children("li.user-action").each(function () {
			const $li = $(this);
			if ($li.hasClass("dropdown-divider")) return;
			const text = $li.text().replace(/\s+/g, " ").trim();
			$li.toggleClass("hidden-xl", keep.includes(text));
		});
		if (page.menu_btn_group) page.menu_btn_group.removeClass("hide");
		// Nút "Thao tác" của Workflow: khi form đã có nút chính riêng thì hiện ở dạng nút thường
		if (o.workflow === "secondary" && page.actions_btn_group) {
			page.actions_btn_group.find("button.btn-primary").removeClass("btn-primary").addClass("btn-default");
			page.actions_btn_group.find('button[data-variant="solid"]').attr("data-variant", "subtle"); // nút kiểu mới của Desk v16
		}
		}

	normcore.ui.actions = function (page, opts) {
		if (!page || !page.inner_toolbar) return;
		page.__nc_actions = opts || {};
		if (!page.__nc_observer && window.MutationObserver) {
			let timer = null;
			const run = () => {
				clearTimeout(timer);
				timer = setTimeout(() => tidy(page), 30);
			};
			page.__nc_observer = new MutationObserver(run);
			page.__nc_observer.observe(page.inner_toolbar.get(0), { childList: true });
			if (page.menu && page.menu.get(0)) page.__nc_observer.observe(page.menu.get(0), { childList: true });
			if (page.actions_btn_group && page.actions_btn_group.get(0)) {
				page.__nc_observer.observe(page.actions_btn_group.get(0), { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
			}
		}
		tidy(page);
	};

	// Dòng gợi ý ngắn dưới trường khó (nguyên tắc 5). `map`: {fieldname: câu gợi ý}
	normcore.ui.hints = function (frm, map) {
		Object.keys(map || {}).forEach((fieldname) => {
			if (frm.fields_dict[fieldname]) frm.set_df_property(fieldname, "description", map[fieldname]);
		});
	};

	function section(frm, html) {
		// Khối tùy biến của dashboard (lớp "custom") được Desk tự dọn mỗi lần refresh; dọn thêm ở đây để không lặp
		frm.dashboard.parent.find(".nc-form-frame-sec").remove();
		const $body = frm.dashboard.add_section(`<div class="nc-form-frame">${html}</div>`, null, "custom nc-form-frame-sec");
		frm.dashboard.show();
		return $body;
	}

	// Khối "Việc tiếp theo" ở đầu form. next: {what, label, run, hint}
	normcore.ui.next = function (frm, next) {
		if (!next || !next.what || !normcore.chain) return;
		const $sec = section(frm, normcore.chain.next_html(next.what, next.label, next.hint));
		if (next.run) $sec.find(".nc-next__btn").on("click", next.run);
	};

	// Thanh chuỗi 4 bước của dịch vụ ở đầu form, kèm khối "Việc tiếp theo" nếu có.
	// next_for(steps) trả {what, label, run, hint} hoặc null.
	// opts.norm_rows: bộ định mức đã khóa của chính bản ghi đang mở (ví dụ một hệ thống xét nghiệm), thay cho bộ
	// mà dịch vụ chọn theo khoa, để lối "Mở" không dẫn sang bộ định mức của hệ thống khác
	normcore.ui.chain = function (frm, service, here, next_for, opts) {
		if (!service || !normcore.chain || frm.is_new()) return;
		const name = frm.doc.name;
		frappe.call({
			method: "normcore.api.service.get_chain_status",
			args: { service },
			callback(r) {
				if (!r.message || frm.doc.name !== name) return;
				const items = r.message.items || [];
				if (opts && opts.norm_rows) {
					const norm = items.find((i) => i.key === "norm_set");
					if (norm && norm.state !== "no_permission") {
						norm.rows = opts.norm_rows;
						norm.state = opts.norm_rows.length ? "ok" : "empty";
					}
				}
				const steps = normcore.chain.steps(items);
				const next = next_for ? next_for(steps) : null;
				const $sec = section(
					frm,
					normcore.chain.bar_html(steps, { here }) +
						(next && next.what ? normcore.chain.next_html(next.what, next.label, next.hint) : "")
				);
				if (next && next.run) $sec.find(".nc-next__btn").on("click", next.run);
			},
			error() {}, // thanh chuỗi chỉ là chỉ dẫn; lỗi thì form vẫn dùng được
		});
	};

	normcore.ui.esc = esc;
})();
