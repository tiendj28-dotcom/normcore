<template>
	<NcScreen :title="title" :sub="__('Chọn dịch vụ để soạn quy trình mới hoặc mở bản đang có.')" :state="state" :error="error" @retry="reload">
		<section v-if="tasks && tasks.cards.length" class="card" style="flex:1 1 100%">
			<h2>{{ __("Việc của tôi") }} ({{ tasks.total }})</h2>
			<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px">
				<div v-for="c in tasks.cards" :key="c.kind + c.name" class="sp" :class="{ wa: c.overdue || c.returned }" style="padding:12px 14px">
					<p><span class="tag" :class="KIND[c.kind][1]">{{ __(KIND[c.kind][0]) }}</span> <span v-if="c.overdue" class="tag e">{{ __("Quá hạn") }}</span> <span v-if="c.submit_count > 1" class="tag w">{{ __("Gửi lại lần {0}", [c.submit_count]) }}</span></p>
					<p><NcName :name="c.service_name" :code="c.name" :sub="'v' + c.version_no" /></p>
					<p class="mut">{{ [c.department_name, c.state, c.since && __("chờ từ {0}", [ngayGio(c.since)])].filter(Boolean).join(" · ") }}</p>
					<p v-if="c.returned" class="pre">{{ __("Bị trả lại {0}: {1}", [ngayGio(c.returned.at), c.returned.reason || "—"]) }}</p>
					<p v-else-if="c.last_return" class="pre">{{ __("Lần trước trả lại vì: {0}", [c.last_return.reason || "—"]) }}</p>
					<a class="b s" :href="hrefOf(c)">{{ c.kind === "draft" ? __("Soạn tiếp") : __("Mở") }}</a>
				</div>
			</div>
			<p v-if="tasks.total > tasks.cards.length" class="mut">{{ __("Còn {0} việc khác.", [tasks.total - tasks.cards.length]) }} <a href="#bs.ds">{{ __("Xem danh sách quy trình") }}</a></p>
		</section>
		<section class="card" style="flex:1 1 560px">
			<div v-if="data" class="seg" role="group" :aria-label="__('Tình trạng quy trình')">
				<button v-for="g in GROUPS" :key="g[0]" type="button" :class="{ on: group === g[0] }" :aria-pressed="group === g[0]" @click="group = g[0]">{{ __(g[1]) }} <small>({{ data.counts[g[0]] }})</small></button>
			</div>
			<div class="tbar"><label>{{ __("Tìm dịch vụ") }}<input v-model="search" type="search" :placeholder="__('Tên hoặc mã')" @input="onSearch" /></label>
				<label v-if="data && data.departments.length > 1">{{ __("Khoa") }}<select v-model="department"><option value="">{{ __("Tất cả khoa") }}</option><option v-for="d in data.departments" :key="d.name" :value="d.name">{{ d.department_name || d.name }}</option></select></label></div>
			<p v-if="canAdd && canOpen('vb.dm')"><a class="b" href="#vb.dm/+">{{ __("Thêm dịch vụ kỹ thuật") }}</a></p>
			<div class="tw">
				<table class="t">
					<thead>
						<tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Tiến độ") }}</th><th>{{ __("Quy trình") }}</th><th></th></tr>
					</thead>
					<tbody>
						<tr v-for="r in rows" :key="r.service">
							<td><NcName :name="r.service_name" :code="r.service" /></td>
							<td><NcChain :dots="r.dots" :procedure-state="r.state || ''" /></td>
							<td>{{ r.state ? __(r.state) : __("Chưa có") }}<template v-if="r.version_no"> · v{{ r.version_no }}</template>
								<small v-if="r.published_version && r.published_version !== r.version_no" class="mut">{{ __("đang hiệu lực v{0}", [r.published_version]) }}</small> <span v-if="r.needs_review" class="tag w">{{ __("Cần rà soát") }}</span></td>
							<td>
								<a v-if="r.procedure" class="b s" :href="'#bs.soan/' + encodeURIComponent(r.procedure)">{{ __("Mở quy trình") }}</a>
								<a v-else-if="canCreate" class="b s p" :href="'#bs.moi/' + encodeURIComponent(r.service)">{{ __("Soạn mới") }}</a>
							</td>
						</tr>
						<tr v-if="!rows.length"><td colspan="4" class="mut">{{ __("Không có dịch vụ phù hợp.") }} <a href="#bs.ds">{{ __("Xem danh sách quy trình") }}</a></td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="data ? data.total : 0" :size="50" @go="start = $event" />
		</section>
	</NcScreen>
</template>

<script>
import { computed, onMounted, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcChain from "../../components/NcChain.vue";
import { call } from "../../api.js";
import { useCanCreate, useLoad } from "../../load.js";
import { canOpen, recordOf, screenOf } from "../../routes.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

const GROUPS = [["all", "Tất cả"], ["none", "Chưa có quy trình"], ["draft", "Đang soạn"], ["pending", "Đang chờ duyệt"], ["published", "Đã ban hành"]];
const KIND = { approve: ["Chờ bạn duyệt", "p"], draft: ["Bản nháp của bạn", ""], review: ["Cần rà soát", "w"] };
// bs.viec (SCR-DSK-005): việc của tôi từ procedure_hub.get_tasks; dịch vụ từ get_services, tiến độ ba chặng từ `dots` (NORM-115 C7).
export default {
	name: "BsServices",
	components: { NcScreen, NcName, NcPager, NcChain },
	props: { readOnly: Boolean },
	setup(props) {
		const search = ref("");
		const applied = ref("");
		const group = ref("all");
		const start = ref(0);
		const department = ref("");
		const tasks = ref(null);
		const { state, data, error, reload, refresh } = useLoad(() => call("normcore.api.procedure_hub.get_services", { search: applied.value || null, group: group.value, start: start.value, department: department.value || null }));
		watch([applied, group, department], () => (start.value ? (start.value = 0) : refresh()));
		watch(start, () => refresh());
		const canAdd = useCanCreate("NC Technical Service");
		onMounted(async () => (tasks.value = await call("normcore.api.procedure_hub.get_tasks").catch(() => null)));
		let t = 0;
		const boot = window.nc_boot.boot || {};
		return {
			GROUPS, KIND, canAdd, canOpen, tasks, data, group, department, start, search, state, error, reload, ngayGio, __,
			onSearch: () => (clearTimeout(t), (t = setTimeout(() => (applied.value = search.value), 300))),
			// Người không có quyền tạo thì máy chủ từ chối; đây chỉ để không hiện nút chắc chắn bị chặn.
			canCreate: !props.readOnly && (!!boot.is_admin || ["NC Clinician", "NC Department Head"].some((r) => (boot.roles || []).includes(r))),
			hrefOf: (c) => (c.kind === "draft" ? "#bs.soan/" + encodeURIComponent(c.name) : screenOf("NC Clinical Procedure", c.name, c.state) || recordOf("NC Clinical Procedure", c.name)),
			rows: computed(() => (data.value ? data.value.rows : [])),
			title: computed(() => (data.value ? __("{0} dịch vụ của khoa", [data.value.counts.all]) : __("Dịch vụ của khoa"))),
		};
	},
};
</script>
