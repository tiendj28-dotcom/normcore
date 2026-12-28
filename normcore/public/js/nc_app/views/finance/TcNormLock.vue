<template>
	<NcScreen :title="title" :sub="__('Bộ định mức đã được khoa xác nhận chuyên môn, chờ Tài chính khóa.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Bộ định mức") }}</th><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th class="num">{{ __("Phiên bản") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td>{{ r.name }}</td><td>{{ r.technical_service }}</td><td>{{ r.department }}</td><td class="num">{{ r.version_no }}</td>
							<td class="nw">
								<a class="b" :href="'/app/nc-norm-set/' + encodeURIComponent(r.name)" target="_blank" rel="noopener">{{ __("Xem trên Desk") }}</a>
								<template v-if="!readOnly">
									<button type="button" class="b p" :disabled="busy" @click="lock(r)">{{ __("Khóa") }}</button>
									<button type="button" class="b" :disabled="busy" @click="ask(r)">{{ __("Trả lại") }}</button>
								</template>
							</td>
						</tr>
						<tr v-if="!rows.length"><td colspan="5" class="mut">{{ __("Không có bộ định mức nào chờ khóa.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<NcDialog v-if="returning" :title="__('Trả lại bộ định mức')" :ok-label="__('Trả lại')" :valid="!!reason.trim()" :busy="busy" :error="dlgError" @close="returning = null" @ok="giveBack">
			<label>{{ __("Lý do (bắt buộc)") }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcDialog>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcDialog from "../../components/NcDialog.vue";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";

// tc.kh (SCR-DSK-014): đọc NC Norm Set "Đã xác nhận chuyên môn"; Khóa → norm.lock_set, Trả lại → norm.return_set (lý do bắt buộc).
export default {
	name: "TcNormLock",
	components: { NcScreen, NcDialog },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(() =>
			getList("NC Norm Set", { status: "Đã xác nhận chuyên môn" }, ["name", "technical_service", "department", "version_no"], { order_by: "modified desc" })
		);
		const busy = ref(false);
		const note = ref("");
		const dlgError = ref("");
		const returning = ref(null);
		const reason = ref("");
		async function run(fn, done) {
			busy.value = true;
			note.value = dlgError.value = "";
			try {
				await fn();
				toast(done);
				returning.value = null;
				await reload();
			} catch (e) {
				(returning.value ? dlgError : note).value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const rows = computed(() => data.value || []);
		return {
			state, error, reload, rows, busy, note, dlgError, returning, reason,
			title: computed(() => (rows.value.length ? __("{0} bộ định mức chờ khóa", [rows.value.length]) : __("Khóa định mức"))),
			lock: (r) => run(() => call("normcore.api.norm.lock_set", { norm_set: r.name }), __("Đã khóa {0}", [r.name])),
			ask: (r) => ((returning.value = r), (reason.value = "")),
			giveBack: () => run(() => call("normcore.api.norm.return_set", { norm_set: returning.value.name, reason: reason.value }), __("Đã trả lại {0}", [returning.value.name])),
			__,
		};
	},
};
</script>
