<template>
	<div class="srch" role="search" @keydown.esc="open = false">
		<input v-model="q" type="search" :aria-label="__('Tìm quy trình, dịch vụ, định mức, lần tính')" :placeholder="__('Tìm theo tên hoặc mã')" @input="onInput" @focus="open = !!q.trim()" @blur="leave" />
		<div v-if="open" class="card pop" style="left:0;right:auto" @mousedown.prevent>
			<p v-if="busy" class="mut">{{ __("Đang tìm…") }}</p>
			<p v-else-if="!groups.length" class="mut">{{ __("Không thấy bản ghi nào bạn được xem.") }}</p>
			<div v-for="g in groups" :key="g.label">
				<h3>{{ __(g.label) }}</h3>
				<a v-for="r in g.rows" :key="r.name" :href="r.href" @click="open = false"><NcName :name="r.title" :code="r.name" :sub="r.state || ''" /></a>
			</div>
		</div>
	</div>
</template>

<script>
import { ref } from "vue";
import NcName from "./NcName.vue";
import { call } from "../api.js";
import { screenOf } from "../routes.js";
import { __ } from "../i18n.js";

// Ô tìm chung trên /nc (NORM-115 T9): nc_portal.search, chỉ trả bản ghi người dùng đọc được.
export default {
	name: "NcSearch",
	components: { NcName },
	setup() {
		const q = ref("");
		const open = ref(false);
		const busy = ref(false);
		const groups = ref([]);
		let timer = 0;
		let token = 0;
		async function run() {
			const my = ++token;
			if (q.value.trim().length < 2) return void (open.value = false);
			open.value = busy.value = true;
			try {
				const out = await call("normcore.api.nc_portal.search", { txt: q.value.trim() });
				if (my !== token) return;
				groups.value = out
					.map((g) => ({ ...g, rows: g.rows.map((r) => ({ ...r, href: screenOf(g.doctype, r.name, r.state) })).filter((r) => r.href) }))
					.filter((g) => g.rows.length);
			} catch (e) {
				if (my === token) groups.value = [];
			} finally {
				if (my === token) busy.value = false;
			}
		}
		return {
			q, open, busy, groups, __,
			onInput: () => (clearTimeout(timer), (timer = setTimeout(run, 300))),
			leave: () => setTimeout(() => (open.value = false), 150),
		};
	},
};
</script>
