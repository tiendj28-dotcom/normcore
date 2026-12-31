<template>
	<div ref="root" class="bell" @keydown.esc="open = false">
		<button type="button" :aria-expanded="open ? 'true' : 'false'" :aria-label="__('Thông báo: {0} chưa đọc, {1} việc cần làm', [box.unread, box.pending.length])" @click="toggle">{{ __("Thông báo") }}<span v-if="box.unread + box.pending.length" class="n">{{ box.unread + box.pending.length }}</span></button>
		<div v-if="open" class="card pop">
			<h3>{{ __("Việc cần làm") }} ({{ box.pending.length }})</h3>
			<component :is="p.href ? 'a' : 'p'" v-for="p in box.pending" :key="p.doctype + p.name" :href="p.href || null" @click="open = false">{{ p.task }}: {{ p.title || p.name }}<small class="mut"> · {{ ngay(p.since) }}{{ p.overdue ? " · " + __("Quá hạn") : "" }}</small></component>
			<template v-if="box.assigned.length">
				<h3>{{ __("Được giao") }} ({{ box.assigned.length }})</h3>
				<a v-for="t in box.assigned" :key="t.name" :href="t.href" @click="open = false">{{ t.description }}<small class="mut"> · {{ t.reference_name }}{{ t.date ? " · " + __("hạn {0}", [ngay(t.date)]) : "" }}</small></a>
			</template>
			<p v-if="!box.pending.length && !box.assigned.length" class="mut">{{ __("Không có việc chờ bạn.") }}</p>
			<h3>{{ __("Thông báo") }}</h3>
			<a v-for="n in box.notifications" :key="n.name" :class="{ un: !n.read }" :href="n.href || '#' + here()" @click="read(n)">{{ n.subject }}<small class="mut"> · {{ ngayGio(n.creation) }}</small></a>
			<p v-if="!box.notifications.length" class="mut">{{ __("Chưa có thông báo nào.") }}</p>
			<button v-if="box.unread" type="button" class="b s" @click="readAll">{{ __("Đánh dấu đã đọc hết") }}</button>
		</div>
	</div>
</template>

<script>
import { onBeforeUnmount, onMounted, reactive, ref } from "vue";
import { call } from "../api.js";
import { withTaskNames } from "../names.js";
import { recordOf, screenOf } from "../routes.js";
import { ngay, ngayGio } from "../format.js";
import { __ } from "../i18n.js";

// Chuông /nc (NORM-115 T9, G11): Notification Log của người dùng và việc chờ (nc_portal.get_inbox).
export default {
	name: "NcBell",
	setup() {
		const box = reactive({ unread: 0, assigned: [], pending: [], notifications: [] });
		const open = ref(false);
		const root = ref(null);
		let last = 0;
		async function load(force) {
			if (!force && Date.now() - last < 15000) return;
			last = Date.now();
			try {
				const r = await call("normcore.api.nc_portal.get_inbox");
				box.unread = r.unread;
				box.assigned = (r.assigned || []).map((t) => ({ ...t, href: recordOf(t.reference_type, t.reference_name, t.state) }));
				box.pending = (await withTaskNames(r.pending)).map((p) => ({ ...p, href: screenOf(p.doctype, p.name, p.state) }));
				box.notifications = r.notifications.map((n) => ({ ...n, subject: String(n.subject || "").replace(/<[^>]+>/g, ""), href: n.document_type && n.document_name ? recordOf(n.document_type, n.document_name, n.state) : "" }));
			} catch (e) {
				/* chuông không chặn màn hình đang mở */
			}
		}
		const onHash = () => {
			open.value = false;
			load(false);
		};
		const outside = (e) => open.value && root.value && !root.value.contains(e.target) && (open.value = false);
		let timer = 0;
		onMounted(() => {
			load(true);
			timer = setInterval(() => !document.hidden && load(true), 120000);
			window.addEventListener("hashchange", onHash);
			document.addEventListener("click", outside, true);
		});
		onBeforeUnmount(() => {
			clearInterval(timer);
			window.removeEventListener("hashchange", onHash);
			document.removeEventListener("click", outside, true);
		});
		return {
			box, open, root, ngay, ngayGio, __,
			here: () => (location.hash || "#chon").slice(1),
			toggle: () => ((open.value = !open.value), open.value && load(true)),
			read: async (n) => {
				open.value = false;
				if (n.read) return;
				await call("normcore.api.nc_portal.mark_read", { names: [n.name] }).catch(() => {});
				load(true);
			},
			readAll: async () => {
				await call("normcore.api.nc_portal.mark_read", { names: box.notifications.filter((n) => !n.read).map((n) => n.name) }).catch(() => {});
				load(true);
			},
		};
	},
};
</script>
