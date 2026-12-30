<template>
	<section v-if="chain" class="card" style="flex:1 1 480px">
		<h2>{{ __("Tình trạng từ quy trình tới giá") }}</h2>
		<div v-for="i in items" :key="i.key">
			<h3>{{ i.label }} <span v-for="b in i.badges" :key="b" class="tag">{{ b.label || b }}</span></h3>
			<p v-if="!i.rows.length" class="mut">{{ i.message || "—" }}</p>
			<div v-else class="tw"><table class="t"><tbody><tr v-for="r in i.rows" :key="r.department">
				<td>{{ r.department_name }}</td><td>{{ r.state === "no_permission" ? __("Không có quyền xem") : r.status }} <span v-for="b in r.badges" :key="b" class="tag w">{{ b.label || b }}</span></td><td>{{ r.date ? ngay(r.date) : "" }}</td>
				<td><a v-if="r.href" class="b s" :href="r.href">{{ __("Mở") }}</a></td></tr></tbody></table></div>
		</div>
		<p v-if="norm.error && !norm.pick" class="note e" role="alert">{{ norm.error }}</p>
		<div v-if="acts" class="bs">
			<a v-if="canDraft" class="b" :class="{ p: next === 'procedure' }" :href="'#bs.moi/' + encodeURIComponent(name)">{{ __("Soạn quy trình") }}</a>
			<button v-for="s in norm.sources" :key="s.procedure" type="button" class="b" :class="{ p: next === 'norm_set' }" :disabled="norm.busy" @click="norm.start(s)">{{ norm.sources.length > 1 ? __("Tạo bộ định mức: {0}", [s.department_name]) : __("Tạo bộ định mức") }}</button>
			<a v-if="next === 'cost' && hasPersona('tc')" class="b p" href="#tc.tg.kq">{{ __("Tính giá") }}</a>
		</div>
		<NcConfirm v-if="norm.pick" :title="__('Tạo bộ định mức')" :ok-label="__('Tạo bộ định mức')" :identity="{ name: norm.pick.department_name, code: norm.pick.procedure, sub: 'v' + norm.pick.version_no }" :consequence="__('Tạo bộ định mức ở Nháp từ nguồn lực của quy trình này.')" :valid="!norm.pick.required || !!norm.system" :busy="norm.busy" :error="norm.error" @close="norm.pick = null" @ok="norm.create">
			<label v-if="norm.pick.systems.length">{{ __("Hệ thống xét nghiệm") }} *<select v-model="norm.system"><option value="">—</option><option v-for="s in norm.pick.systems" :key="s.name" :value="s.name">{{ s.name }}{{ s.open_set ? " · " + __("đang có bộ nháp {0}", [s.open_set]) : "" }}</option></select></label>
			<p v-if="norm.pick.template" class="mut">{{ __("Áp mẫu định mức {0}.", [norm.pick.template]) }}</p>
		</NcConfirm>
	</section>
	<section v-if="sys && sys.is_paraclinical" class="card" style="flex:1 1 420px">
		<h2>{{ __("Hệ thống xét nghiệm") }}</h2>
		<div v-for="x in sys.departments" :key="x.department">
			<h3>{{ x.department_name }}</h3>
			<p v-if="x.warning" class="note w">{{ __("Tổng tỷ lệ sản lượng là {0}%, phải bằng 100%.", [n2(x.total_share)]) }}</p>
			<ul><li v-for="s in x.systems" :key="s.name"><a :href="systemHref(s.name)">{{ s.name }}</a> · {{ s.equipment_name || "—" }} · {{ n2(s.volume_share_pct) }}% · {{ s.status }}</li></ul>
		</div>
		<p v-if="!sys.departments.length" class="mut">{{ __("Chưa có hệ thống xét nghiệm nào.") }}</p>
		<div v-if="sys.can_create && addSystemHref" class="bs"><a class="b" :href="addSystemHref">{{ __("Thêm hệ thống xét nghiệm") }}</a></div>
	</section>
</template>

<script>
import { computed, onMounted, reactive, ref } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { call } from "../../api.js";
import { canOpen, recordOf, screenOf } from "../../routes.js";
import { hasPersona, useNormStart } from "../../approval.js";
import { n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form dịch vụ kỹ thuật (SCR-DSK-006): service.get_chain_status, test_system.get_service_systems.
export default {
	name: "ServiceExtra",
	components: { NcConfirm },
	props: { name: { type: String, required: true } },
	setup(props) {
		const chain = ref(null);
		const sys = ref(null);
		const norm = reactive(useNormStart());
		const boot = window.nc_boot.boot || {};
		onMounted(async () => {
			norm.load(props.name);
			chain.value = await call("normcore.api.service.get_chain_status", { service: props.name }).catch(() => null);
			sys.value = await call("normcore.api.test_system.get_service_systems", { service: props.name }).catch(() => null);
		});
		return {
			chain, sys, norm, hasPersona, n2, ngay, __,
			// Chặng đầu tiên còn thiếu trong chuỗi quy trình → định mức → giá thành.
			next: computed(() => (chain.value.items.find((i) => ["procedure", "norm_set", "cost"].includes(i.key) && i.state === "empty") || {}).key || ""),
			acts: !boot.read_only,
			canDraft: hasPersona("bs") && (boot.is_admin || ["NC Clinician", "NC Department Head"].some((r) => (boot.roles || []).includes(r))),
			systemHref: (n) => recordOf("NC Test System", n),
			addSystemHref: canOpen("xn.ht") ? "#xn.ht/+technical_service=" + encodeURIComponent(props.name) : "",
			// Mục "Giá đã duyệt" đã có bảng riêng ngay trên form.
			items: computed(() => chain.value.items.filter((i) => i.key !== "price").map((i) => ({ ...i, rows: i.rows.map((r) => ({ ...r, href: r.name ? screenOf(r.doctype, r.name) : "" })) }))),
		};
	},
};
</script>
