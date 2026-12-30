<template>
	<NcScreen :title="__('Ánh xạ hướng dẫn')" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="data" class="card" style="flex:1 1 640px">
			<div class="bs">
				<label><input v-model="pendingOnly" type="checkbox" /> {{ __("Chỉ mục chưa xác nhận") }}</label>
				<template v-if="!readOnly">
					<button type="button" class="b" :disabled="busy" @click="suggest">{{ __("Đề xuất lại") }}</button>
					<button type="button" class="b" :disabled="busy || !data.pending_exact" @click="exact">{{ __("Xác nhận mọi dòng khớp 100% ({0})", [data.pending_exact]) }}</button>
				</template>
			</div>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Mục") }}</th><th>{{ __("Dịch vụ") }}</th><th class="num">{{ __("Độ khớp") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
				<tbody>
					<template v-for="s in data.rows" :key="s.section">
						<tr v-for="(m, i) in s.mappings.length ? s.mappings : [null]" :key="s.section + i">
							<td><template v-if="i === 0"><b>{{ s.section_no }}</b> {{ s.heading }}</template></td>
							<template v-if="m">
								<td><label v-if="!readOnly && m.mapping_status !== DONE"><input v-model="picked" type="checkbox" :value="m.row" /> <NcName :name="m.service_name" :code="m.technical_service" /></label><NcName v-else :name="m.service_name" :code="m.technical_service" /></td>
								<td class="num">{{ m.confidence == null ? "—" : pc(m.confidence) }}</td>
								<td><span class="tag" :class="m.mapping_status === DONE ? 'p' : 'w'">{{ m.mapping_status }}</span></td>
							</template>
							<td v-else colspan="3" class="mut">{{ __("Chưa ánh xạ dịch vụ nào.") }}</td>
							<td><div v-if="!readOnly" class="acts">
								<button v-if="m" type="button" class="b s" :disabled="busy" @click="edit(s, m)">{{ __("Đổi dịch vụ") }}</button>
								<button v-if="m" type="button" class="b s" :disabled="busy" @click="((removing = { ...m, section: s }), (dlgError = ''))">{{ __("Bỏ") }}</button>
								<button v-if="i === 0" type="button" class="b s" :disabled="busy" @click="edit(s, null)">{{ __("Thêm") }}</button>
							</div></td>
						</tr>
					</template>
					<tr v-if="!data.rows.length"><td colspan="5" class="mut">{{ pendingOnly ? __("Mọi mục đã xác nhận.") : __("Văn bản chưa có mục nào. Kiểm tra chỉ mục ở Thư viện văn bản.") }}</td></tr>
				</tbody>
			</table></div>
			<NcPager :start="start" :size="SIZE" :total="data.total" @go="start = $event" />
			<p v-if="readOnly"><a class="b" :href="back">{{ __("Về danh sách") }}</a></p>
		</section>
		<template v-if="data" #act>
			<p>{{ __("Đã chọn {0} dòng đề xuất.", [picked.length]) }}</p>
			<div class="bs"><a class="b" :href="back">{{ __("Về danh sách") }}</a><button type="button" class="b p" :disabled="busy || !picked.length" @click="confirmPicked">{{ __("Xác nhận dòng đã chọn") }}</button></div>
		</template>
		<NcConfirm v-if="editing" :title="editing.map ? __('Đổi dịch vụ') : __('Thêm ánh xạ')" :ok-label="__('Lưu và xác nhận')" :identity="{ name: editing.section.heading, code: editing.section.section_no }" :consequence="__('Mục này được dùng làm nguồn khi AI soạn quy trình cho dịch vụ đã chọn.')" :valid="!!service" :busy="busy" :error="dlgError" @close="editing = null" @ok="saveEdit">
			<NcPicker v-model="service" doctype="NC Technical Service" title-field="service_name" :filters="{ is_active: 1 }" :label="__('Dịch vụ')" required />
		</NcConfirm>
		<NcConfirm v-if="removing" :title="__('Bỏ ánh xạ')" :ok-label="__('Bỏ ánh xạ')" :identity="{ name: removing.service_name, code: removing.technical_service, sub: removing.section.section_no + ' ' + (removing.section.heading || '') }" :consequence="__('Mục này không còn là nguồn soạn quy trình của dịch vụ.')" :busy="busy" :error="dlgError" @close="removing = null" @ok="remove" />
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { pc } from "../../format.js";
import { __ } from "../../i18n.js";

const SIZE = 50;
const DONE = "Đã xác nhận";
// vb.ax/<văn bản> (SCR-DSK-004; FR-SVC-005, 006; NORM-115 T14): xác nhận, sửa, bỏ ánh xạ mục ↔ dịch vụ.
export default {
	name: "VbMappings",
	components: { NcScreen, NcConfirm, NcName, NcPager, NcPicker },
	props: { arg: { type: String, required: true }, back: { type: String, default: "#vb.ax" }, readOnly: Boolean },
	setup(props) {
		const pendingOnly = ref(false);
		const start = ref(0);
		const picked = ref([]);
		const busy = ref(false);
		const note = ref("");
		const dlgError = ref("");
		const editing = ref(null);
		const removing = ref(null);
		const service = ref("");
		const info = ref(null);
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (!info.value) info.value = (await getList("NC Legal Document", { name: props.arg }, ["doc_number", "title"]))[0] || {};
			return call("normcore.api.library.get_mappings", { legal_document: props.arg, unconfirmed_only: pendingOnly.value ? 1 : 0, start: start.value, page_length: SIZE });
		});
		watch(pendingOnly, () => ((picked.value = []), start.value ? (start.value = 0) : refresh()));
		watch(start, () => refresh());
		async function run(fn, target = note) {
			busy.value = true;
			target.value = "";
			try {
				toast(await fn());
				await refresh();
				return true;
			} catch (e) {
				target.value = e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		const api = (m, args) => call("normcore.api.library." + m, args);
		return {
			state, data, error, reload, pendingOnly, start, picked, busy, note, dlgError, editing, removing, service, SIZE, DONE, pc, __,
			sub: computed(() => (info.value ? [info.value.doc_number, info.value.title].filter(Boolean).join(" · ") : "")),
			suggest: () => run(async () => (await api("suggest_mappings", { legal_document: props.arg }), __("Đã đề xuất lại ánh xạ"))),
			exact: () => run(async () => __("Đã xác nhận {0} dòng", [(await api("confirm_exact", { legal_document: props.arg })).confirmed])),
			confirmPicked: () =>
				run(async () => {
					const r = await api("confirm_mappings", { legal_document: props.arg, rows: picked.value });
					picked.value = [];
					return __("Đã xác nhận {0} dòng", [r.confirmed]);
				}),
			edit: (section, map) => {
				editing.value = { section, map };
				service.value = map ? map.technical_service : "";
				dlgError.value = "";
			},
			saveEdit: async () => {
				const { section, map } = editing.value;
				if (await run(async () => (await api("save_mapping", { section: section.section, technical_service: service.value, row: map ? map.row : null }), __("Đã lưu ánh xạ của mục {0}", [section.section_no])), dlgError)) editing.value = null;
			},
			remove: async () => {
				const m = removing.value;
				if (await run(async () => (await api("remove_mapping", { row: m.row }), __("Đã bỏ ánh xạ {0}", [m.technical_service])), dlgError)) {
					picked.value = picked.value.filter((x) => x !== m.row);
					removing.value = null;
				}
			},
		};
	},
};
</script>
