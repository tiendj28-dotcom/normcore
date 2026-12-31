"""Khoa K10 của `docs/golden/golden_allowance.py` dựng trên site (FEAT-040). Không chép số."""

import frappe

from normcore.api import accounting as accounting_api
from normcore.costing import accounting, allowance
from normcore.tests import accounting_fixtures as af
from normcore.tests import costing_fixtures as cf
from normcore.tests.golden import allowance_fixture as fx
from normcore.tests.utils import ensure, make_procedure, publish_procedure

ga = fx.ga
RATE_SET, RUN, COST = "NC Allowance Rate Set", "NC Costing Run", "NC Service Cost"
HEADER = [*af.HEADER, "Khoản nhân công", "Nguồn kinh phí"]
OWN_FUND, STATE_FUND = accounting.FUNDING_SOURCES
CLASS_I = allowance.FACILITY_CLASSES[0]


def set_group(group, facility=CLASS_I, reason=None):
	doc = frappe.get_doc("NC Settings")
	doc.update(
		{
			"autonomy_group": group,
			"facility_class": facility,
			"autonomy_doc_no": "QĐ-PL-01",
			"autonomy_doc_date": "2026-01-02",
			"autonomy_change_reason": reason or f"Thử {group} {facility} {frappe.generate_hash(length=6)}",
		}
	)
	doc.save(ignore_permissions=True)
	return doc


def clear_group():
	"""Site chưa khai nhóm tự chủ (dựng dữ liệu; người dùng không xóa được nhóm đã khai)."""
	for f in (
		"autonomy_group",
		"facility_class",
		"autonomy_doc_no",
		"autonomy_doc_date",
		"autonomy_change_reason",
	):
		frappe.db.set_single_value("NC Settings", f, None)
	frappe.clear_document_cache("NC Settings", "NC Settings")


def rate_set(surgery=None, oncall=None, start="2026-07-15", **kw):
	"""Bộ mức của đơn vị; `surgery` = {(loại, vai trò): mức}."""
	return frappe.get_doc(
		{
			"doctype": RATE_SET,
			"title": "Quy chế chi tiêu nội bộ 2026",
			"source": allowance.HOSPITAL,
			"doc_no": "QCCT-2026",
			"doc_date": "2026-07-01",
			"attachment": "/private/files/quy-che.pdf",
			"effective_from": start,
			"surgery_rates": [
				{"allowance_class": c, "role": r, "amount": float(v)} for (c, r), v in (surgery or {}).items()
			],
			"oncall_rates": [{"facility_class": k, "amount": v} for k, v in (oncall or {}).items()],
			**kw,
		}
	)


def make_locked_set(service, per_case=True):
	proc = make_procedure(service, fx.DEPT)
	publish_procedure(proc, "QĐ-PC", "2026-01-01")
	common = {"component": "LABOR", "basis": "Quy trình", "service_level": 1, "procedure_resource_row": "x"}
	lines = [
		{
			**common,
			"line_id": lid,
			"resource_doctype": "NC Job Title",
			"resource": job,
			"hospital_qty": float(minutes),
			"headcount": people,
			"uom": "phút",
		}
		for lid, job, minutes, people in ga.TIME[service]
	]
	if per_case:
		lines += [
			{
				**common,
				"line_id": lid,
				"labor_basis": allowance.PER_CASE,
				"allowance_role": role,
				"resource_doctype": "NC Job Title",
				"hospital_qty": float(people),
				"authority_qty": float(limit or 0),
				"uom": "người",
			}
			for lid, role, people, limit in ga.PER_CASE.get(service, ())
		]
	ns = frappe.get_doc(
		{
			"doctype": "NC Norm Set",
			"technical_service": service,
			"department": fx.DEPT,
			"procedure": proc.name,
			"version_no": 1,
			"status": "Đã khóa",
			"lines": lines,
		}
	)
	ns.flags.allow_lock = True
	return ns.insert(ignore_permissions=True)


