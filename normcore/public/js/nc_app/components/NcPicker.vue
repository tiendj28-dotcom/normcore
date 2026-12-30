<template>
	<div class="nc-picker">
		<label>{{ label }}{{ required ? " *" : "" }}
			<input
				type="text"
				role="combobox"
				:aria-expanded="open ? 'true' : 'false'"
				aria-autocomplete="list"
				:aria-controls="listId"
				:placeholder="__('Gõ tên hoặc mã để tìm')"
				:value="open ? query : shown"
				autocomplete="off"
				@focus="start"
				@input="onInput"
				@keydown="onKey"
				@blur="close"
			/>
		</label>
		<button v-if="modelValue && !open" type="button" class="b" :aria-label="__('Bỏ chọn')" style="position:absolute;right:6px;bottom:8px;min-height:28px;padding:0 8px" @mousedown.prevent="clear">×</button>
		<ul v-if="open" :id="listId" role="listbox" class="card" style="position:absolute;z-index:20;left:0;right:0;max-height:260px;overflow:auto;margin:2px 0 0;padding:4px;list-style:none">
			<li v-for="(o, i) in options" :key="o.name" role="option" :aria-selected="i === active ? 'true' : 'false'"
				:style="{ padding: '6px 8px', cursor: 'pointer', background: i === active ? 'var(--tint-2, #eef3f5)' : 'transparent' }"
				@mousedown.prevent="pick(o)" @mouseenter="active = i">
				<NcName :name="o.title" :code="o.name" />
			</li>
			<li v-if="!options.length && !loading" class="mut" style="padding:6px 8px">{{ query ? __("Không thấy. Kiểm tra chính tả hoặc bộ lọc khoa") : __("Gõ tên hoặc mã để tìm") }}</li>
		</ul>
	</div>
</template>

<script>
import { computed, nextTick, ref, watch } from "vue";
import NcName from "./NcName.vue";
import { getList } from "../api.js";
import { __ } from "../i18n.js";

let seq = 0;
// Ô chọn bản ghi có tìm theo tên hoặc mã (NORM-115 UI 2.3, C2). Giá trị ra là mã (`name`).
export default {
	name: "NcPicker",
	components: { NcName },
	props: {
		modelValue: { type: String, default: "" },
		doctype: { type: String, default: "" },
		fetcher: { type: Function, default: null }, // async (từ khóa) → [{ name, title }]; thay cho đọc DocType
		title: { type: String, default: "" }, // tên của giá trị đang chọn khi dùng `fetcher`
		required: Boolean,
		titleField: { type: String, default: "" }, // trường tên hiển thị; bỏ trống thì chỉ tìm theo mã
		label: { type: String, default: "" },
		filters: { type: [Object, Array], default: null },
		searchFields: { type: Array, default: () => [] }, // trường tìm thêm ngoài tên và mã
	},
	emits: ["update:modelValue", "picked"],
	setup(props, { emit }) {
		const listId = "ncp-" + ++seq;
		const open = ref(false);
		const query = ref("");
		const options = ref([]);
		const active = ref(0);
		const loading = ref(false);
		const titleOf = ref("");
		let timer = 0;
		let token = 0;

		async function search() {
			const mine = ++token;
			loading.value = true;
			try {
				if (props.fetcher) {
					const found = await props.fetcher(query.value.trim());
					if (mine !== token) return;
					options.value = found;
					active.value = 0;
					return;
				}
				const fields = props.titleField ? ["name", props.titleField] : ["name"];
				const typed = query.value.trim();
				const like = "%" + typed + "%";
				const or = query.value.trim() ? [["name", "like", like], ...(props.titleField ? [[props.titleField, "like", like]] : []), ...props.searchFields.map((f) => [f, "like", like])] : null;
				const ask = (o) => getList(props.doctype, props.filters, fields, { limit_page_length: 20, order_by: "modified desc", ...o });
				// Mã gõ đúng luôn đứng đầu: "7.7" có thể nằm ngoài 20 dòng chứa "7.7" đầu tiên.
				const [exact, near] = await Promise.all([typed ? ask({ or_filters: [["name", "=", typed]] }) : [], ask({ or_filters: or })]);
				if (mine !== token) return;
				const rows = [...exact, ...near.filter((r) => !exact.some((x) => x.name === r.name))];
				options.value = rows.map((r) => ({ name: r.name, title: props.titleField ? r[props.titleField] || "" : "" }));
				active.value = 0;
			} catch (e) {
				if (mine === token) options.value = [];
			} finally {
				if (mine === token) loading.value = false;
			}
		}
		async function resolveTitle() {
			titleOf.value = props.title || "";
			if (props.fetcher || !props.modelValue || !props.titleField) return;
			try {
				const rows = await getList(props.doctype, { name: props.modelValue }, ["name", props.titleField], { limit_page_length: 1 });
				if (rows.length) titleOf.value = rows[0][props.titleField] || "";
			} catch (e) {
				/* giữ mã */
			}
		}
		watch(() => props.modelValue, resolveTitle, { immediate: true });

		const shown = computed(() => (props.modelValue ? (titleOf.value ? titleOf.value + " · " : "") + props.modelValue : ""));
		const start = () => {
			open.value = true;
			query.value = "";
			search();
		};
		const onInput = (e) => {
			query.value = e.target.value;
			open.value = true;
			clearTimeout(timer);
			timer = setTimeout(search, 300);
		};
		const pick = (o) => {
			emit("update:modelValue", o.name);
			emit("picked", o);
			nextTick(() => (titleOf.value = o.title));
			open.value = false;
		};
		const clear = () => emit("update:modelValue", "");
		const close = () => setTimeout(() => (open.value = false), 120);
		const onKey = (e) => {
			if (e.key === "Escape") open.value = false;
			else if (e.key === "ArrowDown") (e.preventDefault(), (active.value = Math.min(active.value + 1, options.value.length - 1)));
			else if (e.key === "ArrowUp") (e.preventDefault(), (active.value = Math.max(active.value - 1, 0)));
			else if (e.key === "Enter" && open.value && props.modelValue && !query.value.trim() && !active.value) {
				// Đã có giá trị, chưa gõ và chưa chọn dòng khác: giữ nguyên, không thay bằng dòng đầu danh sách.
				e.preventDefault();
				e.ncNext = true;
				open.value = false;
			} else if (e.key === "Enter" && open.value && options.value[active.value]) (e.preventDefault(), pick(options.value[active.value]));
		};
		return { listId, open, query, options, active, loading, shown, start, onInput, pick, clear, close, onKey, __ };
	},
};
</script>
