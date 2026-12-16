// Normcore 1.2 (AMD-UX12-01): quy ước nút và chỉ dẫn cho các form chuẩn, gom theo 4 luồng chính của
// docs/ux-foundations.md. Mỗi form: một nút chính theo trạng thái, nút phụ vào menu ⋯, thanh chuỗi 4 bước và
// khối "Việc tiếp theo" khi bản ghi gắn với một dịch vụ. Chỉ là lớp giao diện; quyền do máy chủ kiểm.

// ---------- Luồng 1: từ yêu cầu đến quy trình ban hành ----------
frappe.ui.form.on("NC Clinical Procedure", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-007 (form): việc chính là mở trình soạn; ban hành là nút chính khi tới lượt Giám đốc
		normcore.ui.actions(frm.page, { primary: [__("Publish"), __("Open editor")], keep: [] });
		normcore.ui.hints(frm, {
			needs_review: __("Set automatically when a cited legal text is no longer in force."),
			doctor_request: __("Describe what the procedure should cover; AI uses it to prepare the draft."),
		});
		normcore.ui.chain(frm, frm.doc.technical_service, "procedure");
	},
});

// ---------- Luồng 2: từ quy trình đến giá thành ----------
frappe.ui.form.on("NC Norm Set", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-013 (form): mọi việc sửa dòng làm ở lưới; bản ghi đã khóa không còn nút Lưu
		if (["Đã khóa", "Đã thay thế"].includes(frm.doc.status)) frm.disable_save();
		normcore.ui.actions(frm.page, { primary: [__("Open norm grid")], keep: [__("Lock")] });
		normcore.ui.chain(frm, frm.doc.technical_service, "norm_set");
	},
});

frappe.ui.form.on("NC Costing Run", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-022: một nút chính theo trạng thái; các báo cáo và thao tác phụ nằm trong menu ⋯
		const status = frm.doc.status;
		const policy = {
			"Nháp": { primary: [__("Run costing")] },
			"Tính lỗi": { primary: [__("Run costing")] },
			// Đã tính: bảng đối soát là nút của khối "Việc tiếp theo"; đối soát vật chất (luồng 4) vẫn một lần bấm
			"Đã tính": {
				primary: [__("Open in price comparison")],
				keep: [__("Lock"), __("Material and volume reconciliation")],
			},
			"Đã khóa": { primary: [__("Open in price comparison")] },
		}[status] || { primary: [] };
		normcore.ui.actions(frm.page, policy);
		if (frm.doc.based_on_run) return; // kịch bản điều chỉnh: xử lý ở bàn so sánh giá
		const run = frm.doc.name;
		if (status === "Nháp" || status === "Tính lỗi") {
			normcore.ui.next(frm, { what: __("Check the inputs, then run costing") });
		} else if (status === "Đã tính") {
			normcore.ui.next(frm, {
				what: __("Review the reconciliation, explain the lines over the threshold, then lock the run"),
				label: __("Open reconciliation table"),
				run: () => {
					frappe.route_options = { costing_run: run };
					frappe.set_route("query-report", "NC Reconciliation");
				},
			});
		} else if (status === "Đã khóa") {
			const hash = frm.doc.snapshot_hash;
			normcore.ui.next(frm, {
				what: __("Compare the cost with the prices of other hospitals"),
				label: __("Open price comparison"),
				hint: hash ? __("Input snapshot code: {0}", [hash.slice(0, 12)]) : "",
				run: () => frappe.set_route("price-compare", { run }),
			});
		}
	},
});

frappe.ui.form.on("NC Service Cost", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-023: màn hình chỉ để đọc; công cụ phụ (độ nhạy, xuất PDF) nằm trong menu ⋯
		normcore.ui.actions(frm.page, { primary: [] });
		normcore.ui.chain(frm, frm.doc.technical_service, "cost");
	},
});

frappe.ui.form.on("NC Accounting Import", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-020: nút chính là "Chốt" của form; lần nhập đã chốt không còn nút Lưu
		if (frm.doc.status === "Đã chốt") frm.disable_save();
		normcore.ui.actions(frm.page, { primary: [] });
	},
});

frappe.ui.form.on("NC Time Study", {
	refresh(frm) {
		// SCR-DSK-015: việc chính là ghi và lưu phiếu; lối sang báo cáo nằm trong menu ⋯
		normcore.ui.actions(frm.page, { primary: [] });
	},
});

// ---------- Luồng 3: từ giá thành đến giá được duyệt ----------
frappe.ui.form.on("NC Price Proposal", {
	refresh(frm) {
		if (frm.is_new()) return;
		// SCR-DSK-027: một nút chính theo bước duyệt; "Từ chối" đứng cạnh; xuất và xem lui vào menu ⋯
		normcore.ui.actions(frm.page, {
			primary: [__("Record authority decision"), __("Approve"), __("Confirm"), __("Submit for review")],
			keep: [__("Reject proposal")],
			workflow: "secondary",
		});
		const what = {
			"Nháp": __("Check the proposed prices, then submit for review"),
			"Chờ khoa xác nhận": __("Waiting for the departments to confirm their prices"),
			"Chờ phê duyệt": __("Waiting for the director to approve"),
			"Đã duyệt nội bộ, chờ trình": __("Record the decision of the competent authority when it is issued"),
		}[frm.doc.workflow_state];
		if (what) normcore.ui.next(frm, { what });
	},
});

// ---------- Luồng 4: từ hệ thống xét nghiệm đến giá một kết quả ----------
frappe.ui.form.on("NC Test System", {
	refresh(frm) {
		// SCR-DSK-032: gợi ý dưới các trường tỷ lệ; ngừng dùng, kế hoạch chất lượng nằm trong menu ⋯
		normcore.ui.hints(frm, {
			volume_share_pct: __("Share of this service's results that run on this system. The systems of one service in one department add up to 100%."),
			est_rerun_rate: __("Used only when there is no actual rerun count. Keep the default if unsure."),
			est_wastage_rate: __("Used only when there is no actual wastage figure. Keep the default if unsure."),
			machine_minutes_per_case: __("Minutes the analyzer is busy for one case. Leave 0 if the equipment cost is split by number of results."),
		});
		if (frm.is_new()) return;
		normcore.ui.actions(frm.page, { primary: [] });
		// Thanh chuỗi của dịch vụ, nhưng bước Định mức chỉ lấy bộ đã khóa của chính hệ thống này
		const name = frm.doc.name;
		const show = (rows) => {
			if (frm.doc.name !== name) return;
			normcore.ui.chain(frm, frm.doc.technical_service, null, null, rows ? { norm_rows: rows } : null);
		};
		if (!frappe.model.can_read("NC Norm Set")) return show(null);
		frappe.db
			.get_list("NC Norm Set", {
				filters: { test_system: name, status: "Đã khóa" },
				fields: ["name", "locked_on"],
				order_by: "version_no desc",
				limit: 1,
			})
			.then((list) =>
				show(
					(list || []).map((d) => ({
						doctype: "NC Norm Set",
						name: d.name,
						state: "ok",
						status: "Đã khóa",
						indicator: "green",
						date: d.locked_on ? String(d.locked_on).slice(0, 10) : null,
					}))
				)
			)
			.catch(() => show(null));
	},
});

frappe.ui.form.on("NC QC Plan", {
	refresh(frm) {
		// SCR-DSK-033
		normcore.ui.hints(frm, {
			run_days_per_year: __("Days per year the system runs. Used when the volume data has no actual run days."),
		});
		if (!frm.is_new()) normcore.ui.actions(frm.page, { primary: [] });
	},
});
