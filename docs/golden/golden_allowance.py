"""Normcore - bo du lieu vang cho phu cap theo Nghi dinh 192/2026/ND-CP (BR-COST-017..021).

Day la DAC TA CHAY DUOC, cung vai tro voi golden_engine.py va golden_cls.py. Thuan Python, khong phu
thuoc frappe. Dat canh golden_engine.py (dung lai JOB, PARAM, r2, r4 cua tep do; khong sua tep do).

Muc phu cap nha nuoc (STATE_SETS) la SO THAT theo Dieu 3, Dieu 4 ND 192/2026/ND-CP va QD 73/2011/QD-TTg.
Moi so con lai (muc cua don vi, so ke toan, san luong, phut) la SO THU NGHIEM.

Chay:  python3 golden_allowance.py            -> in ket qua mong doi
       python3 golden_allowance.py --check    -> chi chay cac phep kiem noi bo
"""
import sys
from calendar import isleap
from datetime import date, timedelta
from decimal import Decimal as D
from decimal import ROUND_HALF_UP

from golden_engine import PARAM, job_rate, r2, r4

Q6 = D("0.000001")
def r6(x): return x.quantize(Q6, rounding=ROUND_HALF_UP)

GROUPS = (1, 2, 3, 4)                      # nhom tu chu tai chinh (ND 60/2021)
SELF_DECIDE = (1, 2)                       # don vi tu quyet muc chi phau thuat, thu thuat
CHINH, PHU, GIUP_VIEC = "CHINH", "PHU", "GIUP_VIEC"
ROLES = (CHINH, PHU, GIUP_VIEC)
PROC_FACTOR = D("0.3")                     # khoan 2 Dieu 4: thu thuat = 0,3 lan phau thuat cung loai

# ---------------- Bo muc nha nuoc (NC Allowance Rate Set, nguon "Quy dinh nha nuoc") ----------------
def _full(surgery):
    """Tu 4 dong phau thuat sinh du 8 loai x 3 vai tro."""
    out = {}
    for cls, amounts in surgery.items():
        for role, a in zip(ROLES, amounts):
            out[("P" + cls, role)] = D(a)
            out[("T" + cls, role)] = D(a) * PROC_FACTOR
    return out

STATE_SETS = [
    dict(code="QD73", start=date(2025, 1, 1), end=date(2026, 7, 14), cap=False,
         surgery=_full({"D": (280000, 200000, 120000), "1": (125000, 90000, 70000),
                        "2": (65000, 50000, 30000), "3": (50000, 30000, 15000)}),
         oncall={"DB_I": D(115000), "II": D(90000), "CON_LAI": D(65000)}, meal=D(15000)),
    dict(code="ND192", start=date(2026, 7, 15), end=None, cap=True,
         surgery=_full({"D": (560000, 400000, 240000), "1": (250000, 180000, 140000),
                        "2": (130000, 100000, 60000), "3": (100000, 60000, 40000)}),
         oncall={"DB_I": D(325000), "II": D(255000), "CON_LAI": D(185000)}, meal=D(40000)),
]

# ---------------- Bo muc cua don vi (nguon "Quy che chi tieu noi bo") - SO THU NGHIEM ----------------
HOSPITAL_SET = dict(code="QCCT-2026", start=date(2026, 7, 15), end=None,
                    surgery={("P1", CHINH): D(300000), ("P1", PHU): D(200000), ("P1", GIUP_VIEC): D(150000),
                             ("T2", CHINH): D(35000), ("T2", PHU): D(30000)},
                    oncall=None)

def _at(sets, d):
    hits = [s for s in sets if s["start"] <= d and (s["end"] is None or d <= s["end"])]
    if len(hits) > 1: raise ValueError("DI-18: bo muc chong lan hieu luc")
    return hits[0] if hits else None

# ---------------- Kiem khi luu bo muc cua don vi (FR-RES-029, FR-RES-030) ----------------
def rate_set_errors(hset, group, facility):
    """Tra danh sach dong sai. So voi bo muc nha nuoc co hieu luc tai ngay bat dau cua bo muc don vi."""
    st = _at(STATE_SETS, hset["start"]); errs = []
    if st["cap"] and group not in SELF_DECIDE:
        for k, v in sorted(hset["surgery"].items()):
            if v > st["surgery"][k]: errs.append((k, v, st["surgery"][k]))
    on = hset.get("oncall")
    if on is not None and st["cap"]:
        base = st["oncall"][facility]
        if (group in SELF_DECIDE and on < base) or (group not in SELF_DECIDE and on != base):
            errs.append(("ONCALL", on, base))
    return errs

