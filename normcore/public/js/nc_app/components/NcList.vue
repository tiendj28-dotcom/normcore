<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<input v-model="search" type="search" :aria-label="__('Tìm')" :placeholder="__('Tìm trong danh sách')" />
			<div class="tw">
				<table class="t">
					<thead><tr><th v-for="c in columns" :key="c[0]" :class="c[2] === 'num' ? 'num' : ''">{{ __(c[1]) }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in shown" :key="r.name">
							<td v-for="c in columns" :key="c[0]" :class="c[2] === 'num' ? 'num' : ''">{{ cell(r[c[0]], c[2]) }}</td>
							<td><a class="b" :href="deskUrl(r.name)" target="_blank" rel="noopener">{{ readOnly ? __("Xem trên Desk") : __("Mở trên Desk") }}</a></td>
						</tr>
						<tr v-if="!shown.length"><td :colspan="columns.length + 1" class="mut">{{ emptyText || __("Chưa có bản ghi nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "./NcScreen.vue";
import { getList } from "../api.js";
import { useLoad } from "../load.js";
import { n0, n2, ngay } from "../format.js";
import { __ } from "../i18n.js";
import { deskUrlFromSlug } from "../desk.js";

// Danh sách chỉ đọc một DocType qua frappe.client.get_list (kiểm quyền theo server); sửa ở Desk (ASM-NORM114-04).
export default {
	name: "NcList",
	components: { NcScreen },
	props: {
		doctype: { type: String, required: true },
		columns: { type: Array, required: true }, // [[trường, nhãn, kiểu: num|date|check]]
		title: String,
		sub: { type: String, default: "" },
		emptyText: { type: String, default: "" },
		readOnly: Boolean,
		orderBy: { type: String, default: "modified desc" },
	},
	setup(props) {
		const search = ref("");
		const { state, data, error, reload } = useLoad(() =>
			getList(props.doctype, null, ["name", ...props.columns.map((c) => c[0])], { order_by: props.orderBy })
		);
		const shown = computed(() => {
			const q = search.value.trim().toLowerCase();
			const rows = data.value || [];
			return q ? rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q)) : rows;
		});
		const cell = (v, kind) => {
			if (v == null || v === "") return "";
			if (kind === "num") return Number.isInteger(+v) ? n0(v) : n2(v);
			if (kind === "date") return ngay(v);
			if (kind === "check") return +v ? __("Có") : __("Không");
			return v;
		};
		const slug = props.doctype.toLowerCase().replace(/ /g, "-");
		const deskUrl = (name) => deskUrlFromSlug(slug, name);
		return { search, shown, state, error, reload, cell, deskUrl, __ };
	},
};
</script>
