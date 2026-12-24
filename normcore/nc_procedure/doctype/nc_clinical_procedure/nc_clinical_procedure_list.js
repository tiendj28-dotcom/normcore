// SCR-DSK-007: danh sách chuẩn của Desk, thêm chỉ báo trạng thái (màu theo design.md mục 3).
// Bấm dòng mở trình soạn (AMD-QTKT-UI-01); form gốc vào từ mục "Xem lịch sử thay đổi" của trình soạn.
const NC_STATE_COLOR = {
	"Nháp": "gray",
	"Chờ trưởng khoa duyệt": "orange",
	"Chờ hội đồng thẩm định": "orange",
	"Chờ ban hành": "orange",
	"Đã ban hành": "green",
	"Đã thay thế": "darkgrey",
	"Đã thu hồi": "red",
};
frappe.listview_settings["NC Clinical Procedure"] = {
	add_fields: ["workflow_state", "needs_review"],
	get_form_link: (doc) => frappe.router.make_url(["procedure-editor", doc.name]),
	get_indicator(doc) {
		const state = doc.workflow_state || "Nháp";
		if (doc.needs_review && state === "Đã ban hành") return ["Cần rà soát", "yellow", "needs_review,=,1"];
		return [__(state), NC_STATE_COLOR[state] || "gray", `workflow_state,=,${state}`];
	},
};
