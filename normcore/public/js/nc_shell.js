// AMD-QTKT-UI-02: khung riêng của phân hệ Quy trình. Ở các trang dưới đây, khung Desk (menu trái, thanh trên) được
// ẩn và thay bằng thanh NormCore. Chỉ đổi cách trình bày: quyền do máy chủ kiểm. Kiểu ở /assets/normcore/css/normcore.css.
frappe.provide("normcore.shell");

(function () {
	const PAGES = ["procedure-hub", "procedure-editor", "review-queue"];
	const LIST = "NC Clinical Procedure";
	const CTX = "Procedure Hub"; // tránh bản dịch chung của app khác
	const esc = (v) => frappe.utils.escape_html(String(v == null ? "" : v));
	const url = (...route) => frappe.router.make_url(route);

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
				frappe.set_route("List", LIST, "List");
			});
		}
		$header.html(header_html(route));
	}

	normcore.shell.sync = function () {
		const route = frappe.get_route() || [];
		const on = PAGES.includes(route[0]);
		document.body.classList.toggle("nc-shell", on);
		document.body.classList.toggle("nc-shell--bare", on && route[0] !== "review-queue");
		if (on) render(route);
	};

	frappe.router.on("change", normcore.shell.sync);
})();
