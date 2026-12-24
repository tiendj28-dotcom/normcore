// AMD-QTKT-UI-02: khung riêng của phân hệ Quy trình. Ở các trang dưới đây, khung Desk (menu trái, thanh trên) được
// ẩn và thay bằng thanh NormCore. Chỉ đổi cách trình bày: quyền do máy chủ kiểm. Kiểu ở /assets/normcore/css/normcore.css.
frappe.provide("normcore.shell");

(function () {
	const PAGES = ["procedure-hub", "procedure-editor", "review-queue"];
	const LIST = "NC Clinical Procedure";
	const CTX = "Procedure Hub"; // tránh bản dịch chung của app khác
	const esc = (v) => frappe.utils.escape_html(String(v == null ? "" : v));
	const url = (...route) => frappe.router.make_url(route);
	const can_open = (page) => !!(frappe.boot.page_info || {})[page];
	let native_list = false;

	const ROLES = [
		["NC Director", () => __("Director")],
		["NC Council Member", () => __("Professional council")],
		["NC Department Head", () => __("Department head")],
		["NC Clinician", () => __("Author")],
	];

	function role_label() {
		const role = frappe.session.user !== "Administrator" && ROLES.find(([name]) => frappe.user.has_role(name));
		return role ? role[1]() : "";
	}

	function initials(name) {
		const words = String(name || "").trim().split(/\s+/);
		return words.slice(-2).map((w) => w.charAt(0)).join("").toUpperCase();
	}

	function link(href, label, current) {
		return `<a class="nc-shell__link" href="${esc(href)}"${current ? ' aria-current="page"' : ""}>${esc(label)}</a>`;
	}

	function header_html(route) {
		const tasks = route[0] === "procedure-hub" && route[1] === "tasks";
		const name = frappe.user.full_name(frappe.session.user);
		const role = role_label();
		return (
			`<div class="nc-shell__bar">` +
			`<a class="nc-shell__brand" href="${esc(url("procedure-hub", "tasks"))}"><span class="nc-shell__mark" aria-hidden="true"></span>NormCore</a>` +
			`<nav class="nc-shell__nav" aria-label="${esc(__("Main navigation", null, CTX))}">` +
			link(url("procedure-hub", "tasks"), __("My tasks", null, CTX), tasks) +
			link(url("procedure-hub"), __("Procedures", null, CTX), !tasks) +
			(frappe.model.can_read("NC Legal Document") ? link(url("nc-legal-document"), __("Guideline documents", null, CTX)) : "") +
			`</nav>` +
			`<details class="nc-shell__user"><summary><span class="nc-shell__avatar" aria-hidden="true">${esc(initials(name))}</span>` +
			`<span class="nc-shell__who"><span class="nc-shell__name">${esc(name)}</span>${role ? `<span class="nc-shell__role">${esc(role)}</span>` : ""}</span></summary>` +
			`<div class="nc-shell__menu">` +
			`<a href="${esc(url("normcore"))}">${esc(__("Other Normcore modules", null, CTX))}</a>` +
			`<button type="button" data-act="native">${esc(__("Open the original list", null, CTX))}</button>` +
			`<button type="button" data-act="logout">${esc(__("Log out", null, CTX))}</button>` +
			`</div></details></div>`
		);
	}

	function render(route) {
		let $header = $(".nc-shell__header");
		if (!$header.length) {
			$header = $('<header class="nc-shell__header"></header>').insertBefore("#body");
			$header.on("click", "[data-act]", (e) => {
				if ($(e.currentTarget).attr("data-act") === "logout") return frappe.app.logout();
				normcore.shell.open_native_list();
			});
		}
		$header.html(header_html(route));
	}

	// Danh sách gốc của Desk vẫn mở được từ menu người dùng hoặc khi đường dẫn mang bộ lọc.
	function should_redirect(route) {
		const plain = route[0] === "List" && route[1] === LIST && (!route[2] || route[2] === "List");
		const filtered = window.location.search || Object.keys(frappe.route_options || {}).length;
		return plain && !filtered && !native_list && can_open("procedure-hub");
	}

	normcore.shell.open_native_list = function () {
		native_list = true;
		frappe.set_route("List", LIST, "List");
	};

	normcore.shell.sync = function () {
		const route = frappe.get_route() || [];
		if (should_redirect(route)) {
			frappe.route_flags.replace_route = true;
			frappe.set_route("procedure-hub");
			return;
		}
		if (route[0] === "procedure-hub") native_list = false;
		const on = PAGES.includes(route[0]);
		document.body.classList.toggle("nc-shell", on);
		document.body.classList.toggle("nc-shell--bare", on && route[0] !== "review-queue");
		if (on) render(route);
	};

	frappe.router.on("change", normcore.shell.sync);
})();
