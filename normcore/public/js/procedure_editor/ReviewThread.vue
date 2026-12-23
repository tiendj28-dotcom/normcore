<template>
	<div class="nc-pe__thread">
		<p v-if="!comments.length && !canComment" class="nc-pe__sub">{{ __("No review comments yet.") }}</p>
		<div v-for="c in comments" :key="c.name" class="nc-pe__comment" :class="{ 'nc-pe__comment--done': c.resolved }">
			<div class="nc-pe__small">
				<strong>{{ who(c.owner) }}</strong> · {{ __(c.review_state) }} · {{ when(c.creation) }}<template v-if="showTarget && (c.target_step_id || c.target_section)"> · {{ c.target_step_id || __(c.target_section) }}</template>
			</div>
			<p>{{ c.comment }}</p>
			<label v-if="canResolve" class="nc-pe__only"><input type="checkbox" :checked="!!c.resolved" :disabled="busy" @change="$emit('resolve', c, $event.target.checked)" /> {{ __("Resolved") }}</label>
			<span v-else-if="c.resolved" class="nc-pe__small">{{ __("Resolved") }}</span>
		</div>
		<form v-if="canComment" class="nc-pe__form nc-pe__form--in" @submit.prevent="send">
			<label class="nc-pe__field"><span>{{ label }}</span><textarea v-model="text" class="form-control" rows="2" required></textarea></label>
			<div><button type="submit" class="btn btn-default" :disabled="busy || !text.trim()">{{ __("Save comment") }}</button></div>
		</form>
	</div>
</template>

<script>
// Ý kiến thẩm định của một phần, một bước hoặc ý kiến chung; việc ghi do ProcedureEditor thực hiện.
export default {
	name: "ReviewThread",
	props: {
		comments: { type: Array, required: true },
		target: { type: String, default: "" },
		label: { type: String, default: "" },
		canComment: Boolean,
		canResolve: Boolean,
		showTarget: Boolean,
		busy: Boolean,
	},
	emits: ["submit", "resolve"],
	data() {
		return { text: "" };
	},
	methods: {
		who(user) {
			return (frappe.user && frappe.user.full_name && frappe.user.full_name(user)) || user;
		},
		when(value) {
			return value ? frappe.datetime.str_to_user(String(value).split(".")[0]) : "";
		},
		send() {
			this.$emit("submit", this.target, this.text, () => (this.text = "")); // chỉ xóa ô nhập khi máy chủ đã ghi
		},
	},
};
</script>
