<template>
	<NcScreen :title="heading" :sub="sub" :state="state" :error="error" :read-only="!!data && !canEdit" @retry="reload">
		<section v-if="data" class="card" style="flex:1 1 640px">
			<p v-if="intro" class="note i">{{ intro }}</p>
			<p v-if="data.frozen" class="note w">{{ frozenText || __("Bản ghi này đã được dùng hoặc đã khóa nên không sửa được.") }}</p>
			<form class="nc-form" @submit.prevent="submit">
				<template v-for="(s, si) in shownSections" :key="si">
					<h2 v-if="s.label">{{ s.label }}</h2>
					<div v-if="s.plain.length" class="form-grid">
						<NcField v-for="f in s.plain" :key="f.fieldname" v-model="doc[f.fieldname]" :f="f" :locked="lockedField(f)" :required="required(f, doc)" :title="titleOf(f, doc)" />
					</div>
					<div v-for="t in s.tables" :key="t.fieldname" class="nc-rows">
						<h3 v-if="t.label !== s.label">{{ t.label }}</h3>
						<div v-for="(row, i) in doc[t.fieldname]" :key="row.name || 'm' + i + '-' + doc[t.fieldname].length" class="nc-row">
							<div class="form-grid">
								<template v-for="c in t.columns" :key="c.fieldname"><NcField v-if="visible(c, row)" v-model="row[c.fieldname]" :f="c" :locked="!canEdit || !t.editable || !c.editable" :required="required(c, row)" :title="titleOf(c, row)" :link-doctype="c.fieldtype === 'Dynamic Link' ? row[c.options] : ''" /></template>
							</div>
							<button v-if="canEdit && t.editable" type="button" class="b s" @click="doc[t.fieldname].splice(i, 1)">{{ __("Bỏ dòng {0}", [i + 1]) }}</button>
						</div>
						<p v-if="!doc[t.fieldname].length" class="mut">{{ __("Chưa có dòng nào.") }}</p>
						<button v-if="canEdit && t.editable" type="button" class="b s" @click="doc[t.fieldname].push(blankRow(t.columns))">{{ __("Thêm dòng") }}</button>
					</div>
				</template>
			</form>
			<p v-if="!canEdit"><a class="b" :href="back">{{ __("Về danh sách") }}</a></p>
		</section>
		<component :is="after" v-if="after && data && data.name" :name="data.name" :doc="data.values" :read-only="!canEdit" @changed="reload" />
		<template v-if="data" #act>
			<div v-if="errors.length" class="note e" role="alert"><p v-for="(e, i) in errors" :key="i">{{ e }}</p></div>
			<p>{{ lacking.length ? __("Cần nhập hoặc sửa: {0}", [lacking.slice(0, 5).join(", ") + (lacking.length > 5 ? "…" : "")]) : dirty ? __("Có thay đổi chưa lưu.") : "" }}</p>
			<div class="bs">
				<a class="b" :href="back">{{ __("Về danh sách") }}</a>
				<button v-if="data.can_delete" type="button" class="b" :disabled="busy" @click="((removing = true), (removeError = ''))">{{ __("Xóa") }}</button>
				<button type="button" class="b p" :disabled="busy || !dirty || lacking.length > 0" @click="submit">{{ busy ? __("Đang lưu…") : __("Lưu") }}</button>
			</div>
		</template>
		<NcConfirm v-if="removing" :title="__('Xóa {0}', [label])" :ok-label="__('Xóa')" :identity="{ name: data.title, code: data.name }" :consequence="__('Bản ghi bị xóa hẳn, không lấy lại được. Bản ghi đang được dùng ở nơi khác thì hệ thống không cho xóa.')" :busy="busy" :error="removeError" @close="removing = false" @ok="remove" />
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "./NcScreen.vue";
import NcConfirm from "./NcConfirm.vue";
import NcField from "./NcField.vue";
import { call } from "../api.js";
import { useLoad, toast, toastNext } from "../load.js";
import { blankRow, payload, problems, required, toInput, visible } from "../fields.js";
import { __ } from "../i18n.js";

