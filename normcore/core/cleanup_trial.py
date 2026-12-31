"""Dọn dữ liệu thử theo mục 6 của phiếu cập nhật v1 (NORM-117). Chỉ chạy tay trên máy chủ, không có API.

1. `bench --site <site> execute normcore.core.cleanup_trial.show`: liệt kê, **không ghi gì**, in mã xác nhận.
2. `bench --site <site> backup`
3. `bench --site <site> execute normcore.core.cleanup_trial.run --kwargs "{'confirm': '<mã>'}"`

Lệnh xóa từ chối khi danh sách đã khác lúc xem hoặc chưa có bản sao lưu mới. Mỗi bản ghi xóa để lại một sự kiện
"Xóa" trong Nhật ký. Bản ghi đang được dữ liệu ngoài danh sách dùng thì giữ lại và nêu ra để hỏi.
"""

import hashlib
import re
import time
from pathlib import Path

import frappe
from frappe import _
from frappe.utils import get_site_path

# "THU-…", "THU 1"; không khớp "THUOC-01", "Thuốc", "Thủ thuật"
TEST = re.compile(r"^(THU|Smoke)(?![^\W\d_])")
KEEP = re.compile(r"^(GV(?![^\W\d_])|AB-)")
NAMED = {
	"NC Costing Run": [f"TG-2026-{i:03d}" for i in (*range(1, 6), *range(26, 40))],
	"NC Accounting Import": [f"KT-2026-{i:02d}" for i in range(4, 9)],
	"NC Costing Parameter Set": [f"PS-2026-{i:02d}" for i in (1, 2, 3, 4, 5, 9)],
	"NC Allowance Rate Set": ["MPC-2026-03"],
	"NC Price Proposal": ["PAG-2026-126"],
	"NC Legal Document": ["LD-00013", "LD-00014"],
}
KEEP_NAMED = {"NC Legal Document": ["LD-00012"]}
# Bản ghi thuộc hẳn về bản ghi mà trường này trỏ tới: xóa bản ghi kia thì xóa theo
OWNED = {
	"NC Clinical Procedure": ("technical_service", "department"),
	"NC Norm Set": ("technical_service", "department", "procedure", "test_system"),
	"NC Time Study": ("technical_service", "department", "procedure"),
	"NC Procedure Change Request": ("procedure",),
	"NC Service Volume": ("technical_service", "department"),
	"NC Service Cost": ("costing_run",),
	"NC Reconciliation Line": ("costing_run",),
	"NC Adjustment Suggestion": ("service_cost",),
	"NC Price Proposal": ("costing_run",),
	"NC Costing Run": ("based_on_run",),
	"NC Benchmark Price": ("technical_service", "facility"),
	"NC Item Price": ("item",),
	"NC Stock Issue Actual": ("item", "department"),
	"NC Equipment Compliance": ("equipment",),
	"NC Equipment Usage": ("equipment",),
	"NC Test System": ("technical_service",),
	"NC Test System Volume": ("test_system", "technical_service"),
	"NC QC Plan": ("test_system",),
	"NC AI Norm Suggestion": ("norm_set", "test_system"),
	"NC Legal Section": ("legal_document",),
	"NC Cost Center Driver": ("cost_center",),
	"NC Allocation Rule": ("cost_center",),
}
LOGS = {"NC Audit Event", "NC AI Log", "NC Review Comment"}  # nhật ký: giữ, không tính là đang dùng
DETACH = {"NC Section Service Map"}  # dòng ánh xạ mục văn bản sang dịch vụ thử: bỏ dòng, giữ văn bản
TEST_HEAD = ("K01", "thu-qa-head@example.com")
BACKUP_MAX_AGE = 2 * 3600


