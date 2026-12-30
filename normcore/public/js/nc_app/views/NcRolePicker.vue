<template>
	<div>
		<header class="pick">
			<span class="brand">NormCore</span>
			<h1>{{ __("Bạn làm việc với vai trò nào?") }}</h1>
			<p>{{ __("Từ quy trình kỹ thuật tới giá dịch vụ.") }} {{ admin ? __("Quản trị xem được mọi vai; muốn sửa ở vai chỉ xem thì cần được giao vai đó.") : __("Mỗi người chỉ thấy phần việc của mình.") }}</p>
		</header>
		<main class="rg5">
			<a v-for="c in cards" :key="c.key" class="ro" :href="'#' + c.home"><b>{{ __(c.label) }}</b><span>{{ __(DESC[c.key] || "") }}</span><small v-if="c.view_only" class="mut">{{ __("Chỉ xem") }}</small></a>
			<p v-if="!cards.length" class="note w">{{ __("Tài khoản này chưa có vai trò Normcore nào. Liên hệ Quản trị.") }}</p>
		</main>
		<p class="foot">
			<a href="#ban-do">{{ __("Bản đồ nghiệp vụ") }}</a> · <a href="#tro-giup">{{ __("Trợ giúp") }}</a> · <a :href="desk">{{ __("Trang quản trị") }}</a> ·
			<a href="#" @click.prevent="$emit('logout')">{{ __("Đăng xuất") }}</a>
		</p>
	</div>
</template>

<script>
import { deskBase } from "../desk.js";
import { __ } from "../i18n.js";

const DESC = {
	bs: "Soạn quy trình, lập định mức", dd: "Bấm giờ từng bước trên máy tính bảng", tk: "Duyệt quy trình, xác nhận định mức", xn: "Hệ thống máy, nội kiểm, định mức một kết quả",
	hd: "Ghi ý kiến theo bước, kết luận thẩm định", gd: "Ban hành quy trình, phê duyệt giá, toàn viện", tc: "Nạp số liệu, tính giá, đối soát, phương án giá", nl: "Đơn giá, thiết bị, hồ sơ máy",
	vb: "Thư viện, danh mục, ánh xạ", qt: "Vai trò, dữ liệu, tham số", ks: "Nhật ký và truy vết", tv: "Kết quả bấm giờ, giá tham chiếu",
};
// Mỗi vai một thẻ, chỉ vai người dùng có: boot.persona_cards (NORM-115 C13).
export default { name: "NcRolePicker", props: { cards: { type: Array, required: true } }, emits: ["logout"], setup: (props) => ({ DESC, admin: props.cards.some((c) => c.view_only), desk: deskBase(), __ }) };
</script>
