<template><SurgeryRates oncall :rows="rows" :doc="doc" :read-only="readOnly" /></template>

<script>
import SurgeryRates from "./SurgeryRates.vue";

// Mức trực 24/24 giờ ngày thường theo hạng cơ sở (FR-RES-030).
export default { name: "OncallRates", components: { SurgeryRates }, props: { rows: { type: Array, required: true }, doc: { type: Object, required: true }, readOnly: Boolean } };
</script>
