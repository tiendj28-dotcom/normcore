<template>
	<div class="nc-ph">
		<header class="nc-ph__head">
			<div>
				<h1 class="nc-ph__title">{{ view === "tasks" ? t("My tasks") : __("Technical procedures") }}</h1>
				<p class="nc-ph__muted">
					<template v-if="view === 'tasks'">{{ tasks ? __("{0} tasks waiting", [tasks.total]) : error ? "" : __("Loading...") }}</template>
					<template v-else>{{ __("Procedures you can view. To change an issued procedure, create a new version.") }}</template>
				</p>
			</div>
			<button v-if="canCreate" type="button" class="nc-ph__btn nc-ph__btn--primary" @click="startNew">{{ __("Draft a new procedure") }}</button>
		</header>

		<div v-if="error" class="nc-ph__error" role="alert">
			{{ error }} <button type="button" class="nc-ph__btn" @click="reload">{{ __("Retry") }}</button>
		</div>

		<section v-if="view === 'tasks' && tasks" class="nc-ph__cards" :aria-label="__('Tasks to handle')">
			<p v-if="!tasks.cards.length" class="nc-ph__card nc-ph__muted">{{ __("Nothing is waiting for you.") }}</p>
			<article v-for="c in tasks.cards" :key="c.kind + c.name" class="nc-ph__card">
				<div class="nc-ph__pills">
					<span class="nc-ph__pill" :class="'nc-ph__pill--' + color(c.state)">{{ __(c.state) }}</span>
					<span v-if="c.returned" class="nc-ph__pill nc-ph__pill--orange">{{ __("Returned for changes") }}</span>
					<span v-if="c.overdue" class="nc-ph__pill nc-ph__pill--red">{{ __("Overdue", null, "Procedure Hub") }}</span>
					<span v-if="c.kind === 'review'" class="nc-ph__pill nc-ph__pill--red">{{ __("Needs review") }}</span>
				</div>
				<h2 class="nc-ph__cardtitle">{{ c.service_name }}</h2>
				<p class="nc-ph__muted nc-ph__grow">{{ cardText(c) }}</p>
				<div><a class="nc-ph__btn" :class="{ 'nc-ph__btn--primary': c.kind === 'approve' }" :href="cardHref(c)">{{ cardAction(c) }}</a></div>
			</article>
			<p v-if="tasks.total > tasks.cards.length" class="nc-ph__more nc-ph__muted">
				{{ __("and {0} more", [tasks.total - tasks.cards.length]) }} · <a :href="url('procedure-hub')">{{ __("See all procedures") }}</a>
			</p>
		</section>

		<section class="nc-ph__panel">
			<h2 v-if="view === 'tasks'" class="nc-ph__h2">{{ __("Department services") }}</h2>
			<div class="nc-ph__filters">
				<label class="nc-ph__field nc-ph__field--wide">
					<span>{{ view === "tasks" ? __("Find a service") : __("Find a procedure") }}</span>
					<input v-model="search" type="search" :placeholder="view === 'tasks' ? __('Service code or name') : __('Code, service name or decision number')" @input="onSearch" />
				</label>
				<label v-if="view === 'list'" class="nc-ph__field">
					<span>{{ __("Department") }}</span>
					<select v-model="department" @change="load(0)">
						<option value="">{{ __("All departments in your scope") }}</option>
						<option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name }}</option>
					</select>
				</label>
			</div>
			<div class="nc-ph__chips" role="group" :aria-label="__('Filter by status', null, 'Procedure Hub')">
				<button v-for="g in groups" :key="g.key" type="button" class="nc-ph__chip" :aria-pressed="group === g.key ? 'true' : 'false'" @click="pick(g.key)">
					{{ g.label }}<template v-if="counts"> · {{ counts[g.key] }}</template>
				</button>
			</div>
			<p class="nc-ph__muted" role="status">{{ loading ? __("Loading...") : __("Showing {0} of {1}", [rows.length, total]) }}</p>

			<div v-if="rows.length" class="nc-ph__scroll">
				<table v-if="view === 'list'" class="nc-ph__table">
					<thead>
						<tr>
							<th scope="col">{{ t("Procedure") }}</th>
							<th scope="col">{{ __("Department") }}</th>
							<th scope="col" class="nc-ph__num">{{ __("Version") }}</th>
							<th scope="col">{{ __("Status") }}</th>
							<th scope="col">{{ t("Updated on") }}</th>
						</tr>
					</thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<th scope="row"><div class="nc-ph__code">{{ r.technical_service }}</div><a :href="url('procedure-editor', r.name)">{{ r.service_name }}</a></th>
							<td>{{ r.department_name }}</td>
							<td class="nc-ph__num">{{ r.version_no }}</td>
							<td>
								<div class="nc-ph__pills">
									<span class="nc-ph__pill" :class="'nc-ph__pill--' + color(r.workflow_state)">{{ __(r.workflow_state) }}</span>
									<span v-if="needsReview(r)" class="nc-ph__pill nc-ph__pill--red">{{ __("Needs review") }}</span>
								</div>
								<div v-if="rowNote(r)" class="nc-ph__note">{{ rowNote(r) }}</div>
							</td>
							<td>{{ date(r.modified) }}</td>
						</tr>
					</tbody>
				</table>
				<table v-else class="nc-ph__table">
					<thead>
						<tr>
							<th scope="col">{{ __("Technical service") }}</th>
							<th scope="col">{{ t("Procedure") }}</th>
							<th scope="col">{{ __("Data chain") }}</th>
							<th scope="col">{{ __("Actions") }}</th>
						</tr>
					</thead>
					<tbody>
						<tr v-for="r in rows" :key="r.service">
							<th scope="row"><div class="nc-ph__code">{{ r.service }}</div>{{ r.service_name }}</th>
							<td>
								<div class="nc-ph__pills">
									<span class="nc-ph__pill" :class="'nc-ph__pill--' + color(r.state)">{{ r.state ? __(r.state) + " · v" + r.version_no : __("No procedure yet") }}</span>
									<span v-if="r.needs_review" class="nc-ph__pill nc-ph__pill--red">{{ __("Needs review") }}</span>
								</div>
							</td>
							<td>
								<span class="nc-ph__dots" aria-hidden="true"><i v-for="d in r.dots" :key="d.key" :class="{ 'is-on': d.state === 'ok' }"></i></span>
								<span class="nc-ph__muted">{{ __(r.label) }}</span>
							</td>
							<td>
								<a v-if="r.procedure" :href="url('procedure-editor', r.procedure)">{{ r.state === "Nháp" ? __("Continue drafting") : t("Open") }}</a>
								<button v-else-if="canCreate" type="button" class="nc-ph__textbtn" @click="start(r.service, r.service_name)">{{ __("Draft procedure") }}</button>
							</td>
						</tr>
					</tbody>
				</table>
			</div>
			<p v-else-if="!loading && !error" class="nc-ph__empty">{{ __("Nothing matches this filter.") }}</p>
			<button v-if="rows.length < total" type="button" class="nc-ph__btn" :disabled="loading" @click="load(rows.length)">{{ __("Show more", null, "Procedure Hub") }}</button>
		</section>
	</div>
