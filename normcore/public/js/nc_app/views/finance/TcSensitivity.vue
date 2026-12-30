<template>
	<NcScreen :title="__('Thử giả định')" :sub="__('Tính thử giá thành với giả định khác, không lưu gì.')">
		<section class="card" style="flex:1 1 560px">
			<p>{{ __("Phân tích độ nhạy mở ở trang quản trị và không ghi dữ liệu. Chọn dịch vụ trong một lần tính ở trang đó.") }}</p>
			<p><a class="b p" :href="desk('sensitivity')" target="_blank" rel="noopener">{{ __("Mở phân tích độ nhạy") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import NcScreen from "../../components/NcScreen.vue";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// tc.tg.dn (SCR-DSK-040): chưa dựng lại trên /nc; dẫn sang trang Desk hiện có (ASM-NORM114-04).
export default { name: "TcSensitivity", components: { NcScreen }, setup: () => ({ desk: deskUrlFromSlug, __ }) };
</script>