# ---------------- BR-COST-017: muc ap dung mot nguoi mot ca ----------------
def applied_rate(d, group, cls, role, hset=None):
    st = _at(STATE_SETS, d); state = st["surgery"][(cls, role)]
    own = hset["surgery"].get((cls, role)) if hset and _at([hset], d) else None
    if own is None: return state
    if group in SELF_DECIDE or not st["cap"]: return own
    return min(own, state)

def _days(year):
    d = date(year, 1, 1)
    for _ in range(366 if isleap(year) else 365):
        yield d
        d += timedelta(days=1)

def average_rate(year, group, cls, role, hset=None):
    """Muc binh quan theo ngay cua nam tai chinh, 4 so le; chi dung de doi soat (BR-COST-021)."""
    v = [applied_rate(d, group, cls, role, hset) for d in _days(year)]
    return r4(sum(v) / len(v))

# ---------------- BR-COST-018: mot dong phu cap theo ca ----------------
def allowance_line(people, max_people, rate, state_pct):
    q = people if max_people is None else min(people, max_people)      # BR-COST-007
    gross = r2(q * rate)
    net = r2(q * rate * (1 - state_pct))
    return q, gross, net, gross - net

# ---------------- BR-COST-019: he so quy doi quy truc ----------------
def oncall_unit(d, group, facility, hset=None):
    """Mot phien truc 24/24 ngay thuong: muc truc + tien an."""
    st = _at(STATE_SETS, d); base = st["oncall"][facility]
    own = hset.get("oncall") if hset and _at([hset], d) else None
    if own is not None and group in SELF_DECIDE: base = max(own, base) if st["cap"] else own
    return base + st["meal"]

def oncall_factor(year, on, group, facility, hset=None):
    v = [oncall_unit(d, group, facility, hset) for d in _days(year)]
    return r6(oncall_unit(on, group, facility, hset) / (sum(v) / len(v)))

# ---------------- Du lieu thu nghiem: khoa K10 (Ngoai), trung tam ho tro HC ----------------
COSTING_DATE = date(2026, 12, 31)
FACILITY = "DB_I"
# nhan luc theo thoi gian: (dong, chuc danh, phut, so nguoi)
TIME = {
    "DV-PT-1": [("L01", "BS", D(120), 2), ("L02", "DD", D(120), 4)],
    "DV-TT-1": [("L01", "BS", D(20), 1), ("L02", "DD", D(20), 1)],
    "DV-KB-1": [("L01", "BS", D(15), 1)],
    "DV-NG-1": [("L01", "DD", D(30), 1)],
}
# phu cap theo ca: (dong, vai tro, so nguoi, so nguoi toi da duoc ban hanh)
PER_CASE = {
    "DV-PT-1": [("L03", CHINH, D(2), D(2)), ("L04", PHU, D(6), D(5)), ("L05", GIUP_VIEC, D(1), D(1))],
    "DV-TT-1": [("L03", CHINH, D(1), None), ("L04", PHU, D(1), None)],
}
ALLOWANCE_CLASS = {"DV-PT-1": "P1", "DV-TT-1": "T2"}
VOLUME = {"DV-PT-1": D(500), "DV-TT-1": D(3000), "DV-KB-1": D(20000), "DV-NG-1": D(15000)}
SERVICES = tuple(TIME)
# so ke toan nam 2026; phu cap phau thuat, thu thuat tach theo nguon kinh phi
ACC_LABOR = {"K10": D(1700000000), "HC": D(300000000)}
ACC_ONCALL = {"K10": D(180000000), "HC": D(50000000)}               # chi gom nguon thu cua don vi
ACC_SURGERY_TOTAL = {1: D(700000000), 2: D(760000000), 3: D(690000000), 4: D(690000000)}
STATE_PCT = {1: D(0), 2: D(0), 3: D("0.40"), 4: D(1)}               # ty le do ngan sach nha nuoc bao dam
L1_SHARE = D("0.4")                                                  # K10 nhan 40% cua HC (HEADCOUNT 40/100)
TOL = PARAM["recon_tolerance"]

def time_lines(s):
    return [(lid, r2(m / 60 * n * job_rate(j)[1])) for lid, j, m, n in TIME[s]]     # BR-COST-002

