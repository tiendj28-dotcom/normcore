<template>
	<NcScreen v-if="!doctype" :title="__('Dữ liệu')" :sub="__('Mọi loại dữ liệu Normcore bạn được xem: lọc, chọn cột, tải Excel, xem mọi trường và lịch sử sửa.')" :state="state" :error="error" @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<label>{{ __("Tìm loại dữ liệu") }}<input v-model="q" type="search" :placeholder="__('Ví dụ: bộ định mức, đơn giá')" /></label>
			<div v-if="screens.length"><h2>{{ __("Màn hình khác bạn mở được") }}</h2>
				<div class="acts"><a v-for="s in screens" :key="s.id" class="b" :href="'#' + s.id">{{ __(s.label) }}</a></div></div>
			<div v-for="g in groups" :key="g.label"><h2>{{ g.label }}</h2>
				<div class="acts"><a v-for="x in g.rows" :key="x.doctype" class="b" :href="href(x.doctype, x.single ? x.doctype : '')">{{ x.label }}</a></div></div>
			<p v-if="!groups.length" class="mut">{{ __("Không thấy loại dữ liệu nào.") }}</p>
		</section>
	</NcScreen>
	<NcScreen v-else-if="name" :title="rec ? rec.title : __('Đang tải…')" :sub="rec ? [rec.label, rec.title === rec.name ? '' : rec.name].filter(Boolean).join(' · ') : ''" :state="state" :error="error" read-only show-act @retry="reload">
		<section v-if="rec" class="card" style="flex:1 1 100%">
			<div v-for="(s, i) in rec.sections" :key="i">
				<h2 v-if="s.label">{{ s.label }}</h2>
				<div class="form-grid"><NcField v-for="f in s.fields.filter((x) => x.fieldtype !== 'Table')" :key="f.fieldname" :f="f" :model-value="rec.values[f.fieldname]" locked :title="titleOf(f, rec.values)" /></div>
				<div v-for="t in s.fields.filter((x) => x.fieldtype === 'Table')" :key="t.fieldname">
					<h3 v-if="t.label !== s.label">{{ t.label }}</h3>
					<div class="tw"><table class="t"><thead><tr><th v-for="c in used(t)" :key="c.fieldname">{{ c.label }}</th></tr></thead>
						<tbody><tr v-for="r in rec.values[t.fieldname]" :key="r.name"><td v-for="c in used(t)" :key="c.fieldname">{{ cell(c, r) }}</td></tr>
							<tr v-if="!rec.values[t.fieldname].length"><td class="mut">{{ __("Chưa có dòng nào.") }}</td></tr></tbody></table></div>
				</div>
			</div>
			<p class="mut">{{ __("{0} tạo {1}; {2} sửa lần cuối {3}.", [rec.owner, ngayGio(rec.creation), rec.modified_by, ngayGio(rec.modified)]) }}</p>
		</section>
		<NcActivity v-if="rec" :doctype="doctype" :name="rec.name" />
		<template v-if="rec" #act>
			<div class="bs"><a class="b" :href="rec.name === doctype ? '#du-lieu' : href(doctype)">{{ __("Về danh sách") }}</a><a v-if="work" class="b p" :href="work">{{ __("Mở màn làm việc") }}</a></div>
		</template>
	</NcScreen>
	<NcList v-else-if="state === 'ok'" :doctype="doctype" :title="spec.label" :sub="doctype" :columns="columns" :order-by="spec.sort" :open="(n) => href(doctype, n)" />
	<NcScreen v-else :title="__('Dữ liệu')" :state="state" :error="error" @retry="reload" />
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../components/NcScreen.vue";
import NcList from "../components/NcList.vue";
import NcField from "../components/NcField.vue";
import NcActivity from "../components/NcActivity.vue";
import { call } from "../api.js";
import { useLoad } from "../load.js";
import { screenOf } from "../routes.js";
import { dg, ngay, ngayGio, nq } from "../format.js";
import { __ } from "../i18n.js";