def split(records, edges, seeds, protected, scopes=None):
	"""Chia thành (xóa, giữ). `records`: tập khóa; `edges`: [(nguồn, trường, đích)]; `protected`: khóa không được xóa;
	`scopes`: {lần tính: dịch vụ nó tính}, lần tính chỉ gồm dịch vụ thử cũng là dữ liệu thử.

	Trả `(set, {khóa: lý do})`. Bản ghi giữ lại kéo theo mọi bản ghi thử mà nó đang dùng và mọi phần thuộc về nó."""
	seeds, protected = seeds & records, set(protected)
	kept = {k: None for k in seeds & protected}
	grown = True
	while grown:  # bản ghi do dịch vụ, khoa GV hoặc AB sở hữu cũng là dữ liệu GV, AB
		more = {s for s, f, t in edges if t in protected and f in OWNED.get(s[0], ())} - protected - seeds
		protected |= more
		grown = bool(more)
	doomed = seeds - protected
	grown = True
	while grown:
		more = {s for s, f, t in edges if t in doomed and f in OWNED.get(s[0], ())}
		more |= {run for run, services in (scopes or {}).items() if services and services <= doomed}
		more -= doomed | protected
		doomed |= more
		grown = bool(more)
	grown = True
	while grown:
		grown = False
		for s, f, t in edges:
			if t in doomed and s not in doomed:
				lost, by = t, s
			elif (
				s in doomed and t in kept and f in OWNED.get(s[0], ())
			):  # phần thuộc bản ghi giữ lại cũng giữ
				lost, by = s, t
			else:
				continue
			doomed.discard(lost)
			kept[lost] = by
			grown = True
	return doomed, kept


def _load():
	"""Mọi bản ghi NC, liên kết giữa chúng (kể cả qua bảng con) và các dòng ánh xạ sẽ bỏ."""
	records, titles, edges, maps = set(), {}, [], []
	doctypes = {
		d.name: d.istable
		for d in frappe.get_all("DocType", {"name": ["like", "NC %"], "issingle": 0}, ["name", "istable"])
	}
	for dt, child in doctypes.items():
		if dt in LOGS:
			continue
		meta = frappe.get_meta(dt)
		links = [f for f in meta.fields if f.fieldtype == "Link" and f.options in doctypes]
		links += [f for f in meta.fields if f.fieldtype == "Dynamic Link"]
		text = [f for f in dict.fromkeys((meta.title_field, "doc_number")) if f and meta.has_field(f)]
		cols = {"name", *text, *(f.fieldname for f in links)}
		cols |= {f.options for f in links if f.fieldtype == "Dynamic Link"}
		cols |= {"parent", "parenttype"} if child else set()
		for r in frappe.get_all(dt, fields=sorted(cols), limit_page_length=0):
			src = (r.parenttype, r.parent) if child else (dt, r.name)
			if not child:
				records.add(src)
				titles[src] = [str(r[f]) for f in text if r[f]]
			for f in links:
				target = (f.options if f.fieldtype == "Link" else r[f.options], r[f.fieldname])
				if not target[1] or target == src:
					continue
				if dt in DETACH:
					maps.append((dt, r.name, target, src))
				else:
					edges.append((src, "" if child else f.fieldname, target))
	return records, titles, edges, maps


def _scopes() -> dict:
	"""Dịch vụ của từng lần tính: theo phạm vi đã khai, không khai thì theo kết quả đã tính."""
	declared, costed = {}, {}
	for r in frappe.get_all("NC Costing Run Service", fields=["parent", "technical_service"]):
		declared.setdefault(r.parent, set()).add(("NC Technical Service", r.technical_service))
	for r in frappe.get_all("NC Service Cost", fields=["costing_run", "technical_service"]):
		costed.setdefault(r.costing_run, set()).add(("NC Technical Service", r.technical_service))
	return {("NC Costing Run", k): v for k, v in {**costed, **declared}.items()}


def plan() -> dict:
	records, titles, edges, maps = _load()
	match = lambda rx: {k for k in records if any(rx.match(x) for x in (k[1], *titles[k]))}  # noqa: E731
	named = lambda groups: {(dt, n) for dt, names in groups.items() for n in names}  # noqa: E731
	system = {
		("NC Allowance Rate Set", n)
		for n in frappe.get_all("NC Allowance Rate Set", {"is_system": 1}, pluck="name")
	}
	doomed, kept = split(
		records, edges, match(TEST) | named(NAMED), match(KEEP) | named(KEEP_NAMED) | system, _scopes()
	)
	perms = [
		(p.name, p.user, p.allow, p.for_value)
		for p in frappe.get_all("User Permission", fields=["name", "user", "allow", "for_value"])
		if (p.allow, p.for_value) in doomed
	]
	code, user = TEST_HEAD
	settings = frappe.get_single("NC Settings")
	out = {
		"delete": sorted(doomed),
		"keep": sorted((k, by) for k, by in kept.items()),
		"titles": {k: (titles[k] or [""])[0] for k in doomed | set(kept)},
		"unmap": sorted(
			(row, src[1], t[1]) for _dt, row, t, src in maps if t in doomed and src not in doomed
		),
		"user_permissions": sorted(perms),
		"clear_head": frappe.db.get_value("NC Department", code, "head_user") == user,
		"clear_autonomy": settings.autonomy_group == "Nhóm 3",
		"autonomy": [settings.autonomy_group, settings.autonomy_doc_no],
	}
	key = [
		out[k] for k in ("delete", "unmap", "user_permissions", "clear_head", "clear_autonomy", "autonomy")
	]
	out["code"] = hashlib.sha256(repr(key).encode()).hexdigest()[:12]
	return out


