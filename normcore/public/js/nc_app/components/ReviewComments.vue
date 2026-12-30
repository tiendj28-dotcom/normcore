<template>
	<ul v-if="rows && rows.length" class="ql">
		<li v-for="c in rows" :key="c.name" class="note" :class="{ w: !c.resolved }"><template v-if="c.where"><b>{{ c.where }}</b> · </template><b>{{ who[c.owner] || c.owner }}</b> · {{ ngayGio(c.creation) }}
			<span class="tag" :class="c.resolved ? 'p' : ''">{{ c.resolved ? __("Đã xử lý") : __("Chưa xử lý") }}</span> <span v-if="c.review_state" class="mut">{{ __("Ghi khi {0}", [c.review_state]) }}</span>
			<p class="pre">{{ c.comment }}</p>
			<button v-if="canResolve" type="button" class="b s" @click="$emit('resolve', c)">{{ c.resolved ? __("Mở lại") : __("Đánh dấu đã xử lý") }}</button></li>
	</ul>
</template>

<script>
import { ref, watch } from "vue";
import { nameMap } from "../names.js";
import { ngayGio } from "../format.js";
import { __ } from "../i18n.js";

// Ý kiến thẩm định ở một phần, một bước hoặc chung (NORM-115 T3). Dòng có `where` thì hiện chỗ được góp ý.
export default {
	name: "ReviewComments",
	props: { rows: { type: Array, default: () => [] }, canResolve: Boolean },
	emits: ["resolve"],
	setup(props) {
		const who = ref({});
		watch(() => props.rows, async (v) => v && v.length && (who.value = await nameMap("User", "full_name", v.map((c) => c.owner))), { immediate: true });
		return { who, ngayGio, __ };
	},
};
</script>