def labor_minutes(s):
    """LABOR_MIN: CHI cong dong theo thoi gian; dong phu cap theo ca khong co phut (BR-COST-009)."""
    return sum(m * n for _, _, m, n in TIME[s]) * VOLUME[s]

def run(group, hset=None, year=2026, oncall_receivers=None, factor=None):
    pct = STATE_PCT[group]
    if group in SELF_DECIDE and pct != 0: raise ValueError("DI-20: Nhom 1, 2 co ty le ngan sach bang 0")
    out, direct_labor, allow = {}, {}, {}
    for s in SERVICES:
        direct_labor[s] = sum(a for _, a in time_lines(s))
        rows = []
        for lid, role, n, mx in PER_CASE.get(s, []):
            rate = applied_rate(COSTING_DATE, group, ALLOWANCE_CLASS[s], role, hset)
            rows.append((lid, role, rate, *allowance_line(n, mx, rate, pct)))
        allow[s] = rows
    mins = {s: labor_minutes(s) for s in SERVICES}; total_min = sum(mins.values())
    # LABOR: nhu ban 1.1; dong phu cap theo ca KHONG tru vao quy LABOR
    pool = ACC_LABOR["K10"] + r2(ACC_LABOR["HC"] * L1_SHARE)
    costed = sum(direct_labor[s] * VOLUME[s] for s in SERVICES)
    rem = max(pool - costed, D(0))
    al_labor = {s: r2(rem * mins[s] / total_min / VOLUME[s]) for s in SERVICES}
    # BR-COST-019, 020: quy truc
    f = oncall_factor(year, COSTING_DATE, group, FACILITY, hset) if factor is None else factor
    adj = {c: r2(v * f) for c, v in ACC_ONCALL.items()}
    pool_on = adj["K10"] + r2(adj["HC"] * L1_SHARE)
    recv = oncall_receivers or SERVICES
    recv_min = sum(mins[s] for s in recv)
    al_on = {s: r2(pool_on * mins[s] / recv_min / VOLUME[s]) if s in recv else D(0) for s in SERVICES}
    for s in SERVICES:
        net = sum(r[5] for r in allow[s])
        full = direct_labor[s] + net + al_labor[s] + al_on[s]                       # BR-COST-012
        acc = r2(full * PARAM["accumulation_rate"]); calc = r2(full + acc)          # BR-COST-013, ON_COST
        u = PARAM["rounding_unit"]
        price = (calc / u).quantize(D(1), rounding=ROUND_HALF_UP) * u               # BR-COST-014
        out[s] = dict(labor=direct_labor[s], allow_rows=allow[s], allow=net,
                      gross=sum(r[4] for r in allow[s]), state=sum(r[6] for r in allow[s]),
                      al_labor=al_labor[s], al_on=al_on[s], full=full, calc=calc, price=price)
    # BR-COST-021: doi soat phu cap phau thuat, thu thuat (ca hai nguon, muc binh quan cua nam)
    c = D(0)
    for s, rows in PER_CASE.items():
        for _, role, n, mx in rows:
            q = n if mx is None else min(n, mx)
            c += q * average_rate(year, group, ALLOWANCE_CLASS[s], role, hset) * VOLUME[s]
    c = r2(c); a = ACC_SURGERY_TOTAL[group]
    p = r2((c - a) / a * 100)
    return dict(services=out, factor=f, pool_labor=pool, rem_labor=rem, pool_oncall=pool_on,
                recon=(c, a, p, abs(p) > TOL))

def fmt(x): return f"{x:,.2f}"

