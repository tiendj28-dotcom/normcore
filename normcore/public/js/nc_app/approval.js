// Hành động duyệt qua hộp xác nhận, dùng chung cho hàng chờ (TkApprove) và màn xem (ReviewView), NORM-115 T22.
import { computed, ref } from "vue";
import { call, getList } from "./api.js";
import { nameMap } from "./names.js";
import { ngay, ngayGio } from "./format.js";
import { toast, toastNext } from "./load.js";
import { recordOf, screenOf } from "./routes.js";
import { __ } from "./i18n.js";

const CHECKED = ["Đồng ý", "Thông qua", "Ban hành"];
export const TEXT = {
	"Đồng ý": ["Đồng ý quy trình", "Quy trình chuyển sang hội đồng chuyên môn thẩm định.", { label: "Ý kiến (tùy chọn)", required: false }],
	"Thông qua": ["Thông qua quy trình", "Quy trình chuyển sang Chờ ban hành.", { label: "Kết luận thẩm định", required: true }],
	"Ban hành": ["Ban hành quy trình", "Quy trình có hiệu lực từ ngày đã nhập; bản đang hiệu lực (nếu có) bị thay thế.", null],
	"Từ chối": ["Từ chối quy trình", "Quy trình trả về người soạn ở trạng thái Nháp và phải duyệt lại từ trưởng khoa.", { label: "Lý do", required: true }],
	"Thu hồi": ["Thu hồi quy trình", "Quy trình hết hiệu lực; không dùng cho định mức mới.", { label: "Lý do", required: true }],
};

// Ngày hôm nay theo giờ máy người dùng, dạng yyyy-mm-dd cho ô ngày.
export const homNay = () => {
	const d = new Date();
	return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0")].join("-");
};

// Nội dung có định dạng → chữ thuần, giữ xuống dòng (ASM-NORM115-11).
export function plainText(v) {
	if (!/<[a-z][\s\S]*>/i.test(v || "")) return v || "";
	const doc = new DOMParser().parseFromString(String(v).replace(/<br\s*\/?>|<\/p>|<\/div>|<\/li>|<\/tr>/gi, "\n"), "text/html");
	doc.querySelectorAll("script,style").forEach((n) => n.remove());
	return (doc.body.textContent || "").replace(/\n{3,}/g, "\n\n").trim();
}

// Ai ghi và đánh dấu được ý kiến thẩm định: đúng vai trò có quyền ghi NC Review Comment; máy chủ vẫn kiểm lại.
export function canReview() {
	const b = window.nc_boot.boot || {};
	return !!b.is_admin || ["NC Department Head", "NC Council Member", "NC Director"].some((r) => (b.roles || []).includes(r));
}

// Chỗ cần sửa mà một dòng kiểm tra nói tới: bước, dòng nguồn lực (dẫn về bước) hoặc phần văn bản.
export function placeOf(text, p) {
	const step = p.steps.find((s) => text.includes(s.step_id));
	if (step) return "buoc-" + step.step_id;
	const res = p.resources.find((r) => text.includes(r.resource_row_id));
	if (res) return "buoc-" + res.step_id;
	const sec = p.sections.find((s) => text.startsWith("Phần " + s.title + " còn ") || text.includes("(" + s.label + ")"));
	return sec ? "phan-" + sec.key : /bước|giai đoạn/i.test(text) ? "phan-steps" : "";
}
export function goPlace(id) {
	const el = document.getElementById(id);
	if (!el) return;
	el.scrollIntoView({ block: "center", behavior: "smooth" });
	const box = el.querySelector("textarea,button,a") || el;
	box.focus({ preventScroll: true });
}

