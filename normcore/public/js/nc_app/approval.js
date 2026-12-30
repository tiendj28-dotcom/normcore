// Hành động duyệt qua hộp xác nhận, dùng chung cho hàng chờ (TkApprove) và màn xem (ReviewView), NORM-115 T22.
import { computed, ref } from "vue";
import { call } from "./api.js";
import { toast } from "./load.js";
import { __ } from "./i18n.js";

const CHECKED = ["Đồng ý", "Thông qua", "Ban hành"];
export const TEXT = {
	"Đồng ý": ["Đồng ý quy trình", "Quy trình chuyển sang hội đồng chuyên môn thẩm định.", { label: "Ý kiến (tùy chọn)", required: false }],
	"Thông qua": ["Thông qua quy trình", "Quy trình chuyển sang Chờ ban hành.", { label: "Kết luận thẩm định", required: true }],
	"Ban hành": ["Ban hành quy trình", "Quy trình có hiệu lực từ ngày đã nhập; bản đang hiệu lực (nếu có) bị thay thế.", null],
	"Từ chối": ["Từ chối quy trình", "Quy trình trả về người soạn ở trạng thái Nháp và phải duyệt lại từ trưởng khoa.", { label: "Lý do", required: true }],
	"Thu hồi": ["Thu hồi quy trình", "Quy trình hết hiệu lực; không dùng cho định mức mới.", { label: "Lý do", required: true }],
};

export function useApproval(onDone) {
	const confirm = ref(null);
	const reason = ref("");
	const decision = ref("");
	const effective = ref("");
	const busy = ref(false);
	const note = ref("");
	const dlgError = ref("");
	const valid = computed(() => {
		const c = confirm.value;
		if (!c) return false;
		if (c.action === "Ban hành") return !!decision.value.trim() && !!effective.value;
		return !c.field || !c.field.required || !!reason.value.trim();
	});
	async function open(card, action) {
		note.value = dlgError.value = "";
		reason.value = decision.value = effective.value = "";
		const [t, consequence, field] = TEXT[action];
		const warnings = [];
		if (CHECKED.includes(action)) {
			try {
				const chk = await call("normcore.api.procedure_workflow.get_submit_check", { procedure: card.name });
				if (chk.errors.length) {
					note.value = chk.errors.join("\n");
					return;
				}
				const w = chk.warnings;
				if (w.empty_sections.length) warnings.push(__("{0} phần văn bản còn trống: {1}", [w.empty_sections.length, w.empty_sections.map((x) => x.label).join(", ")]));
				if (w.steps_without_resources.length) warnings.push(__("{0} bước chưa có nguồn lực: {1}", [w.steps_without_resources.length, w.steps_without_resources.map((x) => x.step_id).join(", ")]));
			} catch (e) {
				note.value = e.message;
				return;
			}
		}
		confirm.value = { card, action, title: __(t), ok: __(action), consequence: __(consequence), field: field && { ...field, label: __(field.label) }, warnings };
	}
	async function submit() {
		const { card, action } = confirm.value;
		busy.value = true;
		dlgError.value = "";
		try {
			const extra = action === "Ban hành" ? { decision_no: decision.value, effective_date: effective.value } : {};
			await call("normcore.api.procedure_workflow.apply_action", { procedure: card.name, action, reason: reason.value.trim() || null, ...extra });
			confirm.value = null;
			toast(__("Đã {0}: {1} · {2}", [action.toLowerCase(), card.service_name || card.name, card.name]));
			if (onDone) await onDone(card, action);
		} catch (e) {
			dlgError.value = (e.messages && e.messages.join(" · ")) || e.message;
		} finally {
			busy.value = false;
		}
	}
	return { confirm, reason, decision, effective, busy, note, dlgError, valid, open, submit };
}

export const identityOf = (c) => ({ name: c.service_name, code: c.name, sub: [c.department_name, "v" + c.version_no].filter(Boolean).join(" · ") });