</template>

<script>
const API = "normcore.api.procedure_hub.";
const COLORS = {
	"Chờ trưởng khoa duyệt": "orange",
	"Chờ hội đồng thẩm định": "orange",
	"Chờ ban hành": "purple",
	"Đã ban hành": "green",
	"Đã thu hồi": "red",
};

export default {
	name: "ProcedureHub",
	data() {
		return {
			view: "list",
			search: "",
			department: "",
			group: "all",
			rows: [],
			total: 0,
			counts: null,
			departments: [],
			tasks: null,
			loading: false,
			error: "",
			request: 0,
		};
	},
	computed: {
		canCreate() {
			return frappe.model.can_create("NC Clinical Procedure");
		},
		groups() {
			const all = { key: "all", label: this.t("All") };
			const draft = { key: "draft", label: __("Nháp") };
			const pending = { key: "pending", label: __("In approval") };
			const published = { key: "published", label: __("Đã ban hành") };
			if (this.view === "tasks") return [all, { key: "none", label: __("No procedure yet") }, draft, pending, published];
			return [all, draft, pending, published, { key: "review", label: __("Needs review") }, { key: "closed", label: __("Replaced or withdrawn") }];
		},
	},
	methods: {
		// Từ ngắn dễ bị app khác dịch đè nên dịch theo ngữ cảnh
		t(text) {
			const labels = {
				"My tasks": __("My tasks", null, "Procedure Hub"),
				Procedure: __("Procedure", null, "Normcore Chain"),
				"Updated on": __("Updated on", null, "Procedure Hub"),
				Open: __("Open", null, "Procedure Hub"),
				All: __("All", null, "Procedure Hub"),
			};
			return labels[text];
		},
		show(view) {
			if (view !== this.view) Object.assign(this, { view, search: "", department: "", group: "all", rows: [], total: 0, counts: null });
			this.reload();
		},
		reload() {
			this.error = "";
			if (this.view === "tasks") this.loadTasks();
			return this.load(0);
		},
		call(method, args) {
			return new Promise((resolve, reject) => frappe.call({ method: API + method, type: "GET", args, callback: (r) => resolve(r.message), error: reject }));
		},
		loadTasks() {
			return this.call("get_tasks", {}).then((r) => (this.tasks = r), () => (this.error = __("Could not load the list.")));
		},
		load(start) {
			const id = ++this.request; // bỏ kết quả của lần gọi cũ khi người dùng gõ tiếp
			const list = this.view === "list";
			this.loading = true;
			const args = { search: this.search, group: this.group, start };
			if (list) args.department = this.department;
			return this.call(list ? "get_procedures" : "get_services", args).then(
				(r) => {
					if (id !== this.request) return;
					this.rows = start ? this.rows.concat(r.rows) : r.rows;
					this.total = r.total;
					this.counts = r.counts;
					if (r.departments) this.departments = r.departments;
					this.loading = false;
				},
				() => {
					if (id !== this.request) return;
					this.loading = false;
					this.error = __("Could not load the list.");
				}
			);
		},
		pick(group) {
			this.group = group;
			this.load(0);
		},
		onSearch() {
			clearTimeout(this.timer);
			this.timer = setTimeout(() => this.load(0), 300);
		},
		url(...route) {
			return frappe.router.make_url(route);
		},
		color(state) {
			return COLORS[state] || "gray";
		},
		date(value) {
			return value ? frappe.datetime.str_to_user(String(value).slice(0, 10)) : "";
		},
		needsReview(r) {
			return !!r.needs_review && r.workflow_state === "Đã ban hành";
		},
		rowNote(r) {
			if (r.waiting_since) return __("Waiting for you since {0}", [this.date(r.waiting_since)]);
			if (r.workflow_state === "Nháp" && r.version_no > 1) return __("Revision of version {0}", [r.version_no - 1]);
			if (r.workflow_state === "Đã ban hành" && r.effective_date) return __("Effective from {0}", [this.date(r.effective_date)]);
			return "";
		},
		cardText(c) {
			if (c.kind === "approve") return __("Waiting for you since {0}", [this.date(c.since)]);
			if (c.kind === "review") return __("A cited guideline is no longer in force.");
			if (c.returned) return __("Returned on {0}: {1}", [this.date(c.returned.at), c.returned.reason || __("No reason given.")]);
			return __("Your draft, version {0}.", [c.version_no]);
		},
		cardAction(c) {
			if (c.kind === "approve") return __("Review and decide");
			if (c.kind === "review") return __("Open review queue");
			return c.returned ? __("View comments") : __("Continue drafting");
		},
		cardHref(c) {
			return c.kind === "review" ? this.url("review-queue") : this.url("procedure-editor", c.name);
		},
		startNew() {
			frappe.prompt(
				[{ fieldname: "service", fieldtype: "Link", options: "NC Technical Service", label: __("Technical service"), reqd: 1 }],
				({ service }) => frappe.db.get_value("NC Technical Service", service, "service_name").then((r) => this.start(service, (r.message || {}).service_name)),
				__("Draft a new procedure"),
				__("Continue", null, "Procedure Hub")
			);
		},
		// Cùng luồng với form Dịch vụ kỹ thuật: có AI thì mở hộp thoại ba bước, không thì tạo bản nháp trống
		start(service, service_name) {
			if (normcore.ai.enabled()) {
				frappe.require("/assets/normcore/js/ai_draft_dialog.js", () => normcore.procedure.open_ai_draft_dialog({ technical_service: service, service_name }));
				return;
			}
			frappe.prompt(
				[{ fieldname: "department", fieldtype: "Link", options: "NC Department", label: __("Department"), reqd: 1 }],
				({ department }) =>
					frappe.call({
						method: "normcore.api.procedure.create_procedure",
						args: { technical_service: service, department },
						callback: (r) => frappe.set_route("procedure-editor", r.message.name),
					}),
				__("Draft procedure"),
				__("Create")
			);
		},
	},
};
</script>

