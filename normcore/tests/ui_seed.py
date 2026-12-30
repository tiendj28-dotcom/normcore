"""Dữ liệu thử để kiểm giao diện /nc (NORM-114) trên site THỬ RIÊNG, không dùng cho test tự động.

Dùng: bench --site normcore-ui.test execute normcore.tests.ui_seed.run
Dựng bằng các fixture golden có sẵn (không chép số); chạy lại an toàn (bỏ qua nếu đã có dấu).
Chỉ chạy trên site có tên kết thúc ".test" để không lẫn vào staging/production.
"""

import frappe

from normcore.api import costing as costing_api
from normcore.api import price_proposal as pp_api
from normcore.benchmark import proposal as logic
from normcore.tests import costing_fixtures as cf
from normcore.tests.utils import ensure, fill_sections, make_base, make_procedure, make_user, to_state

PASSWORD = "NcUi#2026-thu"  # tài khoản thử trên site thử; không phải bí mật
ROLES = {
	"clinician": "NC Clinician",
	"head": "NC Department Head",
	"consultant": "NC Consultant",
	"council": "NC Council Member",
	"director": "NC Director",
	"finance": "NC Finance",
	"resource": "NC Resource Manager",
	"doccontrol": "NC Document Controller",
	"admin": "NC Admin",
	"auditor": "NC Auditor",
	"norole": None,
}
MARK = "ui-seed-done"


def _guard():
	"""Chỉ cho ghi dữ liệu thử trên site `.test` (tệp này đi theo app lên staging và production)."""
	if not frappe.local.site.endswith(".test"):
		raise RuntimeError("ui_seed chỉ chạy trên site có tên kết thúc .test")


def user_of(key):
	return f"ui.{key}@normcore.test"


def _users():
	for key, role in ROLES.items():
		email = user_of(key)
		make_user(email, *([role] if role else []))
		u = frappe.get_doc("User", email)
		u.new_password = PASSWORD
		u.flags.ignore_password_policy = True
		u.save(ignore_permissions=True)


def _scope_user(email, department):
	"""Gắn người dùng vào khoa nếu DocType/trường quản lý phạm vi tồn tại (thử, bỏ qua nếu khác)."""
	try:
		from normcore.core import permissions as scope

		fn = getattr(scope, "assign_department", None)
		if fn:
			fn(email, department)
	except Exception:
		frappe.log_error(title="ui_seed scope")


def _procedures(dept):
	"""Quy trình ở mọi trạng thái duyệt (đặt bằng to_state; chỉ để dựng dữ liệu)."""
	out = {}
	for i, state in enumerate(
		(
			"Nháp",
			"Chờ trưởng khoa duyệt",
			"Chờ hội đồng thẩm định",
			"Chờ ban hành",
			"Đã ban hành",
			"Đã thu hồi",
		)
	):
		svc = f"DV-UI-{i + 1}"
		make_base(svc, dept)
		p = fill_sections(make_procedure(svc, dept, minutes=10 + i))
		if state != "Nháp":
			kw = (
				{"decision_no": f"QĐ-UI-{i}", "effective_date": "2026-01-01"}
				if state == "Đã ban hành"
				else {}
			)
			to_state(p, state, **kw)
		out[state] = p.name
	return out


def _norm_sets(dept):
	from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set

	out = {}
	for svc, state in (("DV-UI-5", "Nháp"),):
		out[state] = make_norm_set(frappe.db.get_value("NC Clinical Procedure", {"technical_service": svc}))
	return out


