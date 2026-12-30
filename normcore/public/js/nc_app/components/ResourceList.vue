<template>
	<div>
		<ul v-if="rows.length" class="ql">
			<li v-for="r in rows" :key="r.resource_row_id">
				<ResourceForm v-if="editing === r.resource_row_id" :row="r" :busy="busy" @cancel="editing = ''" @save="$emit('update', r, $event, () => (editing = ''))" />
				<div v-else class="acts" style="justify-content:space-between">
					<span><b>{{ r.resource_text }}</b> <small v-if="r.linked_name" class="mut">{{ r.linked_name }}</small> · {{ r.resource_type }} · {{ nq(r.quantity) }} {{ r.uom }}<template v-if="r.headcount > 1"> · {{ __("{0} người", [r.headcount]) }}</template> <span v-if="r.ai_suggested" class="tag w">{{ __("AI đề xuất") }}</span></span>
					<span v-if="canEdit" class="acts">
						<button v-if="r.ai_suggested" type="button" class="b s p" :disabled="busy" @click="$emit('accept', r)">{{ __("Chấp nhận") }}</button>
						<button type="button" class="b s" :disabled="busy" @click="editing = r.resource_row_id">{{ __("Sửa") }}</button>
						<button type="button" class="b s" :disabled="busy" @click="removing = r">{{ r.ai_suggested ? __("Bỏ") : __("Xóa") }}</button>
					</span>
				</div>
			</li>
		</ul>
		<p v-else><span class="tag w">{{ __("Chưa có nguồn lực") }}</span></p>
		<ResourceForm v-if="adding" :busy="busy" @cancel="adding = false" @save="$emit('add', $event, () => (adding = false))" />
		<button v-else-if="canEdit" type="button" class="b s" :disabled="busy" @click="adding = true">{{ __("Thêm nguồn lực") }}</button>
		<NcConfirm v-if="removing" :title="removing.ai_suggested ? __('Bỏ đề xuất nguồn lực') : __('Xóa nguồn lực')" :ok-label="removing.ai_suggested ? __('Bỏ') : __('Xóa')" :identity="{ name: removing.resource_text, code: removing.resource_row_id }" :consequence="__('Dòng nguồn lực bị xóa khỏi bước {0}; mã dòng không dùng lại.', [removing.step_id])" :busy="busy" @close="removing = null" @ok="(($emit('remove', removing)), (removing = null))" />
	</div>
</template>

<script>
import { ref } from "vue";
import ResourceForm from "./ResourceForm.vue";
import NcConfirm from "./NcConfirm.vue";
import { nq } from "../format.js";
import { __ } from "../i18n.js";

// Nguồn lực của một bước quy trình (NORM-115 T2, G40). Màn hình cha gọi API và truyền hàm đóng form khi lưu xong.
export default {
	name: "ResourceList",
	components: { ResourceForm, NcConfirm },
	props: { rows: { type: Array, default: () => [] }, canEdit: Boolean, busy: Boolean },
	emits: ["add", "update", "remove", "accept"],
	setup: () => ({ adding: ref(false), editing: ref(""), removing: ref(null), nq, __ }),
};
</script>
