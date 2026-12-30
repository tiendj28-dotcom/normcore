<template>
	<div>
		<header class="top"><a class="brand" href="#chon">NormCore</a><nav><a :href="'#tro-giup'" aria-current="page">{{ __("Trợ giúp") }}</a></nav></header>
		<header class="band"><div class="tt"><h1>{{ __("Trợ giúp") }}</h1><p>{{ __("Mỗi vai làm gì, theo thứ tự nào.") }}</p></div></header>
		<main class="cols">
			<section class="card" style="flex:1 1 100%">
				<h2>{{ __("Đường đi của một dịch vụ") }}</h2>
				<p>{{ __("Quy trình (soạn, trưởng khoa duyệt, hội đồng thẩm định, giám đốc ban hành) → Định mức (khoa xác nhận, Tài chính khóa) → Tính giá (chạy, đối soát, khóa) → Phương án giá (khoa xác nhận, giám đốc phê duyệt).") }}</p>
			</section>
			<section v-for="p in shown" :key="p.key" class="card" style="flex:1 1 360px">
				<h2>{{ __(p.label) }}</h2>
				<ol><li v-for="(s, i) in HELP[p.key]" :key="i">{{ __(s[0]) }} <a v-if="s[1]" :href="'#' + s[1]">{{ __("Mở") }}</a></li></ol>
			</section>
			<p v-if="personaKey && personas.length > 1"><a href="#tro-giup">{{ __("Xem trợ giúp của mọi vai bạn có") }}</a></p>
		</main>
	</div>
</template>

<script>
import { __ } from "../i18n.js";

const HELP = {
	bs: [["Chọn dịch vụ chưa có quy trình rồi tạo bản nháp, tự soạn hoặc nhờ AI soạn.", "bs.viec"], ["Điền các phần, các bước và nguồn lực của từng bước.", "bs.soan"], ["Gửi trưởng khoa. Bị trả lại thì sửa theo lý do rồi gửi lại.", "bs.ds"], ["Khi quy trình đã ban hành, tạo bộ định mức.", "bs.dm"]],
	dd: [["Lập phiếu bấm giờ cho dịch vụ đã có quy trình ban hành.", "dd.phieu"], ["Từng bước: bấm Bắt đầu, Dừng, rồi Ghi ca.", "dd.phieu"], ["Xem trung vị số phút và áp vào bộ định mức Nháp.", "dd.kq"]],
	tk: [["Xem quy trình chờ duyệt, Đồng ý hoặc Từ chối kèm lý do.", "tk.duyet"], ["Xác nhận từng dòng định mức, rồi xác nhận chuyên môn cả bộ.", "tk.dm"], ["Rà soát quy trình khi văn bản căn cứ thay đổi.", "tk.rs"]],
	xn: [["Khai hệ thống xét nghiệm và máy chính.", "xn.ht"], ["Khai nội kiểm, chuẩn máy, ngoại kiểm.", "xn.cl"], ["Lập định mức cho một kết quả xét nghiệm.", "xn.dm"]],
	hd: [["Xem quy trình và ghi ý kiến vào phần hoặc bước.", "hd.td"], ["Thư ký kết luận Thông qua hoặc Từ chối.", "hd.td"]],
	gd: [["Ban hành quy trình đã được hội đồng thông qua: nhập số quyết định và ngày hiệu lực.", "gd.qd"], ["Phê duyệt phương án giá; dòng dưới giá thành phải xem riêng từng dòng.", "gd.pa"], ["Theo dõi tiến độ từng khoa.", "gd.tq"]],
	tc: [["Nạp và chốt số liệu kế toán, sản lượng.", "tc.dv.kt"], ["Khóa bộ định mức khoa đã xác nhận.", "tc.kh"], ["Chạy tính giá, đối soát chi phí, khóa lần tính.", "tc.tg.kq"], ["So với giá tham chiếu, lập phương án giá và gửi duyệt.", "tc.gia.ss"]],
	nl: [["Cập nhật đơn giá mặt hàng, kèm chứng từ.", "nl.mh"], ["Khai thiết bị, phòng và công suất.", "nl.tb"], ["Theo dõi hạn hồ sơ tuân thủ.", "nl.hs"]],
	vb: [["Thêm văn bản, khai báo văn bản thay thế.", "vb.tv"], ["Giữ danh mục kỹ thuật.", "vb.dm"], ["Xác nhận ánh xạ mục hướng dẫn với dịch vụ.", "vb.ax"]],
	qt: [["Gán vai trò và khoa cho người dùng.", "qt.nd"], ["Nhập dữ liệu ban đầu từ Excel.", "qt.xl"], ["Đặt tham số vận hành, thư ký hội đồng.", "qt.ts"]],
	ks: [["Tra nhật ký theo người, loại bản ghi, ngày.", "ks.nk"], ["Truy một con số giá về bước và nguồn.", "ks.gt"]],
	tv: [["Xem kết quả bấm giờ.", "tv.bg"], ["Kiểm giá tham chiếu.", "tv.gtc"], ["Xem dữ liệu còn thiếu.", "tv.thieu"]],
};
// Trợ giúp tĩnh theo vai (NORM-115 T9). Không gọi API.
export default {
	name: "NcHelp",
	props: { personas: { type: Array, required: true }, personaKey: { type: String, default: "" } },
	setup: () => ({ HELP, __ }),
	computed: {
		shown() {
			const mine = this.personas.filter((p) => HELP[p.key]);
			return this.personaKey ? mine.filter((p) => p.key === this.personaKey) : mine;
		},
	},
};
</script>