def run():
	_guard()
	if frappe.db.exists("NC Price Category", "PC-GOLD") and frappe.db.exists("User", user_of("finance")):
		if frappe.db.get_global(MARK):
			print("Đã có dữ liệu thử; bỏ qua.")
			return
	# Máy này không chạy Redis queue của bench dev; in_test cho enqueue/notify chạy đồng bộ, không ra ngoài
	frappe.flags.in_test = True
	frappe.set_user("Administrator")
	_users()

	# 1. Dữ liệu vàng: 2 dịch vụ, bộ định mức "Đã khóa", loại giá, bộ tham số, phân bổ
	params, dept, locked_sets = cf.make_golden_world()
	imp = cf.make_golden_allocation(dept)
	frappe.db.commit()
	assign_departments()
	set_council_secretary()

	# 2. Lần tính: Nháp, Đã tính, Đã khóa
	run_draft = cf.make_golden_run(params, accounting_import=imp, title="UI - Lần tính Nháp")
	run_calc = cf.make_golden_run(params, accounting_import=imp, title="UI - Lần tính Đã tính")
	run_lock = cf.make_golden_run(params, accounting_import=imp, title="UI - Lần tính Đã khóa")
	fin = user_of("finance")
	frappe.set_user(fin)
	costing_api.start_costing(run_calc.name)
	costing_api.start_costing(run_lock.name)
	frappe.set_user("Administrator")
	name = frappe.db.get_value(
		"NC Reconciliation Line", {"costing_run": run_lock.name, "cost_category": "DRUG_SUPPLY"}
	)
	if name:
		frappe.db.set_value("NC Reconciliation Line", name, "explanation", "Nhập thuốc chưa xuất kho")
	frappe.set_user(fin)
	costing_api.lock_run(run_lock.name)
	frappe.set_user("Administrator")
	frappe.db.commit()

	# 3. Phương án giá: Nháp và "Chờ khoa xác nhận"
	frappe.set_user(fin)
	p1 = pp_api.create_proposal(run_lock.name, title="UI - Phương án Nháp")["name"]
	p2 = pp_api.create_proposal(run_lock.name, title="UI - Phương án Chờ khoa xác nhận")["name"]
	frappe.set_user("Administrator")
	try:
		frappe.db.set_value("NC Price Proposal", p2, "apply_from", "2027-01-01")
		frappe.set_user(fin)
		pp_api.apply_action(p2, logic.ACT_SUBMIT)
	except Exception as e:
		print("Không gửi duyệt được phương án 2:", str(e)[:200])
	finally:
		frappe.set_user("Administrator")
	frappe.db.commit()

	# 4. Quy trình mọi trạng thái; bộ định mức Nháp và "Đã xác nhận chuyên môn"
	procs = _procedures(dept)
	frappe.db.commit()
	try:
		ns = _norm_sets(dept)
		print("Bộ định mức Nháp:", ns)
	except Exception as e:
		print("Không dựng được bộ định mức Nháp:", str(e)[:200])
	frappe.db.commit()
	frappe.db.set_global(MARK, "1")
	frappe.db.commit()
	print("OK")
	print("Khoa:", dept, "| Quy trình:", procs)
	print("Lần tính:", run_draft.name, run_calc.name, run_lock.name)
	print("Phương án:", p1, p2)
	print("Bộ định mức Đã khóa:", [s.name for s in locked_sets])


def submit_proposal(name):
	"""Bổ sung cho site đã seed: đặt ngày áp dụng rồi gửi duyệt một phương án Nháp."""
	_guard()
	frappe.flags.in_test = True
	frappe.db.set_value("NC Price Proposal", name, "apply_from", "2027-01-01")
	frappe.set_user(user_of("finance"))
	try:
		print(pp_api.apply_action(name, logic.ACT_SUBMIT))
	finally:
		frappe.set_user("Administrator")
	frappe.db.commit()


def seed_time_studies():
	"""Bổ sung phiếu bấm giờ (NC Time Study) cho DV-UI-5 ở KHOA-TEST: 3 ca, mỗi ca một dòng theo bước của quy trình."""
	_guard()
	frappe.flags.in_test = True
	proc = frappe.db.get_value(
		"NC Clinical Procedure",
		{"technical_service": "DV-UI-5", "workflow_state": "Đã ban hành"},
	)
	if not proc:
		print("Chưa có quy trình Đã ban hành cho DV-UI-5; chạy run() trước.")
		return
	if frappe.db.exists("NC Time Study", {"technical_service": "DV-UI-5"}):
		print("Đã có phiếu bấm giờ; bỏ qua.")
		return
	step = frappe.get_doc("NC Clinical Procedure", proc).steps[0].step_id
	for day, minutes in (("2026-11-03", 9), ("2026-11-04", 11), ("2026-11-05", 10)):
		frappe.get_doc(
			{
				"doctype": "NC Time Study",
				"technical_service": "DV-UI-5",
				"department": "KHOA-TEST",
				"observed_on": day,
				"observer": user_of("consultant"),
				"lines": [{"step_id": step, "job_title": "DD", "headcount": 1, "labor_minutes": minutes}],
			}
		).insert(ignore_permissions=True)
	frappe.db.commit()
	print(frappe.db.get_all("NC Time Study", pluck="name"))


