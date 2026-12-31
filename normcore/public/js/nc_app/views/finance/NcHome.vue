<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<template #stats>
			<div class="stats">
				<div v-for="s in stages" :key="s.stage"><b>{{ s.no_permission ? "—" : n0(s.count) }}</b><span>{{ s.label }}</span></div>
			</div>
		</template>
		<section class="card" style="flex:1 1 560px">
			<div v-if="departments.length > 1" class="tbar"><label>{{ __("Khoa") }}<select v-model="department"><option value="">{{ __("Tất cả khoa") }}</option><option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name || d.name }}</option></select></label></div>
			<template v-if="wide">
				<h2>{{ __("Tiến độ từng khoa") }}</h2>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Khoa") }}</th><th class="num">{{ __("Tổng dịch vụ") }}</th><th v-for="s in stages" :key="s.stage" class="num">{{ s.label }}</th></tr></thead>
					<tbody>
						<tr v-for="r in funnel" :key="r.department"><td>{{ r.department_name }}</td><td class="num">{{ n0(r.total) }}</td><td v-for="s in r.stages" :key="s.stage" class="num" :class="{ mut: !s.count }">{{ s.no_permission ? "—" : n0(s.count) }}<small v-if="s.stage === 'no_procedure' && r.not_effective" class="mut"> {{ __("({0} đã ban hành, chưa đến ngày hiệu lực)", [r.not_effective]) }}</small></td></tr>
						<tr v-if="funnel.length > 1"><td><b>{{ __("Toàn viện, mỗi dịch vụ đếm một lần") }}</b></td><td class="num"><b>{{ n0(total) }}</b></td><td v-for="s in stages" :key="s.stage" class="num"><b>{{ s.no_permission ? "—" : n0(s.count) }}</b></td></tr>
						<tr v-if="!funnel.length"><td :colspan="stages.length + 2" class="mut">{{ __("Chưa có dịch vụ nào gán khoa.") }}</td></tr>
					</tbody>
				</table></div>
				<p v-if="funnel.length" class="mut sm">{{ __("Mỗi dịch vụ đếm ở mức xa nhất đã đạt trong khoa đó. Dịch vụ thuộc nhiều khoa được đếm ở từng khoa.") }}</p>
			</template>
			<h2>{{ __("Việc chờ xử lý") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Việc") }}</th><th>{{ __("Trạng thái") }}</th><th>{{ __("Từ ngày") }}</th></tr></thead>
					<tbody>
						<tr v-if="locks"><td><a href="#tc.kh">{{ __("{0} bộ định mức chờ khóa", [n0(locks)]) }}</a></td><td><span class="tag t">{{ __("Đã xác nhận chuyên môn") }}</span></td><td>—</td></tr>
						<tr v-for="p in pending" :key="p.doctype + p.name">
							<td><a v-if="p.href" :href="p.href">{{ p.task }}: {{ p.title || p.name }}</a><template v-else>{{ p.task }}: {{ p.title || p.name }}</template></td>
							<td><span class="tag" :class="p.overdue ? 'w' : 't'">{{ p.state }}{{ p.overdue ? " · " + __("Quá hạn") : "" }}</span></td>
							<td class="nw">{{ ngay(p.since) }}</td>
						</tr>
						<tr v-if="!pending.length && !locks"><td colspan="3" class="mut">{{ __("Hôm nay không có việc chờ bạn.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call } from "../../api.js";
import { withTaskNames } from "../../names.js";
import { useLoad } from "../../load.js";
import { personaOf, screenOf } from "../../routes.js";
import { n0, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.nay (Hôm nay) và gd.tq (Toàn viện), SCR-DSK-001: home.get_home, home.get_department_funnel (NORM-115 C7, C9).
// Chỉ hiện việc của vai đang mở: người có nhiều vai xem việc của vai khác ở màn hình của vai đó hoặc ở chuông.
export default {
	name: "NcHome",
	components: { NcScreen },
	props: { readOnly: Boolean, title: { type: String, default: "" }, sub: { type: String, default: "" }, wide: Boolean },
	setup(props) {
		const department = ref("");
		const mine = props.wide ? "gd" : "tc";
		const { state, data, error, reload } = useLoad(async () => {
			const [home, funnel, locks] = await Promise.all([
				call("normcore.api.home.get_home", { department: department.value || null }),
				props.wide ? call("normcore.api.home.get_department_funnel") : [],
				props.wide ? 0 : call("frappe.desk.reportview.get_count", { doctype: "NC Norm Set", filters: { status: "Đã xác nhận chuyên môn", ...(department.value ? { department: department.value } : {}) } }).catch(() => 0),
			]);
			return { ...home, pending: await withTaskNames(home.pending), funnel, locks: Number(locks) || 0 };
		}, [department]);
		return {
			department, state, error, reload, n0, ngay, __,
			stages: computed(() => (data.value ? data.value.stages : [])),
			funnel: computed(() => (data.value ? data.value.funnel.filter((r) => !department.value || r.department === department.value) : [])),
			total: computed(() => (data.value ? data.value.stages.reduce((n, s) => n + (s.count || 0), 0) : 0)),
			locks: computed(() => (data.value ? data.value.locks : 0)),
			pending: computed(() => (data.value ? data.value.pending.filter((p) => personaOf(p.state) === mine).map((p) => ({ ...p, href: screenOf(p.doctype, p.name, p.state) })) : [])),
			departments: computed(() => (data.value ? data.value.departments : [])),
		};
	},
};
</script>