def check():
    N, H = STATE_SETS[1]["surgery"], HOSPITAL_SET
    assert N[("P1", CHINH)] == 250000 and N[("T1", CHINH)] == 75000 and N[("T3", GIUP_VIEC)] == 12000
    assert STATE_SETS[0]["surgery"][("T1", CHINH)] == 37500
    # nhom 1, 2 tu quyet: cao hon va thap hon deu duoc
    for g in SELF_DECIDE:
        assert applied_rate(COSTING_DATE, g, "P1", CHINH, H) == 300000
        assert applied_rate(COSTING_DATE, g, "T2", CHINH, H) == 35000
        assert rate_set_errors(H, g, FACILITY) == []
    # nhom 3, 4 khong vuot Nghi dinh; thap hon thi giu
    for g in (3, 4):
        assert applied_rate(COSTING_DATE, g, "P1", CHINH, H) == 250000
        assert applied_rate(COSTING_DATE, g, "T2", CHINH, H) == 35000
        assert [e[0] for e in rate_set_errors(H, g, FACILITY)] == [("P1", CHINH), ("P1", GIUP_VIEC), ("P1", PHU)]
    # chua khai muc don vi: moi nhom dung muc Nghi dinh
    assert all(applied_rate(COSTING_DATE, g, "P1", PHU) == 180000 for g in GROUPS)
    # chuyen giao 14/7 - 15/7/2026
    assert applied_rate(date(2026, 7, 14), 3, "P1", CHINH) == 125000
    assert applied_rate(date(2026, 7, 15), 3, "P1", CHINH) == 250000
    # muc truc
    assert rate_set_errors({**H, "surgery": {}, "oncall": D(300000)}, 1, FACILITY)      # thap hon: tu choi
    assert not rate_set_errors({**H, "surgery": {}, "oncall": D(400000)}, 1, FACILITY)  # cao hon: duoc
    assert rate_set_errors({**H, "surgery": {}, "oncall": D(400000)}, 3, FACILITY)      # khac: tu choi
    # bao toan tien: tong thu lai = quy LABOR + quy truc + phan phu cap tinh vao gia (sai so lam tron)
    for g in GROUPS:
        r = run(g, H if g in SELF_DECIDE else None)
        got = sum(v["full"] * VOLUME[s] for s, v in r["services"].items())
        want = r["pool_labor"] + r["pool_oncall"] + sum(v["allow"] * VOLUME[s] for s, v in r["services"].items())
        assert abs(got - want) < 400, (g, got - want)
        for v in r["services"].values(): assert v["gross"] == v["allow"] + v["state"]
    # dich vu khong co phu cap: gia khong doi theo nhom khi cung he so truc
    a, b = run(1)["services"]["DV-KB-1"], run(4)["services"]["DV-KB-1"]
    assert a["full"] == b["full"]
    assert oncall_factor(2027, date(2027, 6, 30), 3, FACILITY) == 1                      # nam chi co mot muc
    return True

if __name__ == "__main__":
    check()
    if "--check" in sys.argv: print("OK"); sys.exit()
    H = HOSPITAL_SET
    print("## Muc binh quan nam 2026 (P1, T2), chua khai muc don vi")
    for c in ("P1", "T2"): print(f"- {c}:", {r: str(average_rate(2026, 3, c, r)) for r in ROLES})
    print("## He so quy doi quy truc, hang DB/I")
    for y in (2025, 2026): print(f"- nam {y} -> {COSTING_DATE}: {oncall_factor(y, COSTING_DATE, 3, FACILITY)}")
    for fac in ("II", "CON_LAI"): print(f"- hang {fac}:", {y: str(oncall_factor(y, COSTING_DATE, 3, fac)) for y in (2025, 2026)})
    cases = [("A. Nhom 1, chua khai muc don vi", 1, None, {}), ("B. Nhom 2, co muc don vi", 2, H, {}),
             ("C. Nhom 3, co muc don vi, NSNN 40%", 3, H, {}), ("D. Nhom 4, NSNN 100%", 4, None, {}),
             ("E. Nhu C, chi DV-NG-1 nhan chi phi truc", 3, H, dict(oncall_receivers=("DV-NG-1",)))]
    for name, g, h, kw in cases:
        r = run(g, h, **kw)
        print(f"\n## {name}")
        print(f"quy LABOR {fmt(r['pool_labor'])} | con lai {fmt(r['rem_labor'])} | he so truc {r['factor']} | quy truc {fmt(r['pool_oncall'])}")
        for s, v in r["services"].items():
            for lid, role, rate, q, gross, net, st in v["allow_rows"]:
                print(f"  {s} {lid} {role}: {q} x {fmt(rate)} = {fmt(gross)}; NSNN {fmt(st)}; tinh vao gia {fmt(net)}")
            print(f"| {s} | {fmt(v['labor'])} | {fmt(v['allow'])} | {fmt(v['al_labor'])} | {fmt(v['al_on'])} | {fmt(v['full'])} | {fmt(v['calc'])} | {fmt(v['price'])} |")
        c, a, p, o = r["recon"]
        print(f"doi soat phu cap PTTT: da tinh {fmt(c)} | ke toan {fmt(a)} | lech {p}% | vuot {o}")