def make_world(per_case=True):
	"""Khoa K10, bốn dịch vụ, bộ định mức đã khóa, sản lượng, tiêu chí và quy tắc phân bổ; trả bộ tham số."""
	for code, kind in ((fx.CENTER, "Lâm sàng"), ("K99", "Lâm sàng"), (fx.SUPPORT, "Hỗ trợ")):
		ensure(
			"NC Cost Center", "cost_center_code", code, cost_center_name=f"Trung tâm {code}", center_type=kind
		)
	ensure(
		"NC Department",
		"department_code",
		fx.DEPT,
		department_name="Khoa Ngoại thử",
		department_type="Lâm sàng",
		cost_center=fx.CENTER,
	)
	frappe.db.set_value("NC Department", fx.DEPT, "cost_center", fx.CENTER)
	cf.make_price_category()
	params = cf.make_golden_params()
	for center, people in (("K10", 40), ("K99", 60)):
		frappe.get_doc(
			{
				"doctype": "NC Cost Center Driver",
				"fiscal_year": 2026,
				"cost_center": center,
				"headcount": people,
			}
		).insert(ignore_permissions=True)
	for level, driver, center in (("Cấp 1", "HEADCOUNT", fx.SUPPORT), ("Cấp 2", "LABOR_MIN", None)):
		if frappe.db.exists(
			"NC Allocation Rule", {"level": level, "cost_category": "LABOR", "driver": driver}
		):
			continue
		frappe.get_doc(
			{
				"doctype": "NC Allocation Rule",
				"rule_name": f"PC-{level}",
				"level": level,
				"cost_category": "LABOR",
				"driver": driver,
				"cost_center": center,
			}
		).insert(ignore_permissions=True)
	for service in ga.SERVICES:
		doc = ensure("NC Technical Service", "service_code", service, service_name=f"Dịch vụ {service}")
		doc.db_set("allowance_class", ga.ALLOWANCE_CLASS.get(service, allowance.NONE))
		frappe.get_doc(
			{
				"doctype": "NC Service Volume",
				"fiscal_year": 2026,
				"technical_service": service,
				"department": fx.DEPT,
				"scenario": "Thực tế 12 tháng",
				"volume": float(ga.VOLUME[service]),
			}
		).insert(ignore_permissions=True)
		make_locked_set(service, per_case)
	return params


def accounting_rows(group, split=True):
	"""Dòng tệp kế toán sáu cột: lương, trực (hai nguồn), chống dịch, phẫu thuật thủ thuật (hai nguồn)."""
	salary, surgery, oncall, epidemic = accounting.LABOR_ITEMS
	rows = [["61111", "Tiền lương", c, float(v), salary, OWN_FUND] for c, v in ga.ACC_LABOR.items()]
	if not split:
		return rows
	rows += [["61111", "Phụ cấp trực", c, float(v), oncall, OWN_FUND] for c, v in ga.ACC_ONCALL.items()]
	rows.append(["61111", "Phụ cấp trực", fx.CENTER, 33000000, oncall, STATE_FUND])
	rows.append(["61111", "Phụ cấp chống dịch", fx.CENTER, 44000000, epidemic, OWN_FUND])
	total, state = (
		float(ga.ACC_SURGERY_TOTAL[group]),
		float(ga.ACC_SURGERY_TOTAL[group] * ga.STATE_PCT[group]),
	)
	for amount, fund in ((total - state, OWN_FUND), (state, STATE_FUND)):
		if amount:
			rows.append(["61111", "Phụ cấp phẫu thuật, thủ thuật", fx.CENTER, amount, surgery, fund])
	return rows


def make_accounting(group, split=True):
	af.ensure_default_mapping()
	doc = af.make_import(content=af.make_xlsx(accounting_rows(group, split), HEADER))
	accounting_api.finalize(doc.name)
	return doc.name


def make_run(params, import_name, **kw):
	return frappe.get_doc(
		{
			"doctype": RUN,
			"title": "Lần tính phụ cấp",
			"fiscal_year": 2026,
			"costing_date": ga.COSTING_DATE.isoformat(),
			"parameter_set": params.name,
			"accounting_import": import_name,
			"price_category": "PC-GOLD",
			**kw,
		}
	).insert(ignore_permissions=True)


def make_scenario(params, name, **kw):
	"""Dựng cấu hình của một kịch bản mục 11 rồi chạy; trả lần tính "Đã tính"."""
	number, own, receivers = fx.SCENARIOS[name]
	frappe.db.delete(RATE_SET, {"source": allowance.HOSPITAL})  # dựng dữ liệu: bộ mức của kịch bản trước
	if own:
		set_group("Nhóm 2")  # mức vượt Nghị định chỉ lưu được khi thuộc Nhóm 1, 2
		rate_set(ga.HOSPITAL_SET["surgery"]).insert(ignore_permissions=True)
	set_group(fx.GROUP[number])
	for service in ga.SERVICES:
		doc = frappe.get_doc("NC Technical Service", service)
		if not any(d.department == fx.DEPT for d in doc.departments):
			doc.append("departments", {"department": fx.DEPT})
		for d in doc.departments:
			d.receives_oncall = int(service in receivers)
		doc.save(ignore_permissions=True)
	run = make_run(params, make_accounting(number), **kw)
	run.run_costing()
	return run.reload()


def cost_of(run, service):
	return frappe.get_doc(COST, {"costing_run": run.name, "technical_service": service})