// Người soạn ghi "Không có" cho phần không áp dụng (ASM-NORM115-29): không cần trích dẫn.
const notApplicable = (v) => /^không có\.?$/i.test(plainText(v).trim());
// Phần trống là lỗi chặn do máy chủ báo, không nằm ở đây.
const warningLines = (w) => [
	...(w.steps_without_resources.length ? [{ text: __("{0} bước chưa có nguồn lực: {1}", [w.steps_without_resources.length, w.steps_without_resources.map((x) => x.step_id).join(", ")]), place: "buoc-" + w.steps_without_resources[0].step_id }] : []),
];
// Kết quả kiểm trước khi gửi: lỗi (máy chủ quyết), cảnh báo, điều đã đạt; mỗi dòng kèm chỗ cần sửa.
export function checkOf(chk, p, review) {
	const warnings = warningLines(chk.warnings);
	const at = (c) => (c.target_step_id ? "buoc-" + c.target_step_id : "phan-" + ((p.sections.find((s) => s.label === c.target_section) || {}).key || ""));
	const titleOf = (label) => (p.sections.find((s) => s.label === label) || {}).title || label; // mẫu xét nghiệm có tên phần riêng (YC-29)
	const where = (c) => (c.target_step_id ? __("Bước {0}", [c.target_step_id]) : titleOf(c.target_section) || __("Chung"));
	const none = p.citations.filter((c) => c.relation === "Chưa có căn cứ");
	if (none.length) warnings.push({ text: __("{0} chỗ ghi Chưa có căn cứ: {1}", [none.length, [...new Set(none.map(where))].join(", ")]), place: at(none[0]) });
	const bare = [
		...p.sections.filter((s) => !["steps", "references"].includes(s.key) && plainText(s.value).trim() && !notApplicable(s.value) && !p.relations["section:" + s.label]).map((s) => ({ name: s.title, place: "phan-" + s.key })),
		...p.steps.filter((s) => !p.relations["step:" + s.step_id]).map((s) => ({ name: s.step_id, place: "buoc-" + s.step_id })),
	];
	if (bare.length) warnings.push({ text: __("Chưa có trích dẫn: {0}", [bare.map((x) => x.name).join(", ")]), place: bare[0].place });
	if (review && review.open_comments) warnings.push({ text: __("{0} ý kiến thẩm định chưa xử lý", [review.open_comments]), place: "y-kien" });
	const dev = p.citations.filter((c) => c.relation === "Khác biệt");
	const has = (v) => !!String(v || "").trim();
	const passed = [
		[!chk.warnings.empty_sections.length, __("Đủ 7 phần bắt buộc")],
		[p.steps.some((s) => s.phase === "Thực hiện"), __("Có bước ở giai đoạn Thực hiện")],
		[p.steps.length && p.steps.every((s) => has(s.description) && !/\[\s*cần điền\s*\]/i.test(s.description)), __("Mọi bước có mô tả")],
		[p.resources.length && p.resources.every((r) => r.quantity > 0 && has(r.uom)), __("Mọi nguồn lực có số lượng và đơn vị")],
		[dev.length && dev.every((c) => has(c.deviation_reason)), __("Mọi chỗ khác biệt có lý do")],
		[p.ai_log && ![...p.steps, ...p.resources].some((x) => x.ai_suggested), __("Đã xử lý hết đề xuất của AI")],
	].filter(([ok]) => ok).map(([, text]) => text);
	return { errors: chk.errors.map((text) => ({ text, place: placeOf(text, p) })), warnings, passed };
}

// Mục văn bản mở ở Thư viện khi có vai Văn bản, không thì ở màn Dữ liệu.
export const hasPersona = (key) => ((window.nc_boot.boot || {}).personas || []).some((x) => x.key === key);
export const sectionHref = (name) => (hasPersona("vb") ? "#vb.tv/muc:" + encodeURIComponent(name) : recordOf("NC Legal Section", name));