// Form chung của một bản ghi: cấu trúc và quyền lấy từ normcore.api.nc_form (NORM-115 T14, AMD-NORM115-04).
export default {
	name: "NcForm",
	components: { NcScreen, NcConfirm, NcField },
	props: {
		doctype: { type: String, required: true },
		name: { type: String, default: "" }, // bỏ trống: thêm mới
		label: { type: String, default: "" }, // tên loại dữ liệu, ví dụ "mặt hàng"
		intro: { type: String, default: "" },
		back: { type: String, required: true }, // địa chỉ danh sách
		open: { type: Function, default: null }, // tên bản ghi → địa chỉ form
		preset: { type: Object, default: () => ({}) }, // giá trị điền sẵn khi thêm mới
		after: { type: Object, default: null }, // phần riêng của loại dữ liệu, hiện dưới form
		frozenText: { type: String, default: "" }, // câu giải thích khi bản ghi đã khóa sửa
		readOnly: Boolean,
	},
	setup(props) {
		const doc = reactive({});
		const saved = ref("");
		const busy = ref(false);
		const errors = ref([]);
		const fields = computed(() => (data.value ? data.value.sections.flatMap((s) => s.fields) : []));
		const { state, data, error, reload, refresh } = useLoad(async () => {
			const d = await call("normcore.api.nc_form.get_form", { doctype: props.doctype, name: props.name || null });
			const all = d.sections.flatMap((s) => s.fields);
			if (!d.name) Object.assign(d.values, Object.fromEntries(all.filter((f) => props.preset[f.fieldname] != null).map((f) => [f.fieldname, props.preset[f.fieldname]])));
			Object.keys(doc).forEach((k) => delete doc[k]);
			Object.assign(doc, toInput(all, d.values));
			saved.value = d.name ? JSON.stringify(payload(all, doc)) : "";
			errors.value = [];
			return d;
		});
		const canEdit = computed(() => !props.readOnly && !!data.value && data.value.can_write && fields.value.some((f) => f.editable));
		const lacking = computed(() => problems(fields.value, doc));
		async function submit() {
			if (busy.value || lacking.value.length) return;
			busy.value = true;
			errors.value = [];
			try {
				const r = await call("normcore.api.nc_form.save_form", { doctype: props.doctype, name: data.value.name, modified: data.value.modified, values: payload(fields.value, doc) });
				if (!data.value.name && props.open) {
					toastNext(__("Đã thêm {0}", [r.name]));
					location.hash = props.open(r.name);
					return;
				}
				await refresh();
				toast(__("Đã lưu {0}", [r.name === props.doctype ? props.label : r.name]));
			} catch (e) {
				errors.value = e.messages && e.messages.length ? e.messages : [e.message];
			} finally {
				busy.value = false;
			}
		}
		const removing = ref(false);
		const removeError = ref("");
		async function remove() {
			busy.value = true;
			removeError.value = "";
			try {
				await call("normcore.api.nc_form.delete_record", { doctype: props.doctype, name: data.value.name });
				toastNext(__("Đã xóa {0}", [data.value.name]));
				location.hash = props.back;
			} catch (e) {
				removeError.value = (e.messages && e.messages.join("\n")) || e.message;
			} finally {
				busy.value = false;
			}
		}
		return {
			removing, removeError, remove,
			state, data, error, reload, doc, busy, errors, canEdit, lacking, submit, visible, required, blankRow, __,
			dirty: computed(() => !!data.value && JSON.stringify(payload(fields.value, doc)) !== saved.value),
			shownSections: computed(() =>
				(data.value ? data.value.sections : [])
					.map((s) => ({ label: s.label, plain: s.fields.filter((f) => f.fieldtype !== "Table" && visible(f, doc) && (f.editable || data.value.name)), tables: s.fields.filter((f) => f.fieldtype === "Table" && visible(f, doc)) }))
					.filter((s) => s.plain.length || s.tables.length)
			),
			lockedField: (f) => !canEdit.value || !f.editable || (!!f.set_only_once && !!data.value.name),
			titleOf: (f, row) => ((data.value.titles || {})[f.options] || {})[row[f.fieldname]] || "",
			heading: computed(() => (!data.value ? (state.value === "loading" ? __("Đang tải…") : props.label) : data.value.name ? (data.value.name === props.doctype ? props.label : data.value.title || data.value.name) : __("Thêm {0}", [props.label]))),
			sub: computed(() => (data.value && data.value.name && data.value.name !== props.doctype ? [props.label, data.value.title === data.value.name ? "" : data.value.name].filter(Boolean).join(" · ") : "")),
		};
	},
};
</script>