<style>
.nc-ph {
	display: flex;
	flex-direction: column;
	gap: 24px;
	padding: 32px 0 64px;
	color: var(--nc-text);
	font-size: 15px;
	line-height: 22px;
}
.nc-ph p,
.nc-ph h1,
.nc-ph h2 {
	margin: 0;
	color: inherit;
}
.nc-ph a,
.nc-ph__textbtn {
	color: var(--nc-accent);
	font-weight: 600;
}
.nc-ph :focus-visible {
	outline: 2px solid var(--nc-accent);
	outline-offset: 2px;
}
.nc-ph__head {
	display: flex;
	flex-wrap: wrap;
	align-items: flex-end;
	justify-content: space-between;
	gap: 16px;
}
.nc-ph .nc-ph__title {
	font-size: 28px;
	line-height: 36px;
	font-weight: 600;
}
.nc-ph .nc-ph__h2 {
	font-size: 20px;
	line-height: 28px;
	font-weight: 600;
}
.nc-ph .nc-ph__muted,
.nc-ph__note {
	color: var(--nc-muted);
}
.nc-ph .nc-ph__btn {
	display: inline-flex;
	align-items: center;
	justify-content: center;
	min-height: 44px;
	padding: 0 20px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 8px;
	background: var(--nc-surface);
	color: var(--nc-text);
	font-size: 15px;
	font-weight: 600;
	text-decoration: none;
}
.nc-ph .nc-ph__btn--primary {
	border-color: var(--nc-strong);
	background: var(--nc-strong);
	color: var(--nc-on-strong);
}
.nc-ph__textbtn {
	min-height: 44px;
	padding: 0;
	border: 0;
	background: transparent;
}
.nc-ph__cards {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(min(320px, 100%), 1fr));
	gap: 24px;
}
.nc-ph__card,
.nc-ph__panel {
	display: flex;
	flex-direction: column;
	gap: 12px;
	min-width: 0;
	padding: 24px;
	border: 1px solid var(--nc-line);
	border-radius: 16px;
	background: var(--nc-surface);
}
.nc-ph__panel {
	gap: 16px;
	align-items: stretch;
}
.nc-ph__panel > .nc-ph__btn {
	align-self: center;
}
.nc-ph .nc-ph__cardtitle {
	font-size: 16px;
	line-height: 24px;
	font-weight: 600;
}
.nc-ph__grow {
	flex-grow: 1;
	overflow-wrap: anywhere;
}
.nc-ph__more {
	grid-column: 1 / -1;
}
.nc-ph__error {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 12px;
	padding: 12px 16px;
	border-radius: 8px;
	background: var(--nc-red-bg);
	color: var(--nc-red);
}
.nc-ph__filters {
	display: flex;
	flex-wrap: wrap;
	gap: 16px;
}
.nc-ph__field {
	flex: 1 1 220px;
	max-width: 280px;
	margin: 0;
	color: var(--nc-text);
	font-size: 14px;
	font-weight: 600;
}
.nc-ph__field--wide {
	flex-basis: 320px;
	max-width: 420px;
}
.nc-ph__field input,
.nc-ph__field select {
	display: block;
	box-sizing: border-box;
	width: 100%;
	min-height: 44px;
	margin-top: 6px;
	padding: 10px 12px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 4px;
	background: var(--nc-surface);
	color: var(--nc-text);
	font-size: 16px;
	font-weight: 400;
}
.nc-ph__chips,
.nc-ph__pills {
	display: flex;
	flex-wrap: wrap;
	gap: 8px;
}
.nc-ph__chip {
	min-height: 44px;
	padding: 0 16px;
	border: 1px solid var(--nc-line);
	border-radius: 999px;
	background: var(--nc-surface);
	color: var(--nc-text);
	font-size: 14px;
	font-weight: 500;
}
.nc-ph__chip[aria-pressed="true"] {
	border-color: var(--nc-strong);
	background: var(--nc-strong);
	color: var(--nc-on-strong);
}
.nc-ph__pill {
	display: inline-flex;
	align-items: center;
	gap: 6px;
	padding: 2px 10px;
	border-radius: 999px;
	background: var(--nc-ground);
	color: var(--nc-muted);
	font-size: 13px;
	line-height: 20px;
	font-weight: 600;
	white-space: nowrap;
}
.nc-ph__pill::before {
	content: "";
	width: 6px;
	height: 6px;
	border-radius: 999px;
	background: currentColor;
}
.nc-ph__pill--orange {
	background: var(--nc-orange-bg);
	color: var(--nc-orange);
}
.nc-ph__pill--green {
	background: var(--nc-green-bg);
	color: var(--nc-green);
}
.nc-ph__pill--red {
	background: var(--nc-red-bg);
	color: var(--nc-red);
}
.nc-ph__pill--purple {
	background: var(--nc-purple-bg);
	color: var(--nc-purple);
}
.nc-ph__scroll {
	overflow-x: auto;
	border: 1px solid var(--nc-line);
	border-radius: 8px;
}
.nc-ph__table {
	width: 100%;
	min-width: 820px;
	border-collapse: separate;
	border-spacing: 0;
}
.nc-ph__table th,
.nc-ph__table td {
	padding: 12px;
	border-bottom: 1px solid var(--nc-line);
	font-weight: 400;
	text-align: left;
	vertical-align: top;
}
.nc-ph__table tbody th {
	width: 36%;
}
.nc-ph__table tbody tr:last-child > * {
	border-bottom: 0;
}
.nc-ph__table thead th {
	background: var(--nc-ground);
	color: var(--nc-muted);
	font-size: 13px;
	font-weight: 600;
	white-space: nowrap;
}
.nc-ph__table .nc-ph__num {
	text-align: right;
	font-variant-numeric: tabular-nums;
}
.nc-ph__code {
	color: var(--nc-muted);
	font-size: 13px;
	line-height: 20px;
	font-weight: 700;
}
.nc-ph__note {
	font-size: 13px;
	line-height: 20px;
}
.nc-ph__dots {
	display: inline-flex;
	gap: 4px;
	margin-right: 8px;
}
.nc-ph__dots i {
	box-sizing: border-box;
	width: 10px;
	height: 10px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 999px;
}
.nc-ph__dots i.is-on {
	border-color: var(--nc-accent);
	background: var(--nc-accent);
}
.nc-ph__empty {
	padding: 24px;
	border-radius: 8px;
	background: var(--nc-ground);
	color: var(--nc-muted);
	text-align: center;
}
</style>
