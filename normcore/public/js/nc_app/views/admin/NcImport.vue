<template>
	<NcScreen :title="__('Nhập từ Excel')" :sub="__('Tải mẫu, nạp thử để xem lỗi, rồi mới ghi. Dòng lỗi không được lưu.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 420px">
			<h2>{{ __("Bộ số liệu") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Bộ nhập") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="s in sets" :key="s.key" :class="{ on: sel === s.key }">
							<td>{{ s.label }}</td>
							<td><div class="acts">
								<a class="b s" :href="'/api/method/normcore.api.importer.download_template?import_set=' + encodeURIComponent(s.key)">{{ __("Tải mẫu") }}</a>
								<button v-if="!readOnly" type="button" class="b s" :aria-pressed="sel === s.key" @click="sel = s.key">{{ __("Chọn") }}</button></div>
							</td>
						</tr>
						<tr v-if="!sets.length"><td colspan="2" class="mut">{{ __("Bạn không có quyền nhập bộ số liệu nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<section v-if="sel && !readOnly" class="card" style="flex:1 1 480px">
			<h2>{{ __("Nhập: {0}", [selLabel]) }}</h2>
			<label>{{ __("Tệp .xlsx") }} *<input :key="sel" type="file" accept=".xlsx" @change="file = $event.target.files[0]" /></label>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<div v-if="result" class="note" :class="result.error_count ? 'w' : ''" role="status">
				<strong>{{ result.mode === "ghi" ? __("Đã ghi") : __("Kết quả nạp thử, chưa ghi gì") }}</strong>
				<p>{{ __("Tạo mới {0} · Cập nhật {1} · Không đổi {2} · Lỗi {3}", [result.created, result.updated, result.unchanged, result.error_count]) }}</p>
				<ul v-if="result.warnings.length"><li v-for="(w, i) in result.warnings" :key="i">{{ typeof w === "string" ? w : w.text || w.message }}</li></ul>
			</div>
			<div v-if="result && result.errors.length" class="tw"><table class="t">
				<thead><tr><th class="num">{{ __("Dòng") }}</th><th>{{ __("Cột") }}</th><th>{{ __("Lỗi") }}</th></tr></thead>
				<tbody><tr v-for="(e, i) in result.errors.slice(0, 200)" :key="i"><td class="num">{{ e.row }}</td><td>{{ e.column || "—" }}</td><td>{{ boTenKyThuat(e.message) }}</td></tr></tbody>
			</table></div>
			<p v-if="result && result.errors.length > 200" class="mut">{{ __("Hiện 200 lỗi đầu trên {0}.", [result.errors.length]) }}</p>
			<div class="bs">
				<span v-if="file && !tried" class="mut">{{ __("Nạp thử trước khi ghi.") }}</span>
				<button type="button" class="b" :disabled="!file || busy" @click="run('thu')">{{ busy ? __("Đang xử lý…") : __("Nạp thử") }}</button>
				<button type="button" class="b p" :disabled="!file || busy || !tried" @click="run('ghi')">{{ __("Ghi vào hệ thống") }}</button>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call } from "../../api.js";
import { uploadPrivate } from "../../upload.js";
import { useLoad, toast } from "../../load.js";
import { boTenKyThuat } from "../../names.js";
import { __ } from "../../i18n.js";

// qt.xl, nl.xl, vb.xl: importer.list_import_sets, download_template, import_file (nạp thử rồi ghi). Lỗi hiện thành bảng (NORM-115 G46).
export default {
	name: "NcImport",
	props: { readOnly: Boolean, arg: { type: String, default: "" } }, // arg: khóa bộ nhập chọn sẵn
	components: { NcScreen },
	setup(props) {
		const sel = ref("");
		const { state, data, error, reload } = useLoad(async () => {
			const found = await call("normcore.api.importer.list_import_sets");
			if (found.some((s) => s.key === props.arg)) sel.value = props.arg;
			return found;
		});
		const file = ref(null);
		const busy = ref(false);
		const note = ref("");
		const result = ref(null);
		const tried = ref(false);
		let url = "";
		watch(sel, () => (file.value = null));
		watch([sel, file], () => ((tried.value = false), (result.value = null), (note.value = url = "")));
		const sets = computed(() => data.value || []);
		const selLabel = computed(() => (sets.value.find((s) => s.key === sel.value) || {}).label || "");
		async function run(mode) {
			busy.value = true;
			note.value = "";
			try {
				url = url || (await uploadPrivate(file.value));
				result.value = await call("normcore.api.importer.import_file", { import_set: sel.value, file_url: url, mode });
				tried.value = mode === "thu";
				if (mode === "ghi") toast(__("Đã ghi {0}: {1} mới, {2} cập nhật", [selLabel.value, result.value.created, result.value.updated]));
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		return { state, error, reload, sets, sel, file, busy, note, result, tried, run, selLabel, boTenKyThuat, __ };
	},
};
</script>
