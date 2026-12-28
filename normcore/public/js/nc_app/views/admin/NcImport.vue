<template>
	<NcScreen :title="__('Nhập từ Excel')" :sub="__('Tải mẫu, nạp thử để xem lỗi, rồi mới ghi. Dòng lỗi không được lưu.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Bộ nhập") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="s in sets" :key="s.key" :class="{ on: sel === s.key }">
							<td>{{ s.label }}</td>
							<td class="nw">
								<a class="b" :href="'/api/method/normcore.api.importer.download_template?import_set=' + encodeURIComponent(s.key)">{{ __("Tải mẫu") }}</a>
								<button type="button" class="b" :aria-pressed="sel === s.key" @click="sel = s.key">{{ __("Chọn") }}</button>
							</td>
						</tr>
						<tr v-if="!sets.length"><td colspan="2" class="mut">{{ __("Bạn không có quyền nhập bộ số liệu nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<section v-if="sel && !readOnly" class="card" style="flex:1 1 360px">
			<h2>{{ __("Nhập: {0}", [selLabel]) }}</h2>
			<label>{{ __("Tệp .xlsx") }} <input type="file" accept=".xlsx" @change="file = $event.target.files[0]" /></label>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<pre v-if="result" class="note">{{ result }}</pre>
			<div class="bs">
				<button type="button" class="b" :disabled="!file || busy" @click="run('thu')">{{ __("Nạp thử (không ghi)") }}</button>
				<button type="button" class="b p" :disabled="!file || busy || !tried" @click="run('ghi')">{{ __("Xác nhận ghi") }}</button>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, NcError } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";

// qt.xl, nl.xl, vb.xl: importer.list_import_sets, download_template, import_file (nạp thử rồi ghi). Tệp tải lên là File riêng tư.
export default {
	name: "NcImport",
	props: { readOnly: Boolean },
	components: { NcScreen },
	setup() {
		const { state, data, error, reload } = useLoad(() => call("normcore.api.importer.list_import_sets"));
		const sel = ref("");
		const file = ref(null);
		const busy = ref(false);
		const note = ref("");
		const result = ref("");
		const tried = ref(false);
		watch([sel, file], () => ((tried.value = false), (result.value = ""), (note.value = "")));
		async function upload() {
			const fd = new FormData();
			fd.append("file", file.value, file.value.name);
			fd.append("is_private", "1");
			const r = await fetch("/api/method/upload_file", { method: "POST", credentials: "same-origin", headers: { "X-Frappe-CSRF-Token": window.nc_boot.csrf_token }, body: fd });
			if (!r.ok) throw new NcError(__("Không tải được tệp lên"), "error");
			return (await r.json()).message.file_url;
		}
		async function run(mode) {
			busy.value = true;
			note.value = "";
			try {
				const url = await upload();
				const r = await call("normcore.api.importer.import_file", { import_set: sel.value, file_url: url, mode });
				result.value = typeof r === "string" ? r : JSON.stringify(r, null, 1);
				if (mode === "thu") tried.value = true;
				else toast(__("Đã ghi"));
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const sets = computed(() => data.value || []);
		return { state, error, reload, sets, sel, file, busy, note, result, tried, run, selLabel: computed(() => (sets.value.find((s) => s.key === sel.value) || {}).label || ""), __ };
	},
};
</script>
