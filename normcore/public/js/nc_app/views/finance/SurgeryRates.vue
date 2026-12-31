<template>
	<p v-if="note" class="note e" role="alert">{{ note }}</p>
	<p v-if="own && st && st.note" class="note i">{{ oncall ? oncallNote : st.note }}</p>
	<p v-if="own && st && !st.group" class="note w">{{ __("Chưa khai nhóm tự chủ tài chính. Khai ở Tham số vận hành, mục Phân loại đơn vị, rồi mới lưu được mức của đơn vị.") }}</p>
	<p v-if="own" class="mut">{{ st && st.rate_set ? __("Cột mức nhà nước lấy theo {0}. Để trống ô nào thì ô đó dùng mức nhà nước.", [st.rate_set]) : __("Nhập Hiệu lực từ để thấy mức nhà nước cùng thời điểm.") }}</p>
	<div v-if="st" class="tw"><table class="t">
		<thead v-if="oncall"><tr><th>{{ __("Hạng cơ sở y tế") }}</th><th v-if="own" class="num">{{ __("Mức nhà nước") }}</th><th class="num">{{ own ? __("Mức của đơn vị") : __("Mức") }}</th></tr></thead>
		<thead v-else><tr><th>{{ __("Loại phẫu thuật, thủ thuật") }}</th><template v-for="r in st.roles" :key="r[0]"><th v-if="own" class="num">{{ __("{0}: mức nhà nước", [r[1]]) }}</th><th class="num">{{ own ? __("{0}: mức của đơn vị", [r[1]]) : r[1] }}</th></template></tr></thead>
		<tbody>
			<tr v-for="line in lines" :key="line.label"><td>{{ line.label }}</td>
				<template v-for="c in line.cells" :key="c.key">
					<td v-if="own" class="num mut">{{ c.state == null ? "—" : dg(c.state) }}</td>
					<td class="num"><template v-if="readOnly">{{ c.value === "" ? "—" : dg(readNumber(c.value)) }}</template><input v-else type="text" inputmode="decimal" style="width:120px" :value="c.value" :aria-label="c.label" :aria-invalid="c.error ? 'true' : 'false'" @input="put(c, $event.target.value)" /><small v-if="c.error" class="err" role="alert"><br />{{ c.error }}</small></td>
				</template></tr>
		</tbody>
	</table></div>
</template>

<script>
import { computed, ref, watch } from "vue";
import { call } from "../../api.js";
import { readNumber } from "../../fields.js";
import { dg } from "../../format.js";
import { __ } from "../../i18n.js";

const FACILITY = ["Đặc biệt hoặc I", "II", "Còn lại"];
// Bảng mức của một bộ mức phụ cấp (AMD-ND192-01 mục 8): loại × vai trò, cột mức nhà nước chỉ đọc cạnh cột mức của đơn vị.
// `rows` là bảng con của form đang sửa: mỗi ô có số là một dòng, ô trống thì bỏ dòng. Máy chủ kiểm lại khi lưu.
export default {
	name: "SurgeryRates",
	props: { rows: { type: Array, required: true }, doc: { type: Object, required: true }, oncall: Boolean, readOnly: Boolean },
	setup(props) {
		const st = ref(null);
		const note = ref("");
		watch(() => props.doc.effective_from, async (on) => {
			try {
				const r = await call("normcore.api.allowance.get_state_rates", { on: on || null });
				if (on === props.doc.effective_from) st.value = r;
			} catch (e) {
				note.value = e.message;
			}
		}, { immediate: true });
		const own = computed(() => props.doc.source !== "Quy định nhà nước");
		const keyOf = (row) => (props.oncall ? row.facility_class : row.allowance_class + "|" + row.role);
		const free = computed(() => ["Nhóm 1", "Nhóm 2"].includes(st.value.group));
		function problem(value, state) {
			const v = readNumber(value);
			if (value === "") return "";
			if (!(v > 0)) return __("Nhập số lớn hơn 0");
			if (!own.value || state == null || !st.value.group) return "";
			if (!props.oncall) return st.value.limited && v > state ? __("Vượt mức nhà nước") : "";
			return free.value ? (v < state ? __("Thấp hơn mức nhà nước") : "") : v !== state ? __("Phải bằng mức nhà nước") : "";
		}
		const cell = (key, label, set) => {
			const row = props.rows.find((r) => keyOf(r) === key);
			const value = row ? String(row.amount == null ? "" : row.amount) : "";
			const state = props.oncall ? st.value.oncall[key] : st.value.surgery[key];
			return { key, label, set, value, state, error: problem(value, state) };
		};
		return {
			st, note, own, dg, readNumber, __,
			oncallNote: computed(() => (free.value ? __("Nhóm 1, 2: mức trực của đơn vị không thấp hơn mức nhà nước") : __("Nhóm 3, 4: mức trực đúng bằng mức nhà nước"))),
			lines: computed(() =>
				props.oncall
					? FACILITY.map((f) => ({ label: f, cells: [cell(f, f, { facility_class: f })] }))
					: st.value.classes.map(([c, label]) => ({ label, cells: st.value.roles.map(([r, role]) => cell(c + "|" + r, label + ", " + role, { allowance_class: c, role: r })) }))
			),
			put: (c, text) => {
				const at = props.rows.findIndex((r) => keyOf(r) === c.key);
				if (!text.trim()) return void (at >= 0 && props.rows.splice(at, 1));
				if (at >= 0) props.rows[at].amount = text;
				else props.rows.push({ ...c.set, amount: text });
			},
		};
	},
};
</script>