const API = "normcore.api.nc_data.";
const GROUP = { "NC Costing": "Định mức, nguồn lực, tính giá", "NC Benchmark": "Giá tham chiếu và phương án giá", "NC AI": "AI", "NC Core": "Dùng chung", "NC Procedure": "Quy trình và dịch vụ", "NC Library": "Văn bản" };
const KIND = { Check: "check", Int: "num", Float: "num", Currency: "num", Percent: "num", Date: "date", Datetime: "time" };
// Màn "Dữ liệu": danh sách và mọi trường của từng loại dữ liệu Normcore, thay danh sách và form chuẩn của Frappe (NORM-115 T62).
// Địa chỉ: #du-lieu · #du-lieu/<DocType> · #du-lieu/<DocType>/<mã>.
export default {
	name: "NcData",
	components: { NcScreen, NcList, NcField, NcActivity },
	props: { arg: { type: String, default: "" } },
	setup(props) {
		const at = props.arg.indexOf("/");
		const doctype = at < 0 ? props.arg : props.arg.slice(0, at);
		const name = at < 0 ? "" : props.arg.slice(at + 1);
		const q = ref("");
		const { state, data, error, reload } = useLoad(() => (name ? call(API + "get_record", { doctype, name }) : doctype ? call(API + "get_list_spec", { doctype }) : call(API + "get_doctypes")));
		const titleOf = (f, row) => (((data.value.titles || {})[f.options] || {})[row[f.fieldname]] || "");
		return {
			screens: ((window.nc_boot || {}).boot || {}).screens || [],
			doctype, name, q, state, error, reload, titleOf, ngayGio, __,
			rec: computed(() => (name ? data.value : null)),
			spec: computed(() => (doctype && !name ? data.value : null)),
			work: computed(() => screenOf(doctype, name, data.value && data.value.values && (data.value.values.workflow_state || data.value.values.status))),
			columns: computed(() => {
				const list = data.value.columns.length ? data.value.columns : [data.value.title_field, ...data.value.standard].filter(Boolean);
				return (list.length ? [...new Set(list)] : ["modified"]).map((n) => data.value.fields.find((f) => f.fieldname === n)).filter(Boolean).map((f) => [f.fieldname, f.label, f.fieldname === "fiscal_year" ? "" : KIND[f.fieldtype] || ""]);
			}),
			groups: computed(() => {
				const t = q.value.trim().toLowerCase();
				const out = {};
				(Array.isArray(data.value) ? data.value : []).filter((x) => !t || (x.label + " " + x.doctype).toLowerCase().includes(t)).forEach((x) => (out[__(GROUP[x.module] || x.module)] ||= []).push(x));
				return Object.entries(out).map(([label, rows]) => ({ label, rows }));
			}),
			href: (dt, n) => "#du-lieu/" + encodeURIComponent(dt) + (n ? "/" + encodeURIComponent(n) : ""),
			used: (t) => {
				const rows = data.value.values[t.fieldname];
				const some = t.columns.filter((c) => rows.some((r) => r[c.fieldname] != null && r[c.fieldname] !== "" && r[c.fieldname] !== 0));
				return some.length ? some : t.columns.slice(0, 4);
			},
			cell: (c, r) => {
				const v = r[c.fieldname];
				if (v == null || v === "") return "—";
				const title = titleOf(c, r);
				if (title && title !== v) return title + " · " + v;
				if (c.fieldtype === "Check") return +v ? __("Có") : __("Không");
				if (c.fieldtype === "Date") return ngay(v);
				if (c.fieldtype === "Datetime") return ngayGio(v);
				if (c.fieldname === "fiscal_year") return String(v);
				if (KIND[c.fieldtype] === "num") return c.money ? dg(v) : nq(v);
				return String(v).includes("<") ? String(v).replace(/<[^>]+>/g, " ") : v;
			},
		};
	},
};
</script>
