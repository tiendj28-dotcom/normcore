<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tbar">
				<label>{{ __("Tìm") }}<input :value="search" type="search" :placeholder="__('Tên hoặc mã')" @input="onSearch" /></label>
				<label v-if="hasDept">{{ __("Khoa") }}<select v-model="picked.department"><option value="">{{ __("Tất cả khoa") }}</option><option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name }}</option></select></label>
				<label v-for="f in filters" :key="f[0]">{{ __(f[1]) }}<select v-model="picked[f[0]]"><option value="">{{ __("Tất cả") }}</option><option v-for="o in f[2]" :key="String(o[0])" :value="o[0]">{{ __(o[1]) }}</option></select></label>
			</div>
			<div v-if="addHref || action || (bulk && !readOnly)" class="bs">
				<a v-if="addHref" class="b p" :href="addHref">{{ addLabel }}</a>
				<button v-if="action" type="button" class="b" :disabled="acting" @click="act">{{ __(action.label) }}</button>
				<template v-if="bulk && !readOnly"><button v-for="b in bulk" :key="b.method" type="button" class="b" :disabled="acting || !chosen.length" @click="actBulk(b)">{{ __(b.label) }} ({{ chosen.length }})</button></template>
				<span v-if="actError" class="note e pre" role="alert">{{ actError }}</span>
			</div>
			<div class="tw" :aria-busy="busy ? 'true' : 'false'">
				<table class="t">
					<thead><tr>
						<th v-if="bulk && !readOnly"><input type="checkbox" :aria-label="__('Chọn cả trang')" :checked="rows.length > 0 && chosen.length === rows.length" @change="chosen = $event.target.checked ? rows.map((r) => r.name) : []" /></th>
						<th v-for="c in columns" :key="c[0]" :class="c[2] === 'num' ? 'num' : ''" :aria-sort="sort.field === c[0] ? (sort.dir === 'asc' ? 'ascending' : 'descending') : 'none'"><button type="button" class="srt" @click="sortBy(c[0])">{{ __(c[1]) }} {{ sort.field === c[0] ? (sort.dir === "asc" ? "↑" : "↓") : "" }}</button></th>
						<th v-if="extra" class="num">{{ __(extra.label) }}</th><th></th>
					</tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td v-if="bulk && !readOnly"><input v-model="chosen" type="checkbox" :value="r.name" :aria-label="__('Chọn {0}', [r.name])" /></td>
							<td v-for="(c, i) in columns" :key="c[0]" :class="c[2] === 'num' ? 'num' : ''"><NcName v-if="i === 0 && c[2] !== 'num' && String(r[c[0]]) !== r.name" :name="cell(r, c)" :code="r.name" /><template v-else>{{ cell(r, c) }}</template></td>
							<td v-if="extra" class="num">{{ extraOf(r) }}</td>
							<td class="nw"><slot name="row" :row="r" /><a v-if="open" class="b s" :href="open(r.name)">{{ readOnly ? __("Xem") : __("Mở") }}</a></td>
						</tr>
						<tr v-if="!rows.length"><td :colspan="columns.length + 3" class="mut">{{ filtered ? __("Không có bản ghi khớp bộ lọc.") : emptyText || __("Chưa có bản ghi nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="total" @go="go" />
		</section>
		<slot name="extra" />
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "./NcScreen.vue";
import NcName from "./NcName.vue";
import NcPager from "./NcPager.vue";
import { call, getList } from "../api.js";
import { useLoad, toast } from "../load.js";
import { LINKS, withNames } from "../names.js";
import { n0, n2, ngay } from "../format.js";
import { __ } from "../i18n.js";

const SIZE = 50;
// Danh sách một DocType qua API chuẩn của Frappe (quyền do máy chủ kiểm): tìm, lọc, sắp xếp, phân trang ở máy chủ
// (NORM-115 C10); cột liên kết hiện tên thay mã (C1). Mặc định lọc khoa của người dùng khi họ chỉ có một khoa.
export default {
	name: "NcList",
	components: { NcScreen, NcName, NcPager },
	props: {
		doctype: { type: String, required: true },
		columns: { type: Array, required: true }, // [[trường, nhãn, kiểu: num|date|check]]
		filters: { type: Array, default: () => [] }, // [[trường, nhãn, [[giá trị, nhãn]], tìm?(giá trị) → các mã]]: có hàm thứ tư thì lọc theo mã nó trả
		base: { type: Object, default: () => ({}) }, // điều kiện cố định
		extra: { type: Object, default: null }, // { label, load(rows) → {name: giá trị}, format }
		arg: { type: String, default: "" }, // từ khóa tìm có sẵn trong địa chỉ
		open: { type: Function, default: null }, // tên bản ghi → địa chỉ form; bỏ trống thì không có nút mở
		addHref: { type: String, default: "" }, // địa chỉ form thêm mới
		addLabel: { type: String, default: "" },
		action: { type: Object, default: null }, // { label, method, done(kết quả) → câu báo }
		bulk: { type: Array, default: null }, // [{ label, method, done(số dòng) → câu báo }]: gọi method với { names }
		title: String,
		sub: { type: String, default: "" },
		emptyText: { type: String, default: "" },
		readOnly: Boolean,
		orderBy: { type: String, default: "modified desc" },
	},
	setup(props) {
		const mine = ((window.nc_boot.boot || {}).departments || []).length === 1 ? window.nc_boot.boot.departments[0] : "";
		const hasDept = props.columns.some((c) => c[0] === "department");
		const search = ref(props.arg);
		const applied = ref(props.arg);
		const picked = reactive({ ...(hasDept ? { department: mine } : {}), ...Object.fromEntries(props.filters.map((f) => [f[0], ""])) });
		const sort = reactive({ field: "", dir: "asc" });
		const start = ref(0);
		const total = ref(0);
		const rows = ref([]);
		const values = ref({});
		const chosen = ref([]);
		const departments = ref([]);
		const busy = ref(false);
		const fields = props.columns.map((c) => c[0]);
		async function orFilters() {
			const q = applied.value.trim();
			if (!q) return null;
			const like = "%" + q + "%";
			const out = [["name", "like", like]];
			for (const c of props.columns) {
				if (LINKS[c[0]]) {
					try {
						const found = await getList(LINKS[c[0]][0], { [LINKS[c[0]][1]]: ["like", like] }, ["name"], { limit_page_length: 200 });
						if (found.length) out.push([c[0], "in", found.map((x) => x.name)]);
					} catch (e) {
						/* không đọc được danh mục liên kết: chỉ tìm theo mã */
					}
				}
				if (!c[2] || c[2] === "map") out.push([c[0], "like", like]);
			}
			return out;
		}
		let token = 0;
		async function fetchPage() {
			const my = ++token;
			busy.value = true;
			try {
				const finders = Object.fromEntries(props.filters.filter((f) => f[3]).map((f) => [f[0], f[3]]));
				const filters = { ...props.base, ...Object.fromEntries(Object.entries(picked).filter(([k, v]) => v !== "" && !finders[k])) };
				for (const k of Object.keys(finders)) if (picked[k] !== "") filters.name = ["in", [...(await finders[k](picked[k])), ""]];
				const or_filters = await orFilters();
				const [found, count] = await Promise.all([
					getList(props.doctype, filters, ["name", ...fields], { or_filters, limit_start: start.value, limit_page_length: SIZE, order_by: sort.field ? sort.field + " " + sort.dir : props.orderBy }),
					call("frappe.desk.reportview.get_count", { doctype: props.doctype, filters, or_filters }),
				]);
				const named = await withNames(found, fields);
				if (my !== token) return;
				rows.value = named;
				total.value = Number(count) || 0;
				values.value = {};
				chosen.value = [];
				if (props.extra && named.length)
					props.extra.load(named.map((r) => r.name)).then((v) => my === token && (values.value = v || {})).catch(() => {});
			} finally {
				if (my === token) busy.value = false;
			}
		}
		const { state, error, reload, refresh } = useLoad(async () => {
			if (hasDept && !departments.value.length) departments.value = await getList("NC Department", null, ["name", "department_name"], { order_by: "department_name asc" }).catch(() => []);
			await fetchPage();
		});
		const again = () => ((start.value = 0), refresh());
		watch([applied, picked, sort], again);
		const acting = ref(false);
		const actError = ref("");
		async function act() {
			acting.value = true;
			actError.value = "";
			try {
				toast(props.action.done(await call(props.action.method)));
				await refresh();
			} catch (e) {
				actError.value = e.message;
			} finally {
				acting.value = false;
			}
		}
		// Làm một việc cho nhiều dòng: máy chủ trả { errors: [{ name, message }] } cho dòng không làm được.
		async function actBulk(b) {
			acting.value = true;
			actError.value = "";
			try {
				const n = chosen.value.length;
				const errors = ((await call(b.method, { names: chosen.value })) || {}).errors || [];
				await refresh();
				if (n > errors.length) toast(b.done(n - errors.length));
				actError.value = errors.map((e) => e.name + ": " + e.message).join("\n");
			} catch (e) {
				actError.value = e.message;
			} finally {
				acting.value = false;
			}
		}
		let timer = 0;
		const cell = (r, c) => {
			const v = r[c[0]];
			if (v == null || v === "") return "—";
			if (r[c[0] + "_label"]) return r[c[0] + "_label"];
			if (c[2] === "map") return __(c[3][v] || v);
			if (c[2] === "num") return Number.isInteger(+v) ? n0(v) : n2(v);
			if (c[2] === "date") return ngay(v);
			if (c[2] === "check") return +v ? __("Có") : __("Không");
			return v;
		};
		return {
			search, picked, sort, start, total, rows, departments, busy, hasDept, state, error, reload, refresh, cell, acting, actError, act, actBulk, chosen, __,
			filtered: computed(() => !!applied.value || Object.values(picked).some((v) => v !== "")),
			extraOf: (r) => (r.name in values.value && values.value[r.name] != null ? props.extra.format(values.value[r.name]) : "—"),
			onSearch: (e) => {
				search.value = e.target.value;
				clearTimeout(timer);
				timer = setTimeout(() => (applied.value = search.value), 300);
			},
			sortBy: (f) => {
				if (sort.field === f) sort.dir = sort.dir === "asc" ? "desc" : "asc";
				else Object.assign(sort, { field: f, dir: "asc" });
			},
			go: (n) => ((start.value = n), refresh()),
		};
	},
};
</script>
