<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tbar">
				<label>{{ __("Tìm") }}<input :value="search" type="search" :placeholder="__('Tên hoặc mã')" @input="onSearch" /></label>
				<label v-if="hasDept">{{ __("Khoa") }}<select v-model="picked.department"><option value="">{{ __("Tất cả khoa") }}</option><option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name }}</option></select></label>
				<label v-for="f in ownFilters" :key="f[0]">{{ __(f[1]) }}<select v-model="picked[f[0]]"><option value="">{{ __("Tất cả") }}</option><option v-for="o in f[2]" :key="String(o[0])" :value="o[0]">{{ __(o[1]) }}</option></select></label>
				<template v-for="f in stdFilters" :key="'s' + f.fieldname">
					<NcPicker v-if="f.fieldtype === 'Link' && f.options !== 'User'" v-model="std[f.fieldname]" :doctype="f.options" :title-field="f.title_field || ''" :label="f.label" />
					<label v-else>{{ f.label }}
						<select v-if="f.fieldtype === 'Check'" :value="std[f.fieldname] || ''" @change="std[f.fieldname] = $event.target.value"><option value="">{{ __("Tất cả") }}</option><option value="1">{{ __("Có") }}</option><option value="0">{{ __("Không") }}</option></select>
						<select v-else-if="f.fieldtype === 'Select'" :value="std[f.fieldname] || ''" @change="std[f.fieldname] = $event.target.value"><option value="">{{ __("Tất cả") }}</option><option v-for="o in choices(f)" :key="o" :value="o">{{ show(f, o) }}</option></select>
						<input v-else v-model.lazy="std[f.fieldname]" :type="['Date', 'Datetime'].includes(f.fieldtype) ? 'date' : 'text'" /></label>
				</template>
			</div>
			<div v-if="spec && more.length" class="nc-conds">
				<div v-for="(c, i) in more" :key="i" class="nc-cond">
					<label>{{ __("Trường") }}<select v-model="c.field" @change="((c.op = opsOf(c.field)[0][0]), (c.value = ''))"><option value="">—</option><option v-for="f in condFields" :key="f.fieldname" :value="f.fieldname">{{ f.label }}</option></select></label>
					<label>{{ __("Điều kiện") }}<select v-model="c.op"><option v-for="o in opsOf(c.field)" :key="o[0]" :value="o[0]">{{ __(o[1]) }}</option></select></label>
					<template v-if="c.field && !['set', 'not set'].includes(c.op)">
						<NcPicker v-if="fieldOf(c.field).fieldtype === 'Link' && c.op !== 'like' && fieldOf(c.field).options !== 'User'" v-model="c.value" :doctype="fieldOf(c.field).options" :title-field="fieldOf(c.field).title_field || ''" :label="__('Giá trị')" />
						<label v-else>{{ __("Giá trị") }}
							<select v-if="fieldOf(c.field).fieldtype === 'Check'" v-model="c.value"><option value="">—</option><option value="1">{{ __("Có") }}</option><option value="0">{{ __("Không") }}</option></select>
							<select v-else-if="fieldOf(c.field).fieldtype === 'Select' && c.op !== 'like'" v-model="c.value"><option value="">—</option><option v-for="o in choices(fieldOf(c.field))" :key="o" :value="o">{{ show(fieldOf(c.field), o) }}</option></select>
							<input v-else v-model.lazy="c.value" :type="['Date', 'Datetime'].includes(fieldOf(c.field).fieldtype) ? 'date' : 'text'" /></label>
					</template>
					<button type="button" class="b s" @click="more.splice(i, 1)">{{ __("Bỏ điều kiện {0}", [i + 1]) }}</button>
				</div>
			</div>
			<div v-if="spec" class="bs nc-tools">
				<button type="button" class="b s" @click="more.push({ field: '', op: '=', value: '' })">{{ __("Thêm điều kiện lọc") }}</button>
				<button v-if="filtered" type="button" class="b s" @click="clearAll">{{ __("Bỏ lọc") }}</button>
				<button type="button" class="b s" :aria-expanded="picking ? 'true' : 'false'" @click="picking = !picking">{{ __("Chọn cột") }}</button>
				<button v-if="spec.can_export" type="button" class="b s" :disabled="acting" @click="exportList">{{ chosen.length ? __("Tải Excel ({0} dòng chọn)", [chosen.length]) : __("Tải Excel") }}</button>
				<button v-if="canEditMany" type="button" class="b s" :disabled="acting || !chosen.length" @click="((many = { field: '', value: '' }), (actError = ''))">{{ __("Sửa các dòng chọn ({0})", [chosen.length]) }}</button>
				<button v-if="canDeleteMany" type="button" class="b s" :disabled="acting || !chosen.length" @click="((removing = true), (actError = ''))">{{ __("Xóa các dòng chọn ({0})", [chosen.length]) }}</button>
				<span v-if="actError && !canAdd && !action && !(bulk && !readOnly)" class="note e pre" role="alert">{{ actError }}</span>
			</div>
			<fieldset v-if="picking && spec" class="nc-cols"><legend>{{ __("Cột hiện trong danh sách") }}</legend>
				<label v-for="f in spec.fields.filter((x) => x.fieldname !== 'name')" :key="f.fieldname"><input type="checkbox" :checked="cols.some((c) => c[0] === f.fieldname)" @change="toggleCol(f)" /> {{ f.label }}</label>
				<button v-if="custom" type="button" class="b s" @click="resetCols">{{ __("Về cột mặc định") }}</button>
			</fieldset>
			<div v-if="canAdd || action || (bulk && !readOnly)" class="bs">
				<a v-if="canAdd" class="b p" :href="addHref">{{ addLabel }}</a>
				<button v-if="action" type="button" class="b" :disabled="acting" @click="act">{{ __(action.label) }}</button>
				<template v-if="bulk && !readOnly"><button v-for="b in bulk" :key="b.method" type="button" class="b" :disabled="acting || !chosen.length" @click="b.confirm ? ((asking = b), (actError = '')) : actBulk(b)">{{ __(b.label) }} ({{ chosen.length }})</button></template>
				<span v-if="actError" class="note e pre" role="alert">{{ actError }}</span>
			</div>
			<div class="tw" :aria-busy="busy ? 'true' : 'false'">
				<table class="t">
					<thead><tr>
						<th v-if="selectable"><input type="checkbox" :aria-label="__('Chọn cả trang')" :checked="rows.length > 0 && chosen.length === rows.length" @change="chosen = $event.target.checked ? rows.map((r) => r.name) : []" /></th>
						<th v-for="c in cols" :key="c[0]" :class="c[2] === 'num' ? 'num' : ''" :aria-sort="sort.field === c[0] ? (sort.dir === 'asc' ? 'ascending' : 'descending') : 'none'"><button type="button" class="srt" @click="sortBy(c[0])">{{ __(c[1]) }} {{ sort.field === c[0] ? (sort.dir === "asc" ? "↑" : "↓") : "" }}</button></th>
						<th v-if="extra" class="num">{{ __(extra.label) }}</th><th></th>
					</tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td v-if="selectable"><input v-model="chosen" type="checkbox" :value="r.name" :aria-label="__('Chọn {0}', [r.name])" /></td>
							<td v-for="(c, i) in cols" :key="c[0]" :class="c[2] === 'num' ? 'num' : ''"><NcName v-if="i === 0 && c[2] !== 'num' && String(r[c[0]]) !== r.name" :name="cell(r, c)" :code="r.name" /><template v-else>{{ cell(r, c) }}</template></td>
							<td v-if="extra" class="num">{{ extraOf(r) }}</td>
							<td class="nw"><slot name="row" :row="r" /><a v-if="open" class="b s" :href="open(r.name)">{{ readOnly ? __("Xem") : __("Mở") }}</a></td>
						</tr>
						<tr v-if="!rows.length"><td :colspan="cols.length + 3" class="mut">{{ filtered ? __("Không có bản ghi khớp bộ lọc.") : emptyText || __("Chưa có bản ghi nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="total" @go="go" />
		</section>
		<NcConfirm v-if="removing" :title="__('Xóa {0} dòng', [chosen.length])" :ok-label="__('Xóa')" :consequence="__('Các bản ghi bị xóa hẳn, không lấy lại được. Bản ghi đang được dùng ở nơi khác thì được giữ lại và báo tên.')" :busy="acting" @close="removing = false" @ok="deleteMany" />
		<NcConfirm v-if="asking" :title="__('{0} {1} dòng', [__(asking.label), chosen.length])" :ok-label="__(asking.label)" :consequence="__(asking.confirm)" :busy="acting" @close="asking = null" @ok="((b) => ((asking = null), actBulk(b)))(asking)" />
		<NcConfirm v-if="many" :title="__('Sửa {0} dòng', [chosen.length])" :ok-label="__('Lưu')" :consequence="__('Giá trị mới thay giá trị cũ ở mọi dòng đã chọn.')" :valid="!!many.field" :busy="acting" @close="many = null" @ok="editMany">
			<label>{{ __("Trường cần sửa") }} *<select v-model="many.field" @change="many.value = ''"><option value="">—</option><option v-for="f in spec.editable" :key="f.fieldname" :value="f.fieldname">{{ f.label }}</option></select></label>
			<NcField v-if="many.field" :key="many.field" v-model="many.value" :f="{ ...editOf(many.field), description: '' }" />
		</NcConfirm>
		<slot name="extra" />
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "./NcScreen.vue";
import NcName from "./NcName.vue";
import NcPager from "./NcPager.vue";
import NcPicker from "./NcPicker.vue";
import NcConfirm from "./NcConfirm.vue";
import NcField from "./NcField.vue";
import { call, getList } from "../api.js";
import { useLoad, toast } from "../load.js";
import { LINKS, nameMap, optionLabel, withNames } from "../names.js";
import { download } from "../upload.js";
import { isNumber, readNumber } from "../fields.js";
import { boMa, ngay, ngayGio, nq } from "../format.js";
import { __ } from "../i18n.js";

const SIZE = 50;
const OPS = {
	text: [["like", "chứa"], ["=", "bằng"], ["!=", "khác"], ["set", "có giá trị"], ["not set", "để trống"]],
	pick: [["=", "là"], ["!=", "không là"], ["set", "có giá trị"], ["not set", "để trống"]],
	num: [["=", "bằng"], [">=", "từ"], ["<=", "đến"], ["!=", "khác"]],
	date: [[">=", "từ ngày"], ["<=", "đến ngày"], ["=", "đúng ngày"], ["set", "có giá trị"], ["not set", "để trống"]],
};
const memo = {}; // định nghĩa danh sách theo DocType, dùng lại trong phiên
const loadSpec = (dt) => (memo[dt] ||= call("normcore.api.nc_data.get_list_spec", { doctype: dt }).catch(() => ((memo[dt] = null), null)));
// Danh sách một DocType qua API chuẩn của Frappe (quyền do máy chủ kiểm): tìm, lọc, sắp xếp, phân trang ở máy chủ
// (NORM-115 C10); cột liên kết hiện tên thay mã (C1). Mặc định lọc khoa của người dùng khi họ chỉ có một khoa.
export default {
	name: "NcList",
	components: { NcScreen, NcName, NcPager, NcPicker, NcConfirm, NcField },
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
		// Bộ lọc, cột, quyền xuất và sửa hàng loạt lấy từ định nghĩa DocType như Desk (NORM-115 T62).
		const spec = ref(null);
		const std = reactive({});
		const more = reactive([]);
		const picking = ref(false);
		const removing = ref(false);
		const many = ref(null);
		const asking = ref(null);
		const store = "nc_cols:" + props.doctype;
		const custom = ref(null);
		try {
			custom.value = JSON.parse(localStorage.getItem(store) || "null");
		} catch (e) {
			/* trình duyệt chặn lưu: dùng cột mặc định */
		}
		const fieldOf = (name) => (spec.value && [...spec.value.fields, ...spec.value.child_fields].find((f) => f.fieldname === name)) || {};
		const kindOf = (f) => (f.fieldtype === "Check" ? "check" : ["Int", "Float", "Currency", "Percent"].includes(f.fieldtype) ? "num" : f.fieldtype === "Date" ? "date" : f.fieldtype === "Datetime" ? "time" : "");
		const cols = computed(() => {
			if (!custom.value || !spec.value) return props.columns;
			return custom.value.map((name) => props.columns.find((c) => c[0] === name) || (fieldOf(name).label ? [name, fieldOf(name).label, kindOf(fieldOf(name))] : null)).filter(Boolean);
		});
		const own = new Set([...props.filters.map((f) => f[0]), ...(hasDept ? ["department"] : []), ...Object.keys(props.base)]);
		const stdFilters = computed(() => (spec.value ? spec.value.standard.filter((n) => !own.has(n)).map(fieldOf) : []));
		const opsOf = (name) => {
			const f = fieldOf(name);
			if (!f.fieldtype) return OPS.pick;
			if (f.fieldtype === "Check") return OPS.pick.slice(0, 1);
			return ["Select", "Link"].includes(f.fieldtype) ? [...OPS.pick, ["like", "chứa"]] : ["Date", "Datetime"].includes(f.fieldtype) ? OPS.date : isNumber(f) ? OPS.num : OPS.text;
		};
		// Điều kiện đang áp: bộ lọc của màn, bộ lọc chuẩn, điều kiện tự thêm. Bảng con và hàm tìm quy về danh sách mã.
		async function conditions() {
			const finders = Object.fromEntries(props.filters.filter((f) => f[3]).map((f) => [f[0], f[3]]));
			const out = Object.entries(props.base).map(([k, v]) => [k, ...(Array.isArray(v) ? v : ["=", v])]);
			const sets = [];
			for (const [k, v] of Object.entries(picked)) {
				if (v === "") continue;
				if (finders[k]) sets.push(await finders[k](v, { ...picked, ...std }));
				else out.push([k, "=", v]);
			}
			for (const f of stdFilters.value) {
				const v = std[f.fieldname];
				if (v == null || v === "") continue;
				if (f.fieldname.includes(".")) {
					sets.push(await call("normcore.api.nc_data.find_by_child", { doctype: props.doctype, fieldname: f.fieldname, operator: "=", value: v }));
					continue;
				}
				out.push(["Data", "Small Text", "Text"].includes(f.fieldtype) || f.options === "User" ? [f.fieldname, "like", "%" + v + "%"] : [f.fieldname, "=", isNumber(f) ? readNumber(v) : v]);
			}
			for (const c of more) {
				const f = fieldOf(c.field);
				const blank = ["set", "not set"].includes(c.op);
				if (!f.fieldtype || (!blank && (c.value == null || c.value === ""))) continue;
				let op = c.op;
				let v = c.value;
				if (blank) (v = op), (op = "is");
				else if (op === "like") v = "%" + v + "%";
				else if (isNumber(f)) v = readNumber(v);
				else if (f.fieldtype === "Datetime" && op === "<=") v += " 23:59:59";
				else if (f.fieldtype === "Datetime" && op === "=") {
					out.push([c.field, ">=", v]);
					(op = "<="), (v += " 23:59:59");
				}
				if (Number.isNaN(v)) continue;
				if (c.field.includes(".")) sets.push(await call("normcore.api.nc_data.find_by_child", { doctype: props.doctype, fieldname: c.field, operator: op, value: v }));
				else out.push([c.field, op, v]);
			}
			if (sets.length) out.push(["name", "in", [...sets.reduce((a, b) => a.filter((x) => b.includes(x))), ""]]);
			return out;
		}
		const orderBy = () => (sort.field ? sort.field + " " + sort.dir : props.orderBy);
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
				const fields = cols.value.map((c) => c[0]);
				const filters = await conditions();
				const or_filters = await orFilters();
				const [found, count] = await Promise.all([
					getList(props.doctype, filters, ["name", ...fields], { or_filters, limit_start: start.value, limit_page_length: SIZE, order_by: orderBy() }),
					call("frappe.desk.reportview.get_count", { doctype: props.doctype, filters, or_filters }),
				]);
				const named = await withNames(found, fields);
				for (const f of fields.filter((x) => !LINKS[x] && fieldOf(x).title_field)) {
					const names = await nameMap(fieldOf(f).options, fieldOf(f).title_field, named.map((r) => r[f]));
					named.forEach((r) => (r[f + "_label"] = names[r[f]] || ""));
				}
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
			if (!spec.value) spec.value = await loadSpec(props.doctype);
			await fetchPage();
		});
		const again = () => ((start.value = 0), refresh());
		watch([applied, picked, sort, std, cols], again);
		// Điều kiện đang gõ dở thì chưa lọc.
		watch(() => JSON.stringify(more.filter((c) => c.field && (["set", "not set"].includes(c.op) || c.value !== ""))), again);
		const saveCols = (list) => {
			custom.value = list;
			try {
				list ? localStorage.setItem(store, JSON.stringify(list)) : localStorage.removeItem(store);
			} catch (e) {
				/* chỉ giữ tới khi rời màn */
			}
		};
		const toggleCol = (f) => {
			const now = cols.value.map((c) => c[0]);
			const next = now.includes(f.fieldname) ? now.filter((x) => x !== f.fieldname) : [...now, f.fieldname];
			if (next.length) saveCols(next);
		};
		async function exportList() {
			acting.value = true;
			actError.value = "";
			try {
				await download("normcore.api.nc_data.export_xlsx", { doctype: props.doctype, fields: cols.value.map((c) => c[0]), filters: await conditions(), or_filters: await orFilters(), order_by: orderBy(), names: chosen.value.length ? chosen.value : null });
			} catch (e) {
				actError.value = e.message;
			} finally {
				acting.value = false;
			}
		}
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
				const errors = ((await call(b.method, { ...(b.args || {}), names: chosen.value })) || {}).errors || [];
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
			if (c[0] === "_assign" || c[0] === "_liked_by") return String(v).replace(/[[\]"]/g, "") || "—";
			if (c[0] === "_user_tags") return String(v).split(",").filter(Boolean).join(", ") || "—";
			if (c[2] === "time") return ngayGio(v);
			if (c[2] === "map") return __(c[3][v] || v);
			if (c[2] === "month") return ngay(v).slice(3);
			if (c[2] === "num") return nq(v);
			if (c[2] === "date") return ngay(v);
			if (c[2] === "check") return +v ? __("Có") : __("Không");
			if (fieldOf(c[0]).fieldtype === "Select") return optionLabel(v, c[0]);
			return typeof v === "string" ? boMa(v) : v;
		};
		return {
			search, picked, sort, start, total, rows, departments, busy, hasDept, state, error, reload, refresh, cell, acting, actError, act, actBulk, chosen, __,
			canAdd: computed(() => !!props.addHref && (!spec.value || spec.value.can_create)),
			asking, spec, std, more, picking, removing, many, custom, cols, stdFilters, fieldOf, opsOf, toggleCol, exportList,
			resetCols: () => saveCols(null),
			ownFilters: computed(() => props.filters),
			condFields: computed(() => (spec.value ? [...spec.value.fields, ...spec.value.child_fields] : [])),
			choices: (f) => String(f.options || "").split("\n").map((x) => x.trim()).filter(Boolean),
			show: (f, o) => ((m) => (m[o] ? __(m[o]) : optionLabel(o, f.fieldname)))((props.columns.find((c) => c[0] === f.fieldname && c[2] === "map") || [])[3] || {}),
			editOf: (name) => spec.value.editable.find((f) => f.fieldname === name),
			canEditMany: computed(() => !props.readOnly && !!spec.value && spec.value.editable.length > 0),
			canDeleteMany: computed(() => !props.readOnly && !!spec.value && spec.value.can_delete),
			selectable: computed(() => (props.bulk && !props.readOnly) || (!!spec.value && (spec.value.can_export || (!props.readOnly && (spec.value.can_delete || spec.value.editable.length > 0))))),
			clearAll: () => {
				search.value = applied.value = "";
				Object.keys(picked).forEach((k) => (picked[k] = ""));
				Object.keys(std).forEach((k) => (std[k] = ""));
				more.splice(0);
			},
			deleteMany: async () => {
				removing.value = false;
				await actBulk({ method: "normcore.api.nc_data.bulk_delete", args: { doctype: props.doctype }, done: (n) => __("Đã xóa {0} dòng", [n]) });
			},
			editMany: async () => {
				const { field, value } = many.value;
				const f = spec.value.editable.find((x) => x.fieldname === field);
				many.value = null;
				await actBulk({ method: "normcore.api.nc_data.bulk_update", args: { doctype: props.doctype, fieldname: field, value: isNumber(f) && value !== "" ? readNumber(value) : value }, done: (n) => __("Đã sửa {0} dòng", [n]) });
			},
			filtered: computed(() => !!applied.value || Object.values(picked).some((v) => v !== "") || Object.values(std).some((v) => v) || more.length > 0),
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
