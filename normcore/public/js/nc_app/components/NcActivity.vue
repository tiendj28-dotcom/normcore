<template>
	<details class="card nc-act" style="flex:1 1 100%" @toggle="onToggle">
		<summary>{{ __("Bình luận, tệp đính kèm, giao việc, lịch sử sửa") }}</summary>
		<p v-if="!d && !note" class="mut" role="status">{{ __("Đang tải…") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<template v-if="d">
			<div class="acts">
				<button v-if="d.can_act" type="button" class="b s" :aria-pressed="d.liked ? 'true' : 'false'" :disabled="busy" @click="act('toggle_like', { add: d.liked ? 0 : 1 })">{{ d.liked ? __("Bỏ quan tâm") : __("Quan tâm") }}</button>
				<span v-if="d.likes.length" class="mut">{{ __("Quan tâm: {0}", [d.likes.join(", ")]) }}</span>
				<button v-if="d.can_print" type="button" class="b s" :disabled="busy" @click="print">{{ __("Tải PDF bản ghi") }}</button>
			</div>
			<div class="nc-act-grid">
				<section>
					<h3>{{ __("Bình luận") }} ({{ d.comments.length }})</h3>
					<form v-if="d.can_act" @submit.prevent="comment"><label>{{ __("Viết bình luận") }}<textarea v-model="text" rows="2"></textarea></label>
						<button type="submit" class="b s" :disabled="busy || !text.trim()">{{ __("Gửi bình luận") }}</button></form>
					<div v-for="c in d.comments" :key="c.name" class="nc-note"><b>{{ c.by }}</b> <small class="mut">{{ ngayGio(c.at) }}</small>
						<p class="pre">{{ c.text }}</p><button v-if="c.mine" type="button" class="b s" :disabled="busy" @click="act('delete_comment', { comment: c.name }, true)">{{ __("Xóa bình luận") }}</button></div>
					<p v-if="!d.comments.length" class="mut">{{ __("Chưa có bình luận.") }}</p>
				</section>
				<section>
					<h3>{{ __("Tệp đính kèm") }} ({{ d.files.length }})</h3>
					<div v-for="f in d.files" :key="f.name" class="nc-note"><a :href="f.file_url" target="_blank" rel="noopener">{{ f.file_name || f.file_url }}</a> <small class="mut">{{ ngayGio(f.creation) }}</small>
						<button v-if="d.can_write" type="button" class="b s" :disabled="busy" @click="act('remove_file', { file: f.name }, true)">{{ __("Gỡ tệp") }}</button></div>
					<p v-if="!d.files.length" class="mut">{{ __("Chưa có tệp nào.") }}</p>
					<label v-if="d.can_write">{{ __("Thêm tệp") }}<input type="file" :disabled="busy" @change="attach" /></label>
					<h3>{{ __("Thẻ") }}</h3>
					<p v-if="d.tags.length" class="acts"><span v-for="t in d.tags" :key="t" class="tag">{{ t }} <button v-if="d.can_write" type="button" class="nc-x" :aria-label="__('Gỡ thẻ {0}', [t])" :disabled="busy" @click="act('set_tag', { tag: t, remove: 1 })">×</button></span></p>
					<p v-else class="mut">{{ __("Chưa có thẻ.") }}</p>
					<form v-if="d.can_write" @submit.prevent="addTag"><label>{{ __("Thêm thẻ") }}<input v-model="tag" type="text" maxlength="60" /></label>
						<button type="submit" class="b s" :disabled="busy || !tag.trim()">{{ __("Gắn thẻ") }}</button></form>
				</section>
				<section>
					<h3>{{ __("Giao việc") }} ({{ d.assignments.length }})</h3>
					<div v-for="t in d.assignments" :key="t.name" class="nc-note"><b>{{ t.to }}</b>: {{ t.description }} <small class="mut">{{ t.by ? __("{0} giao", [t.by]) : "" }}{{ t.date ? " · " + __("hạn {0}", [ngay(t.date)]) : "" }}</small>
						<div v-if="t.mine" class="acts"><button type="button" class="b s" :disabled="busy" @click="act('close_assignment', { todo: t.name }, true)">{{ __("Đã xong") }}</button><button type="button" class="b s" :disabled="busy" @click="act('close_assignment', { todo: t.name, cancel: 1 }, true)">{{ __("Hủy giao") }}</button></div></div>
					<p v-if="!d.assignments.length" class="mut">{{ __("Chưa giao cho ai.") }}</p>
					<form v-if="d.can_act" @submit.prevent="assign">
						<NcPicker v-model="to.user" :fetcher="people" :label="__('Giao cho')" @picked="to.title = $event.title" :title="to.title" />
						<label>{{ __("Việc cần làm") }}<input v-model="to.description" type="text" /></label>
						<label>{{ __("Hạn") }}<input v-model="to.date" type="date" /></label>
						<button type="submit" class="b s" :disabled="busy || !to.user">{{ __("Giao việc") }}</button>
					</form>
				</section>
			</div>
			<h3>{{ __("Lịch sử sửa") }}</h3>
			<ol class="nc-hist">
				<li v-for="(v, i) in d.history" :key="i"><b>{{ v.by }}</b> <small class="mut">{{ ngayGio(v.at) }}</small>
					<ul><li v-for="(c, j) in v.items" :key="j"><b>{{ c.label }}</b>: <span v-if="c.old" class="pre"><s>{{ cut(c.old) }}</s> → </span><span class="pre">{{ cut(c.new) || __("(để trống)") }}</span></li>
						<li v-if="!v.items.length" class="mut">{{ __("Chỉ đổi thông tin hệ thống.") }}</li></ul></li>
				<li><b>{{ d.created.by }}</b> <small class="mut">{{ ngayGio(d.created.at) }}</small> · {{ __("Tạo bản ghi") }}</li>
			</ol>
			<button v-if="d.more" type="button" class="b s" :disabled="busy" @click="older">{{ __("Xem cũ hơn") }}</button>
		</template>
	</details>
</template>

<script>
import { reactive, ref } from "vue";
import NcPicker from "./NcPicker.vue";
import { call } from "../api.js";
import { useWork } from "../load.js";
import { download, uploadPrivate } from "../upload.js";
import { ngay, ngayGio } from "../format.js";
import { __ } from "../i18n.js";

const API = "normcore.api.nc_data.";
// Phần ghi chép kèm mọi bản ghi, như chân form của Desk (NORM-115 T62). Chỉ tải khi mở ra.
export default {
	name: "NcActivity",
	components: { NcPicker },
	props: { doctype: { type: String, required: true }, name: { type: String, required: true } },
	setup(props) {
		const { busy, note, work } = useWork();
		const d = ref(null);
		const text = ref("");
		const tag = ref("");
		const to = reactive({ user: "", title: "", description: "", date: "" });
		const who = () => ({ doctype: props.doctype, name: props.name });
		const load = async () => (d.value = await call(API + "get_activity", who()));
		// `alone`: API chỉ nhận mã của chính dòng ghi chép.
		const act = (method, args, alone) => work(async () => (await call(API + method, alone ? args : { ...who(), ...args }), load()));
		return {
			d, busy, note, text, tag, to, act, ngay, ngayGio, __,
			cut: (s) => (s.length > 400 ? s.slice(0, 400) + "…" : s),
			onToggle: (e) => e.target.open && !d.value && work(load),
			comment: async () => (await act("add_comment", { text: text.value })) && (text.value = ""),
			addTag: async () => (await act("set_tag", { tag: tag.value })) && (tag.value = ""),
			attach: (e) => {
				const file = e.target.files[0];
				const input = e.target;
				if (file) work(async () => (await call(API + "attach_file", { ...who(), file_url: await uploadPrivate(file) }), (input.value = ""), load()));
			},
			assign: async () => (await act("assign", { user: to.user, description: to.description, date: to.date || null })) && Object.assign(to, { user: "", title: "", description: "", date: "" }),
			people: async (txt) => (await call(API + "search_people", { ...who(), txt })).map((u) => ({ name: u.name, title: u.full_name })),
			print: () => work(() => download("frappe.utils.print_format.download_pdf", who())),
			older: () =>
				work(async () => {
					const next = await call(API + "get_activity", { ...who(), start: d.value.history.length });
					d.value.history.push(...next.history);
					d.value.more = next.more;
				}),
		};
	},
};
</script>
