<template>
	<div>
		<div v-if="tabs.length > 1 && !editing" class="nc-tabs"><div class="seg"><a v-for="t in tabs" :key="t.key" :href="base(t)" :aria-current="t === tab ? 'page' : null">{{ __(t.tab) }}</a></div></div>
		<component :is="tab.detail" v-if="editing && tab.detail && (record || tab.detailNew)" :key="'d' + record" :arg="record" :back="base(tab)" :read-only="readOnly" />
		<NcForm v-else-if="editing" :key="tab.key + record" :doctype="tab.doctype" :name="record" :label="__(tab.label)" :intro="tab.intro ? __(tab.intro) : ''" :back="base(tab)" :open="open" :preset="preset" :copy-from="copyFrom" :can-create="!readOnly && tab.create !== false" :after="tab.after || null" :tables="tab.tables || {}" :frozen-text="tab.frozenText ? __(tab.frozenText) : ''" :read-only="readOnly" />
		<NcForm v-else-if="tab.single" :key="tab.key" :doctype="tab.doctype" :label="__(tab.label)" :intro="tab.intro ? __(tab.intro) : ''" :back="base(tabs[0])" :confirm="tab.confirm || null" :after="tab.after || null" :read-only="readOnly" />
		<component :is="tab.component" v-else-if="tab.component" :key="tab.key" v-bind="tab.props" :read-only="readOnly" />
		<NcList v-else :key="tab.key" v-bind="tab.list" :doctype="tab.doctype" :open="open" :add-href="readOnly || tab.create === false ? '' : base(tab) + (base(tab).includes('/') ? '+' : '/+')" :add-label="__('Thêm {0}', [__(tab.label)])" :action="readOnly ? null : tab.action" :read-only="readOnly" />
	</div>
</template>

<script>
import { computed } from "vue";
import NcList from "./NcList.vue";
import NcForm from "./NcForm.vue";
import { __ } from "../i18n.js";

// Danh sách và form của một hay nhiều loại dữ liệu trên cùng một màn (NORM-115 T14).
// Địa chỉ: #màn · #màn/<tên> · #màn/+ · #màn/+trường=giá trị; loại thứ hai trở đi thêm tiền tố "<khóa>:".
export default {
	name: "NcRecords",
	components: { NcList, NcForm },
	props: { screen: { type: String, required: true }, tabs: { type: Array, required: true }, arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const tab = computed(() => props.tabs.slice(1).find((t) => props.arg.startsWith(t.key + ":")) || props.tabs[0]);
		const rest = computed(() => (tab.value === props.tabs[0] ? props.arg : props.arg.slice(tab.value.key.length + 1)));
		const base = (t) => "#" + props.screen + (t === props.tabs[0] ? "" : "/" + t.key + ":");
		return {
			tab, base, __,
			editing: computed(() => !!rest.value),
			record: computed(() => (rest.value.startsWith("+") ? "" : rest.value)),
			copyFrom: computed(() => (rest.value.startsWith("+copy=") ? rest.value.slice(6) : "")),
			preset: computed(() => (rest.value.startsWith("+") && rest.value.includes("=") ? { [rest.value.slice(1).split("=")[0]]: rest.value.split("=").slice(1).join("=") } : {})),
			open: (name) => (tab.value === props.tabs[0] ? "#" + props.screen + "/" : base(tab.value)) + encodeURIComponent(name),
		};
	},
};
</script>