def assign_departments(department="KHOA-TEST"):
	"""Gán khoa cho head, clinician, consultant (User Permission). Phải chạy SAU khi khoa đã tồn tại."""
	_guard()
	from normcore.core import permissions as scope

	frappe.set_user("Administrator")
	for key in ("head", "clinician", "consultant"):
		print(key, scope.assign_department(user_of(key), department))
	frappe.db.commit()


def seed_norm_sets(prefix="DV-UI-N", n=2):
	"""Thêm n dịch vụ có quy trình Đã ban hành và bộ định mức Nháp mới (dùng lại khi bộ cũ đã bị khóa).
	Mỗi lần gọi tạo thêm bộ mới với mã dịch vụ kế tiếp; trả danh sách tên bộ định mức."""
	_guard()
	from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
	from normcore.tests.utils import publish_procedure

	frappe.flags.in_test = True
	frappe.set_user("Administrator")
	start = frappe.db.count("NC Technical Service", {"service_code": ["like", f"{prefix}%"]})
	out = []
	for i in range(start + 1, start + n + 1):
		svc = f"{prefix}{i}"
		make_base(svc, "KHOA-TEST")
		proc = fill_sections(make_procedure(svc, "KHOA-TEST", minutes=10))
		publish_procedure(proc, f"QĐ-N{i}", "2026-01-01")
		out.append(make_norm_set(proc.name))
	frappe.db.commit()
	print(out)
	return out


def seed_below_cost_proposal(run="TG-2026-003", price=280000, apply_from="2027-01-01"):
	"""Phương án Nháp có dòng DV-TEST-A giá đề xuất `price` < giá thành 287.745 (theo TC-PRICE-03).
	Đã có ngày áp dụng `apply_from` (mỗi ngày chỉ phê duyệt được một phương án cho cùng dịch vụ, nên đổi ngày khi cần phương án mới) và căn cứ điều chỉnh, sẵn để Gửi duyệt rồi Phê duyệt (phải tick riêng dòng dưới giá thành)."""
	_guard()
	frappe.flags.in_test = True
	frappe.set_user(user_of("finance"))
	try:
		name = pp_api.create_proposal(
			run, title="UI - Phương án có dòng dưới giá thành", apply_from=apply_from
		)["name"]
		doc = frappe.get_doc("NC Price Proposal", name)
		row = next(i for i in doc.items if i.technical_service == "DV-TEST-A")
		row.proposed_price = price
		row.adjustment_basis = "Giá cạnh tranh theo vùng"
		doc.flags.proposal_action = "Sửa"
		doc.save()
		doc.reload()
		print(
			name,
			doc.workflow_state,
			[(i.technical_service, i.proposed_price, i.full_cost, i.below_cost) for i in doc.items],
		)
	finally:
		frappe.set_user("Administrator")
	frappe.db.commit()
	return name


def set_council_secretary():
	"""Đặt ui.council làm thư ký hội đồng (NC Settings.council_secretary): chỉ thư ký được Thông qua/Từ chối ở cấp hội đồng."""
	_guard()
	frappe.set_user("Administrator")
	frappe.db.set_single_value("NC Settings", "council_secretary", user_of("council"))
	frappe.db.commit()
	print("council_secretary =", frappe.db.get_single_value("NC Settings", "council_secretary"))


def seed_qc_plan():
	"""Dữ liệu cận lâm sàng cho xn.cl: dịch vụ GLU (khoa HS-CLS), hai hệ thống xét nghiệm.
	GLU-A (EQ_A) CÓ kế hoạch chất lượng (nội kiểm và chuẩn máy); GLU-B (EQ_B) CHƯA CÓ, để thấy cảnh báo thiếu nội kiểm."""
	_guard()
	from normcore.tests.utils import make_cls_data, make_qc_items, make_qc_plan, make_test_system

	frappe.flags.in_test = True
	frappe.set_user("Administrator")
	service, dept, _ = make_cls_data()
	make_qc_items()
	if not frappe.db.exists("NC Test System", "GLU-A"):
		make_test_system("GLU-A", service, dept, "EQ_A", 60)
	if not frappe.db.exists("NC Test System", "GLU-B"):
		make_test_system("GLU-B", service, dept, "EQ_B", 40)
	if not frappe.db.exists("NC QC Plan", {"test_system": "GLU-A"}):
		make_qc_plan("GLU-A")
	frappe.db.commit()
	print(
		service,
		dept,
		frappe.get_all("NC Test System", pluck="name"),
		frappe.get_all("NC QC Plan", pluck="name"),
	)
