<template>
	<form class="nc-pe__panel nc-pe__form" data-form @submit.prevent="$emit('save')" @keydown.esc="$emit('cancel')">
		<h4 class="nc-pe__h3">{{ form.row ? form.row.step_id : __("Add step") }}</h4>
		<div class="nc-pe__fields">
			<label class="nc-pe__field">
				<span>{{ __("Phase") }}</span>
				<select v-model="form.phase" class="form-control">
					<option v-for="p in phases" :key="p" :value="p">{{ __(p) }}</option>
				</select>
			</label>
			<label class="nc-pe__field nc-pe__field--wide"><span>{{ __("Step title") }}</span><input v-model="form.step_title" class="form-control" required /></label>
		</div>
		<label class="nc-pe__field"><span>{{ __("Description") }}</span><textarea v-model="form.description" class="form-control" rows="4" required></textarea></label>
		<div class="nc-pe__row">
			<button type="submit" class="btn btn-primary" :disabled="busy">{{ __("Save") }}</button>
			<button type="button" class="btn btn-default" @click="$emit('cancel')">{{ __("Cancel") }}</button>
		</div>
	</form>
</template>

<script>
// Biểu mẫu thêm, sửa bước: hiện tại chỗ trong danh sách bước. `form` là đối tượng reactive của ProcedureEditor.
export default {
	name: "StepForm",
	props: { form: { type: Object, required: true }, phases: { type: Array, required: true }, busy: Boolean },
	emits: ["save", "cancel"],
};
</script>
