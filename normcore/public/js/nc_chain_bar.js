// Normcore 1.2 (AMD-UX12-01): thanh chuỗi 4 bước Quy trình → Định mức → Giá thành → Giá duyệt, dùng chung cho
// SCR-DSK-006 (Dịch vụ kỹ thuật) và SCR-DSK-014 (Lưới định mức). Chỉ đọc dữ liệu của
// normcore.api.service.get_chain_status; không gọi API ghi. Kiểu ở /assets/normcore/css/normcore.css.
frappe.provide("normcore.chain");

(function () {
	const esc = (v) => frappe.utils.escape_html(String(v == null ? "" : v));
	const ORDER = ["procedure", "norm_set", "cost", "price"];
	const NAME = {
		// ngữ cảnh: ERPNext cài sau normcore dịch "Procedure" thành "Thủ tục"
		procedure: () => __("Procedure", null, "Normcore Chain"),
		norm_set: () => __("Norms"),
		cost: () => __("Cost"),
		price: () => __("Approved price"),
	};
	// Việc phải làm khi bước còn trống; câu ngắn, không thuật ngữ
	const TODO = {
		procedure: () => __("No published procedure yet"),
		norm_set: () => __("No locked norm set yet"),
		cost: () => __("Not costed yet"),
		price: () => __("No approved price yet"),
	};

	// Đường dẫn mở thẳng màn hình làm việc của bước (bỏ form trung gian của bộ định mức)
	function row_href(row) {
		if (row.doctype === "NC Norm Set") return "/app/norm-grid/" + encodeURIComponent(row.name);
		return row.route;
	}

	function pill(label, indicator) {
		return `<span class="indicator-pill ${esc(indicator || "gray")}"><span>${esc(label)}</span></span>`;
	}

	// items: kết quả get_chain_status().items. Trả [{key, state: done|current|todo|hidden, rows, message}]
	normcore.chain.steps = function (items, opts) {
		opts = opts || {};
		const by_key = {};
		(items || []).forEach((i) => (by_key[i.key] = i));
		let current_found = false;
		return ORDER.map((key) => {
			const item = by_key[key] || { key, state: "empty", rows: [] };
			const ok_rows = (item.rows || []).filter((r) => r.state === "ok");
			let state;
			if (item.state === "no_permission") state = "hidden";
			else if (key === "price" && (opts.price_done || item.state === "ok")) state = "done";
			else if (item.state === "ok" && ok_rows.length) state = "done";
			else if (!current_found) {
				state = "current";
				current_found = true;
			} else state = "todo";
			return { key, state, rows: ok_rows, badges: item.badges || [], message: item.message || "" };
		});
	};

	// Bước đầu tiên chưa xong; null khi cả chuỗi đã xong
	normcore.chain.next_key = function (steps) {
		const s = (steps || []).find((x) => x.state === "current");
		return s ? s.key : null;
	};

	// opts.here: khóa của bước mà màn hình hiện tại thuộc về (hiện chữ "Bạn đang ở đây")
	// opts.compact: bản gọn cho trang làm việc (lưới định mức), mỗi bước một hàng
	// opts.price_text: câu thay cho thông báo giá (ví dụ "Đã duyệt, áp dụng từ 01/01/2027")
	normcore.chain.bar_html = function (steps, opts) {
		opts = opts || {};
		const cells = (steps || [])
			.map((s, i) => {
				const cls = ["nc-chainbar__step", "nc-chainbar__step--" + s.state];
				const no = s.state === "done" ? "✓" : String(i + 1);
				let body = "";
				if (s.state === "hidden") {
					body = `<div class="nc-chainbar__state">${esc(__("No permission to view"))}</div>`;
				} else if (s.key === "price" && opts.price_text) {
					body =
						`<div class="nc-chainbar__state">${esc(opts.price_text)}</div>` +
						`<a class="nc-chainbar__link nc-chain-price-link" href="#nc-chain-price">${esc(__("View approved prices"))}</a>`;
				} else if (s.state === "done") {
					const shown = s.rows.slice(0, 2);
					body = shown
						.map((r) => {
							const date = r.date ? `<span class="nc-chainbar__meta">${esc(frappe.datetime.str_to_user(r.date))}</span>` : "";
							const dept = s.rows.length > 1 ? `<span>${esc(r.department_name || r.department)}</span> ` : "";
							return (
								`<div class="nc-chainbar__state">${dept}${pill(r.status, r.indicator)} ${date}</div>` +
								`<a class="nc-chainbar__link" href="${esc(row_href(r))}" title="${esc(r.name)}">${esc(__("Open"))}` +
								`<span class="sr-only"> ${esc(NAME[s.key]())} ${esc(r.name)}</span></a>`
							);
						})
						.join("");
					if (s.rows.length > shown.length) {
						body += `<div class="nc-chainbar__meta">${esc(__("and {0} more", [s.rows.length - shown.length]))}</div>`;
					}
				} else {
					body = `<div class="nc-chainbar__state">${esc(TODO[s.key]())}</div>`;
				}
				const here = opts.here === s.key ? `<span class="nc-chainbar__here">${esc(__("You are here"))}</span>` : "";
				const current = opts.here === s.key ? ' aria-current="step"' : "";
				return (
					`<li class="${cls.join(" ")}"${current}>` +
					`<div class="nc-chainbar__head"><span class="nc-chainbar__no" aria-hidden="true">${esc(no)}</span>` +
					`<span>${esc(NAME[s.key]())}</span>${here}</div>${body}</li>`
				);
			})
			.join("");
		return `<ol class="nc-chainbar${opts.compact ? " nc-chainbar--compact" : ""}" aria-label="${esc(__("Service chain: procedure, norms, cost, approved price"))}">${cells}</ol>`;
	};

	// Khối "Việc tiếp theo": một câu và nhiều nhất một nút chính. action: {label, on_click} hoặc null
	normcore.chain.next_html = function (what, action_label, hint) {
		const btn = action_label
			? `<button type="button" class="btn btn-primary btn-sm nc-next__btn">${esc(action_label)}</button>`
			: "";
		const sub = hint ? `<div class="nc-hint">${esc(hint)}</div>` : "";
		return (
			`<div class="nc-next" role="status"><div class="nc-next__text">` +
			`<div class="nc-next__label">${esc(__("Next step"))}</div>` +
			`<div class="nc-next__what">${esc(what)}</div>${sub}</div>${btn}</div>`
		);
	};
})();
