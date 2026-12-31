"""Dựng đầu vào của bộ máy từ `docs/golden/golden_allowance.py` (FEAT-040). Không chép số."""

import sys
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "docs" / "golden"))
import golden_allowance as ga
import golden_engine as g

from normcore.costing import allocation, allowance, engine, reconcile
from normcore.costing.allocation_rules import LEVEL1, LEVEL2

DEPT, CENTER, SUPPORT = "K10", "K10", "HC"
FACILITY = dict(zip(("DB_I", "II", "CON_LAI"), allowance.FACILITY_CLASSES, strict=True))
GROUP = {n: f"Nhóm {n}" for n in ga.GROUPS}
SCENARIOS = {  # tên -> (nhóm, có mức đơn vị, dịch vụ nhận quỹ trực)
	"A": (1, False, ()),
	"B": (2, True, ()),
	"C": (3, True, ()),
	"D": (4, False, ()),
	"E": (3, True, ("DV-NG-1",)),
}


def rate_set(raw, source):
	oncall = raw["oncall"] or {}
	if not isinstance(oncall, dict):
		oncall = {ga.FACILITY: oncall}
	return allowance.RateSet(
		raw["code"],
		source,
		raw["start"],
		raw["end"],
		raw.get("cap", False),
		dict(raw["surgery"]),
		{FACILITY[k]: v for k, v in oncall.items()},
		raw.get("meal"),
		raw["code"],
	)


STATE_SETS = tuple(rate_set(s, allowance.STATE) for s in ga.STATE_SETS)
OWN = rate_set(ga.HOSPITAL_SET, allowance.HOSPITAL)


def sets(own):
	return (*STATE_SETS, OWN) if own else STATE_SETS


def golden_run(name, **kw):
	group, own, receivers = SCENARIOS[name]
	return ga.run(group, ga.HOSPITAL_SET if own else None, oncall_receivers=receivers or None, **kw)


def service_input(service, group, own, per_case=True):
	lines, rates = [], {}
	for lid, job, minutes, people in ga.TIME[service]:
		lines.append(engine.NormLine(lid, "", "LABOR", job, job, minutes, None, people))
		rates[lid] = engine.LineRate(g.job_rate(job)[1], "BTS")
	for lid, role, people, limit in ga.PER_CASE.get(service, ()) if per_case else ():
		cls = ga.ALLOWANCE_CLASS[service]
		got = allowance.applied(ga.COSTING_DATE, GROUP[group], cls, role, sets(own))
		lines.append(
			engine.NormLine(
				lid,
				"",
				"LABOR",
				"",
				role,
				people,
				limit,
				labor_basis=allowance.PER_CASE,
				allowance_role=role,
			)
		)
		rates[lid] = engine.LineRate(
			got.rate,
			got.rate_set.label,
			allowance_class=cls,
			state_rate=got.state_rate,
			rate_set=got.rate_set.name,
			state_pct=ga.STATE_PCT[group],
			average_rate=allowance.average_rate(2026, GROUP[group], cls, role, sets(own)),
		)
	return engine.ServiceInput(service, DEPT, "BDM", tuple(lines), rates, ga.VOLUME[service])


def params():
	p = g.PARAM
	return engine.PricingParams("ON_COST", p["accumulation_rate"], D(0), p["rounding_unit"], True)


def allocation_input(group, own, receivers=(), whole_hospital=True, factor=None):
	accounting = {(c, "LABOR"): v for c, v in ga.ACC_LABOR.items()}
	accounting |= {(c, "LABOR_ONCALL"): v for c, v in ga.ACC_ONCALL.items()}
	accounting[(CENTER, "LABOR_SURGERY")] = ga.ACC_SURGERY_TOTAL[group]
	return allocation.AllocationInput(
		accounting,
		{CENTER: "Lâm sàng", "K99": "Lâm sàng", SUPPORT: "Hỗ trợ"},
		{CENTER: {"HEADCOUNT": 40}, "K99": {"HEADCOUNT": 60}},
		(
			allocation.Rule("R1", LEVEL1, "LABOR", "HEADCOUNT"),
			allocation.Rule("R2", LEVEL2, "LABOR", "LABOR_MIN"),
		),
		True,
		factor
		if factor is not None
		else allowance.oncall_factor(2026, ga.COSTING_DATE, GROUP[group], FACILITY[ga.FACILITY], sets(own)),
		tuple((s, DEPT) for s in receivers),
		whole_hospital,
	)


def run(name, per_case=True, **kw):
	"""(kết quả phân bổ, {dịch vụ: ServiceResult}, dòng đối soát)."""
	group, own, receivers = SCENARIOS[name]
	ainput = allocation_input(group, own, kw.pop("receivers", receivers), **kw)
	inputs = [service_input(s, group, own, per_case) for s in ga.SERVICES]
	drivers = {(i.service, DEPT): allocation.service_drivers(i, CENTER) for i in inputs}
	results = [engine.cost_service(i, params()) for i in inputs]
	out = allocation.allocate(results, drivers, ainput)
	fin = {
		r.service: engine.finish_service(r, out.lines.get((r.service, DEPT), []), params()) for r in results
	}
	rows = reconcile.financial_rows(out, ainput, list(fin.values()), g.PARAM["recon_tolerance"])
	return out, fin, rows
