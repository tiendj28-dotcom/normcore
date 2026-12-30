<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" read-only @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Chọn dịch vụ trong một lần tính") }}</h2>
			<div class="tbar"><label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Dịch vụ, khoa hoặc lần tính')" /></label></div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Lần tính") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list.slice(start, start + 50)" :key="r.name"><td><NcName :name="r.technical_service_label" :code="r.technical_service" /></td><td>{{ r.department_label || r.department }}</td><td><NcName :name="r.costing_run_label" :code="r.costing_run" /></td>
							<td><a class="b s" :href="'#' + screen + '/' + encodeURIComponent(r.name)">{{ __("Xem") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="4" class="mut">{{ __("Chưa có kết quả tính giá nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="list.length" @go="start = $event" />
		</section>
		<template v-else-if="d">
			<section class="card" style="flex:1 1 360px">
				<h2><NcName :name="d.header.service_name" :code="d.header.service" /></h2>
				<dl class="kv">
					<div><dt>{{ __("Khoa") }}</dt><dd>{{ d.header.department }}</dd></div>
					<div><dt>{{ __("Lần tính") }}</dt><dd>{{ d.header.costing_run }} · {{ d.header.run_status }}</dd></div>
					<div><dt>{{ __("Sản lượng") }}</dt><dd>{{ n0(d.header.volume) }}</dd></div>
					<div><dt>{{ __("Chi phí trực tiếp") }}</dt><dd>{{ dg(d.header.direct_total) }}</dd></div>
					<div><dt>{{ __("Chi phí phân bổ") }}</dt><dd>{{ dg(d.header.alloc_total) }}</dd></div>
					<div><dt>{{ __("Giá thành đầy đủ") }}</dt><dd><b>{{ dg(d.header.full_cost) }}</b></dd></div>
					<div><dt>{{ __("Tích lũy") }}</dt><dd>{{ dg(d.header.accumulation) }}</dd></div>
					<div><dt>{{ __("Nghĩa vụ tài chính") }}</dt><dd>{{ dg(d.header.obligation) }}</dd></div>
					<div><dt>{{ __("Giá tính") }}</dt><dd>{{ dg(d.header.calculated_price) }}</dd></div>
					<div><dt>{{ __("Giá làm tròn") }}</dt><dd><b>{{ dg(d.header.rounded_price) }}</b></dd></div>
				</dl>
				<p v-if="d.header.calc_message" class="note w">{{ d.header.calc_message }}</p>
				<p v-for="(n, i) in d.notes" :key="i" class="note">{{ n.message || n }}</p>
			</section>
			<section class="card" style="flex:2 1 520px">
				<h2>{{ __("Cơ cấu giá thành") }}</h2>
				<table class="t"><thead><tr><th>{{ __("Thành phần") }}</th><th class="num">{{ __("Số tiền") }}</th><th class="num">{{ __("Tỷ trọng") }}</th></tr></thead>
					<tbody><tr v-for="s in d.structure" :key="s.component"><td>{{ s.label }}</td><td class="num">{{ dg(s.amount) }}</td><td class="num">{{ pc(s.share_pct) }}</td></tr>
						<tr v-if="d.structure.length"><td><b>{{ __("Cộng") }}</b></td><td class="num"><b>{{ dg(d.header.full_cost) }}</b></td><td class="num"><b>{{ pc(shareTotal) }}</b></td></tr></tbody></table>
				<h2>{{ __("Chi phí trực tiếp theo bước") }}</h2>
				<table class="t"><thead><tr><th>{{ __("Thành phần") }}</th><th class="num">{{ __("Tổng") }}</th></tr></thead>
					<tbody><tr v-for="g in d.direct_groups" :key="g.component"><td>{{ g.label }}</td><td class="num">{{ dg(g.total) }}</td></tr></tbody></table>
				<h2>{{ __("Phân bổ") }}</h2>
				<div class="tw"><table class="t"><thead><tr><th>{{ __("Thành phần") }}</th><th>{{ __("Bước") }}</th><th>{{ __("Nguồn đơn giá") }}</th><th class="num">{{ __("Số tiền") }}</th></tr></thead>
					<tbody><tr v-for="(l, i) in d.allocation_lines" :key="i"><td>{{ l.component_label || l.component }}</td><td>{{ l.step_label }}</td><td>{{ l.basis_label || l.rate_source }}</td><td class="num">{{ dg(l.amount) }}</td></tr>
						<tr v-if="!d.allocation_lines.length"><td colspan="4" class="mut">{{ __("Không có dòng phân bổ.") }}</td></tr></tbody></table></div>
			</section>
		</template>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import { withNames } from "../../names.js";
import { call, getList } from "../../api.js";
import { useLoad } from "../../load.js";
import { dg, n0, pc } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.tg.gt, tk.gt, ks.gt (SCR-DSK-023): costing.get_explanation, chỉ đọc; mọi số do server tính, client chỉ định dạng.
export default {
	name: "TcExplain",
	components: { NcScreen, NcName, NcPager },
	props: { arg: { type: String, default: "" }, screen: { type: String, default: "tc.tg.gt" } },
	setup(props) {
		const { state, data, error, reload } = useLoad(async () => {
			if (props.arg) return call("normcore.api.costing.get_explanation", { service_cost: props.arg });
			const rows = await getList("NC Service Cost", null, ["name", "technical_service", "department", "costing_run"], { order_by: "modified desc", limit_page_length: 0 });
			return withNames(rows, ["technical_service", "department", "costing_run"]);
		});
		const q = ref("");
		const start = ref(0);
		watch(q, () => (start.value = 0));
		return {
			state, error, reload,
			d: computed(() => (props.arg ? data.value : null)),
			shareTotal: computed(() => (data.value && data.value.structure ? Math.round(data.value.structure.reduce((a, x) => a + x.share_pct, 0) * 10) / 10 : 0)), // tỷ trọng hiển thị, không phải tiền
			q, start,
			list: computed(() => {
				const t = q.value.trim().toLowerCase();
				return !props.arg && data.value ? data.value.filter((r) => !t || Object.values(r).join(" ").toLowerCase().includes(t)) : [];
			}),
			title: computed(() => (props.screen === "ks.gt" ? __("Truy vết một con số") : __("Bảng giải trình"))),
			sub: computed(() => (props.arg ? __("Từng con số truy được về bước và nguồn.") : __("Chọn một kết quả để xem giải trình."))),
			dg, n0, pc, __,
		};
	},
};
</script>
