<template>
	<NcScreen :title="title" :sub="__('Bộ định mức đã được khoa xác nhận chuyên môn, chờ Tài chính khóa.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Bộ định mức") }}</th><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th class="num">{{ __("Phiên bản") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td><NcName :name="r.technical_service_name" :code="r.name" /></td><td>{{ r.technical_service_name }}</td><td>{{ r.department }}</td><td class="num">{{ r.version_no }}</td>
							<td class="nw">
								<a class="b" :href="desk('nc-norm-set', r.name)" target="_blank" rel="noopener">{{ __("Xem trên Desk") }}</a>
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
		<NcConfirm v-if="locking" :title="__('Khóa bộ định mức')" :ok-label="__('Khóa')" :identity="{ name: locking.row.technical_service_name, code: locking.row.name, sub: locking.row.department }" :consequence="__('Bộ định mức được khóa để tính giá. Sau khi khóa không sửa được; muốn đổi phải tạo phiên bản mới.')" :warnings="locking.warnings" :busy="busy" :error="dlgError" @close="locking = null" @ok="doLock" />
		<NcDialog v-if="returning" :title="__('Trả lại bộ định mức')" :ok-label="__('Trả lại')" :valid="!!reason.trim()" :busy="busy" :error="dlgError" @close="returning = null" @ok="giveBack">
			<label>{{ __("Lý do (bắt buộc)") }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcDialog>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcDialog from "../../components/NcDialog.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import { lockWarningLines } from "../../warnings.js";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// tc.kh (SCR-DSK-014): đọc NC Norm Set "Đã xác nhận chuyên môn"; Khóa → norm.lock_set, Trả lại → norm.return_set (lý do bắt buộc).
export default {
	name: "TcNormLock",
	components: { NcScreen, NcDialog, NcConfirm, NcName },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(async () => {
			const rows = await getList("NC Norm Set", { status: "Đã xác nhận chuyên môn" }, ["name", "technical_service", "department", "version_no"], { order_by: "modified desc" });
			const codes = [...new Set(rows.map((r) => r.technical_service))];
			const names = codes.length ? await getList("NC Technical Service", { name: ["in", codes] }, ["name", "service_name"]) : [];
			const by = Object.fromEntries(names.map((x) => [x.name, x.service_name]));
			return rows.map((r) => ({ ...r, technical_service_name: by[r.technical_service] || r.technical_service }));
		});
		const busy = ref(false);
		const note = ref("");
		const dlgError = ref("");
		const returning = ref(null);
		const locking = ref(null);
		const reason = ref("");
		async function run(fn, done) {
			busy.value = true;
			note.value = dlgError.value = "";
			try {
				await fn();
				toast(done);
				returning.value = null;
				locking.value = null;
				await reload();
			} catch (e) {
				(returning.value || locking.value ? dlgError : note).value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const rows = computed(() => data.value || []);
		return {
			desk: deskUrlFromSlug, state, error, reload, rows, busy, note, dlgError, returning, reason,
			title: computed(() => (rows.value.length ? __("{0} bộ định mức chờ khóa", [rows.value.length]) : __("Khóa định mức"))),
			locking,
			lock: async (r) => {
				dlgError.value = note.value = "";
				try {
					const w = await call("normcore.api.norm_warnings.get_lock_warnings", { norm_set: r.name });
					locking.value = { row: r, warnings: lockWarningLines(w) };
				} catch (e) {
					note.value = e.message;
				}
			},
			doLock: () => run(() => call("normcore.api.norm.lock_set", { norm_set: locking.value.row.name }), __("Đã khóa {0} · {1}", [locking.value.row.technical_service_name || locking.value.row.technical_service, locking.value.row.name])),
			ask: (r) => ((returning.value = r), (reason.value = "")),
			giveBack: () => run(() => call("normcore.api.norm.return_set", { norm_set: returning.value.name, reason: reason.value }), __("Đã trả lại {0}", [returning.value.name])),
			__,
		};
	},
};
</script>