def show() -> None:
	"""In danh sách sẽ xóa và danh sách giữ lại để hỏi. Không ghi gì."""
	p = plan()
	last = None
	print(f"SẼ XÓA {len(p['delete'])} BẢN GHI")
	for k in p["delete"]:
		if k[0] != last:
			last = k[0]
			print(f"\n{_(last)} [{last}]: {sum(x[0] == last for x in p['delete'])}")
		print(f"  {k[1]}  {p['titles'][k]}")
	print(f"\nGIỮ LẠI ĐỂ HỎI: {len(p['keep'])}")
	for k, by in p["keep"]:
		print(
			f"  {k[0]} {k[1]}: " + (f"liên quan {by[0]} {by[1]} còn giữ" if by else "thuộc dữ liệu phải giữ")
		)
	print(f"\nBỎ {len(p['unmap'])} DÒNG ÁNH XẠ mục văn bản sang dịch vụ thử (giữ văn bản)")
	print(f"BỎ {len(p['user_permissions'])} PHÂN QUYỀN KHOA trỏ tới bản ghi bị xóa (giữ tài khoản)")
	for _name, user, _allow, value in p["user_permissions"]:
		print(f"  {user}: {value}")
	print(f"XÓA TRƯỞNG KHOA THỬ của Khoa {TEST_HEAD[0]}: {'có' if p['clear_head'] else 'không cần'}")
	print(
		f"XÓA TRỐNG Phân loại đơn vị (đang là {p['autonomy'][0] or 'trống'}, số văn bản {p['autonomy'][1] or '—'}): "
		+ ("có" if p["clear_autonomy"] else "không, vì không phải Nhóm 3 như phiếu ghi")
	)
	print(f"\nMÃ XÁC NHẬN: {p['code']}")


def _backup_age() -> float | None:
	files = [f for f in Path(get_site_path("private", "backups")).glob("*database*.sql*") if f.stat().st_size]
	return time.time() - max(f.stat().st_mtime for f in files) if files else None


def run(confirm: str | None = None) -> None:
	"""Xóa đúng danh sách đã xem ở `show`. Lỗi giữa chừng thì hoàn tác hết."""
	p = plan()
	if not confirm or confirm != p["code"]:
		frappe.throw(_("Mã xác nhận không khớp danh sách hiện tại. Chạy lại lệnh xem rồi dùng mã mới."))
	age = _backup_age()
	if age is None or age > BACKUP_MAX_AGE:
		frappe.throw(_("Chưa có bản sao lưu cơ sở dữ liệu trong 2 giờ qua. Chạy bench backup trước."))
	try:
		_delete(p)
	except Exception:
		frappe.db.rollback()
		raise
	frappe.db.commit()
	frappe.clear_cache()
	print(f"Đã xóa {len(p['delete'])} bản ghi, giữ lại {len(p['keep'])} để hỏi.")


def _delete(p) -> None:
	for row, _section, _service in p["unmap"]:
		frappe.db.delete("NC Section Service Map", {"name": row})
	for name, *_rest in p["user_permissions"]:
		frappe.delete_doc("User Permission", name, ignore_permissions=True, force=True)
	for dt, name in p["delete"]:
		# Bản ghi đã khóa, đã ban hành bị chặn xóa ở on_trash; liên kết đã kiểm ở `split`
		frappe.delete_doc(dt, name, force=True, ignore_permissions=True, ignore_on_trash=True)
		frappe.db.delete("Notification Log", {"document_type": dt, "document_name": name})
	if p["clear_head"]:
		frappe.db.set_value("NC Department", TEST_HEAD[0], "head_user", None)
	if p["clear_autonomy"]:
		doc = frappe.get_single("NC Settings")
		doc.autonomy_group = None
		doc.autonomy_change_reason = _("Dọn dữ liệu thử theo mục 6 của phiếu cập nhật v1")
		doc.save(ignore_permissions=True)