// Điều cần biết về quy trình ngoài nội dung: quyết định, thu hồi, cần rà soát, yêu cầu sửa đang mở, bản nguồn.
export async function loadFacts(p, r) {
	const out = [];
	const link = (label, href) => (href ? { label, href } : null);
	if (+p.needs_review) out.push({ tone: "w", title: __("Cần rà soát"), text: __("Văn bản làm căn cứ đã đổi hiệu lực."), links: [link(__("Mở danh sách rà soát"), hasPersona("tk") ? "#tk.rs" : "")] });
	const w = p.workflow_state === "Đã thu hồi" && r && r.last_withdraw;
	if (w) out.push({ tone: "e", title: __("Đã thu hồi"), text: [(await nameMap("User", "full_name", [w.by]))[w.by] || w.by, ngayGio(w.at), w.reason].filter(Boolean).join(" · "), links: [] });
	if (r && (r.decision_no || r.effective_date)) out.push({ tone: "", title: __("Quyết định ban hành"), text: [r.decision_no || "—", r.effective_date && __("hiệu lực từ {0}", [ngay(r.effective_date)])].filter(Boolean).join(" · "), links: [] });
	if (p.copied_from) out.push({ tone: "", title: __("Sao chép từ quy trình khác"), text: "", links: [link(p.copied_from, screenOf("NC Clinical Procedure", p.copied_from))] });
	// Vai không đọc được yêu cầu sửa thì không có dòng này.
	const asked = await getList("NC Procedure Change Request", { status: ["in", ["Mới", "Đã tiếp nhận"]], procedure: ["in", [p.name, p.previous_version].filter(Boolean)] }, ["name"]).catch(() => []);
	if (asked.length) out.push({ tone: "w", title: __("{0} yêu cầu sửa quy trình đang mở", [asked.length]), text: "", links: asked.slice(0, 5).map((x) => link(x.name, recordOf("NC Procedure Change Request", x.name))) });
	return out.map((f) => ({ ...f, links: f.links.filter(Boolean) }));
}

// Tạo bộ định mức từ quy trình đã ban hành, dùng ở màn quy trình và form dịch vụ (NORM-94 YC-01).
export function useNormStart() {
	const sources = ref([]);
	const pick = ref(null); // { procedure, department_name, version_no, systems, required, template }
	const system = ref("");
	const busy = ref(false);
	const error = ref("");
	async function run(fn) {
		busy.value = true;
		error.value = "";
		try {
			await fn();
		} catch (e) {
			error.value = e.message;
		} finally {
			busy.value = false;
		}
	}
	return {
		sources, pick, system, busy, error,
		load: async (service) => (sources.value = (window.nc_boot.boot || {}).read_only ? [] : await call("normcore.api.norm_sources.service_norm_sources", { service }).catch(() => [])),
		start: (src) =>
			run(async () => {
				const o = await call("normcore.api.norm.create_options", { procedure: src.procedure });
				system.value = o.test_systems.length === 1 ? o.test_systems[0].name : "";
				pick.value = { ...src, systems: o.test_systems, required: o.required, template: o.template };
			}),
		create: () =>
			run(async () => {
				const r = await call("normcore.api.norm.create_norm_set", { procedure: pick.value.procedure, test_system: system.value || null });
				toastNext(r.message || __("Đã tạo bộ định mức {0}", [r.name]));
				location.hash = recordOf("NC Norm Set", r.name);
			}),
	};
}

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
		let conclusion = null;
		if (CHECKED.includes(action)) {
			try {
				const [chk, rv] = await Promise.all(["get_submit_check", "get_review"].map((m) => call("normcore.api.procedure_workflow." + m, { procedure: card.name })));
				if (chk.errors.length) {
					note.value = chk.errors.join("\n");
					return;
				}
				warnings.push(...warningLines(chk.warnings).map((x) => x.text));
				const count = (rel) => rv.deviations.filter((d) => d.relation === rel).length;
				if (count("Khác biệt")) warnings.push(__("{0} chỗ khác với hướng dẫn", [count("Khác biệt")]));
				if (count("Chưa có căn cứ")) warnings.push(__("{0} chỗ chưa có căn cứ", [count("Chưa có căn cứ")]));
				if (rv.open_comments) warnings.push(__("{0} ý kiến thẩm định chưa xử lý", [rv.open_comments]));
				if (action === "Ban hành") {
					conclusion = rv.council_conclusion || null;
					decision.value = rv.decision_no || "";
					effective.value = rv.effective_date || homNay();
				}
			} catch (e) {
				note.value = e.message;
				return;
			}
		}
		confirm.value = { card, action, title: __(t), ok: __(action), consequence: __(consequence), field: field && { ...field, label: __(field.label) }, warnings, conclusion };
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
