<template>
	<NcScreen :title="title" :sub="__('Chọn dịch vụ để soạn quy trình mới hoặc mở bản đang có.')" :state="state" :error="error" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<input v-model="search" type="search" :aria-label="__('Tìm dịch vụ')" :placeholder="__('Tìm theo tên hoặc mã')" @input="onSearch" />
			<div class="tw">
				<table class="t">
					<thead>
						<tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Tình trạng chuỗi") }}</th><th>{{ __("Quy trình") }}</th><th></th></tr>
					</thead>
					<tbody>
						<tr v-for="r in rows" :key="r.service">
							<td>{{ r.service_name }} · {{ r.service }}</td>
							<td><span class="tag" :class="r.label === 'Đã có giá duyệt' ? 'p' : ''">{{ r.label }}</span></td>
							<td>{{ r.state ? __(r.state) : __("Chưa có") }}</td>
							<td>
								<a v-if="r.procedure" class="b" :href="'#bs.soan/' + r.procedure">{{ __("Mở quy trình") }}</a>
								<a v-else class="b p" :href="'#bs.moi/' + r.service">{{ __("Soạn mới") }}</a>
							</td>
						</tr>
						<tr v-if="!rows.length"><td colspan="4" class="mut">{{ __("Khoa chưa có dịch vụ nào chờ soạn.") }} <a href="#bs.ds">{{ __("Xem danh sách quy trình") }}</a></td></tr>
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
import { __ } from "../../i18n.js";

// bs.viec (SCR-DSK-005): chỉ đọc procedure_hub.get_services; nhãn tình trạng lấy từ server.
export default {
	name: "BsServices",
	components: { NcScreen },
	setup() {
		const search = ref("");
		const applied = ref("");
		const { state, data, error, reload } = useLoad(() => call("normcore.api.procedure_hub.get_services", { search: applied.value || null }), [applied]);
		let t = 0;
		const onSearch = () => {
			clearTimeout(t);
			t = setTimeout(() => (applied.value = search.value), 300);
		};
		const rows = computed(() => (data.value ? data.value.rows : []));
		const title = computed(() => (data.value ? __("{0} dịch vụ của khoa", [data.value.total]) : __("Dịch vụ của khoa")));
		return { search, onSearch, rows, title, state, error, reload, __ };
	},
};
</script>
