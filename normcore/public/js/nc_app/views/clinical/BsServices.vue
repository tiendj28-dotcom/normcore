<template>
	<NcScreen :title="title" :sub="__('Chọn dịch vụ để soạn quy trình mới hoặc mở bản đang có.')" :state="state" :error="error" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tbar"><label>{{ __("Tìm dịch vụ") }}<input v-model="search" type="search" :placeholder="__('Tên hoặc mã')" @input="onSearch" /></label></div>
			<div class="tw">
				<table class="t">
					<thead>
						<tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Tiến độ") }}</th><th>{{ __("Quy trình") }}</th><th></th></tr>
					</thead>
					<tbody>
						<tr v-for="r in rows" :key="r.service">
							<td><NcName :name="r.service_name" :code="r.service" /></td>
							<td><NcChain :dots="r.dots" :procedure-state="r.state || ''" /></td>
							<td>{{ r.state ? __(r.state) : __("Chưa có") }}</td>
							<td>
								<a v-if="r.procedure" class="b s" :href="'#bs.soan/' + r.procedure">{{ __("Mở quy trình") }}</a>
								<a v-else class="b s p" :href="'#bs.moi/' + r.service">{{ __("Soạn mới") }}</a>
							</td>
						</tr>
						<tr v-if="!rows.length"><td colspan="4" class="mut">{{ __("Khoa chưa có dịch vụ nào chờ soạn.") }} <a href="#bs.ds">{{ __("Xem danh sách quy trình") }}</a></td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="data ? data.total : 0" :size="data && data.page_size ? data.page_size : 50" @go="start = $event" />
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcChain from "../../components/NcChain.vue";
import { call } from "../../api.js";
import { useLoad } from "../../load.js";
import { __ } from "../../i18n.js";

// bs.viec (SCR-DSK-005): chỉ đọc procedure_hub.get_services; tiến độ ba chặng từ `dots` (NORM-115 C7).
export default {
	name: "BsServices",
	components: { NcScreen, NcName, NcPager, NcChain },
	setup() {
		const search = ref("");
		const applied = ref("");
		const start = ref(0);
		const { state, data, error, reload } = useLoad(() => call("normcore.api.procedure_hub.get_services", { search: applied.value || null, start: start.value }), [applied, start]);
		let t = 0;
		const onSearch = () => {
			clearTimeout(t);
			t = setTimeout(() => ((start.value = 0), (applied.value = search.value)), 300);
		};
		const rows = computed(() => (data.value ? data.value.rows : []));
		const title = computed(() => (data.value ? __("{0} dịch vụ của khoa", [data.value.total]) : __("Dịch vụ của khoa")));
		return { data, start, search, onSearch, rows, title, state, error, reload, __ };
	},
};
</script>
