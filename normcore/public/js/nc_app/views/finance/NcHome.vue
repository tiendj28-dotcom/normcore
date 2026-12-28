<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<template #stats>
			<div class="stats">
				<div v-for="s in stages" :key="s.stage">
					<b>{{ s.no_permission ? "—" : n0(s.count) }}</b><span>{{ s.label }}</span>
				</div>
			</div>
		</template>
		<section class="card" style="flex:1 1 560px">
			<div v-if="departments.length" class="seg" role="group" :aria-label="__('Khoa')">
				<button type="button" :class="{ on: !department }" :aria-pressed="!department" @click="department = ''">{{ __("Tất cả khoa") }}</button>
				<button v-for="d in departments" :key="d.name" type="button" :class="{ on: department === d.name }" :aria-pressed="department === d.name" @click="department = d.name">{{ d.department_name || d.name }}</button>
			</div>
			<h2>{{ __("Việc chờ xử lý") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Việc") }}</th><th>{{ __("Trạng thái") }}</th><th>{{ __("Từ ngày") }}</th></tr></thead>
					<tbody>
						<tr v-for="(p, i) in pending" :key="i">
							<td>{{ p.title || p.name }}</td>
							<td><span class="tag" :class="p.overdue ? 'w' : 't'">{{ p.state || "" }}</span></td>
							<td class="nw">{{ ngay(p.since) }}</td>
						</tr>
						<tr v-if="!pending.length"><td colspan="3" class="mut">{{ __("Hôm nay không có việc chờ bạn.") }}</td></tr>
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
import { useLoad } from "../../load.js";
import { n0, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.nay (Hôm nay) và gd.tq (Toàn viện), SCR-DSK-001: chỉ đọc home.get_home; số đếm do server tính.
export default {
	name: "NcHome",
	components: { NcScreen },
	props: { readOnly: Boolean, title: { type: String, default: "" }, sub: { type: String, default: "" } },
	setup() {
		const department = ref("");
		const { state, data, error, reload } = useLoad(() => call("normcore.api.home.get_home", { department: department.value || null }), [department]);
		return {
			department,
			state,
			error,
			reload,
			stages: computed(() => (data.value ? data.value.stages : [])),
			pending: computed(() => (data.value ? data.value.pending : [])),
			departments: computed(() => (data.value ? data.value.departments : [])),
			n0,
			ngay,
			__,
		};
	},
};
</script>
