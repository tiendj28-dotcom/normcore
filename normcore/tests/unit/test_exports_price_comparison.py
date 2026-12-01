"""FEAT-030 T06: bảng so sánh giá (FR-OUT-007), logic dựng tệp thuần."""

import io
from datetime import date, datetime
from decimal import Decimal

from openpyxl import load_workbook

from normcore.exports import meta as meta_mod
from normcore.exports import price_comparison as pc

META = {
	"run": "TG-2026-001",
	"parameter_set": "BTS-1",
	"parameter_set_title": "Bộ vàng",
	"exported_at": datetime(2026, 11, 27, 10, 0, 0),
	"exported_by": "fin@x",
	"exported_by_name": "Tài chính",
	"file_type": "Bảng so sánh giá",
	"source": "NC Costing Run TG-2026-001",
}


def _data(proposal=None):
	return {
		"proposal": proposal,
		"services": [
			{
				"service_code": "DV-TEST-A",
				"service_name": "Dịch vụ A",
				"department": "KHOA-TEST",
				"calculated_price": Decimal("301950.00"),
				"rounded_price": Decimal("302100"),
				"proposed_price": Decimal("295000"),
				"count": 3,
				"min": Decimal("280000"),
				"median": Decimal("300000"),
				"max": Decimal("320000"),
				"deviation_pct": Decimal("0.65"),
				"label": None,
			},
			{
				"service_code": "DV-TEST-B",
				"service_name": "Dịch vụ B",
				"department": "KHOA-TEST",
				"calculated_price": Decimal("92500"),
				"rounded_price": Decimal("92600"),
				"proposed_price": Decimal("92600"),
				"count": 1,
				"min": None,
				"median": None,
				"max": None,
				"deviation_pct": None,
				"label": "Chưa đủ dữ liệu so sánh",
			},
		],
		"prices": [
			{
				"service_code": "DV-TEST-A",
				"service_name": "Dịch vụ A",
				"facility_name": "BV Một",
				"province": "Hà Nội",
				"facility_level": "Hạng I",
				"ownership": "Công lập",
				"price_category": "PC-GOLD",
				"price": Decimal("300000"),
				"effective_date": date(2026, 6, 1),
				"source_doc_no": "QD-12",
				"source_url": None,
			},
			{
				"service_code": "DV-TEST-A",
				"service_name": "Dịch vụ A",
				"facility_name": "BV Hai",
				"price_category": "PC-GOLD",
				"price": Decimal("280000"),
				"effective_date": "2026-05-01",
				"source_doc_no": None,
				"source_url": "https://x.vn/g",
			},
		],
	}


def _wb(data):
	return load_workbook(io.BytesIO(pc.build_workbook(data, META)))


def test_TC_OUT_05_cot_va_du_lieu_tu_lan_tinh():
	wb = _wb(_data())
	assert wb.sheetnames == [pc.SUMMARY_SHEET, pc.PRICES_SHEET, meta_mod.INFO_SHEET]
	ws = wb[pc.SUMMARY_SHEET]
	assert [c.value for c in ws[1]] == list(pc.summary_columns(False))
	assert pc.PROPOSED_COLUMN not in [c.value for c in ws[1]]
	a, b = ws[2], ws[3]
	assert a[0].value == "DV-TEST-A"
	assert [c.value for c in a[4:10]] == [302100.0, 3, 280000.0, 300000.0, 320000.0, 0.65]
	assert a[10].value in (None, "")
	assert all(b[i].value is None for i in (6, 7, 8, 9))  # chưa đủ đơn vị: không có thống kê
	assert b[10].value == "Chưa đủ dữ liệu so sánh"
	wp = wb[pc.PRICES_SHEET]
	assert [c.value for c in wp[1]] == list(pc.PRICE_COLUMNS)
	assert [c.value for c in wp[2]][2:] == [
		"BV Một",
		"Hà Nội",
		"Hạng I",
		"Công lập",
		"PC-GOLD",
		300000.0,
		datetime(2026, 6, 1),
		"QD-12",
	]
	assert wp.cell(3, 10).value == "https://x.vn/g"  # nguồn: link khi không có số văn bản
	assert wp.cell(3, 9).value == datetime(2026, 5, 1)


def test_TC_OUT_05_nguon_phuong_an_co_cot_gia_de_xuat_va_thong_tin():
	wb = _wb(_data({"name": "PAG-2026-001", "title": "Phương án thử"}))
	ws = wb[pc.SUMMARY_SHEET]
	header = [c.value for c in ws[1]]
	assert header == list(pc.summary_columns(True))
	assert ws.cell(2, header.index(pc.PROPOSED_COLUMN) + 1).value == 295000.0
	info = {r[0].value: r[1].value for r in wb[meta_mod.INFO_SHEET].iter_rows()}
	assert info["Mã lần tính giá"] == "TG-2026-001"
	assert "PAG-2026-001" in info["Phương án giá"]
	for sheet in wb.worksheets:
		assert "TG-2026-001" in sheet.oddFooter.center.text


def test_dinh_dang_tien_ngay():
	wb = _wb(_data())
	assert wb[pc.SUMMARY_SHEET].cell(2, 4).number_format == pc.MONEY_FMT
	assert wb[pc.PRICES_SHEET].cell(2, 9).number_format == pc.DATE_FMT


def test_khong_co_gia_tham_chieu_van_xuat_duoc():
	d = _data()
	d["prices"] = []
	wb = _wb(d)
	assert wb[pc.PRICES_SHEET].max_row == 1


def test_YC06_sheet_hieu_chinh_cpi():
	"""NORM-94 YC-06: có `cpi` trong dữ liệu thì thêm sheet "Hiệu chỉnh CPI"; sheet cũ giữ nguyên."""
	svc = {
		"service_code": "DV-A",
		"service_name": "Dịch vụ A",
		"department": "K1",
		"calculated_price": 1,
		"rounded_price": 1,
		"count": 3,
		"min": 250000,
		"median": 280000,
		"max": 300000,
		"deviation_pct": 1,
		"label": None,
		"adjusted": {"min": 260000, "median": 291200, "max": 312000, "adjusted_missing": 0},
	}
	data = {
		"services": [svc],
		"prices": [],
		"proposal": None,
		"cpi": {"available": True, "target_month": "2026-12-01", "index_target": 106.34},
	}
	wb = load_workbook(io.BytesIO(pc.build_workbook(data, META)))
	assert wb.sheetnames == [pc.SUMMARY_SHEET, pc.PRICES_SHEET, pc.CPI_SHEET, meta_mod.INFO_SHEET]
	ws = wb[pc.CPI_SHEET]
	assert ws["A1"].value == "Chỉ số giá tháng 12/2026: 106,34"
	assert [c.value for c in ws[2]] == list(pc.CPI_COLUMNS)
	assert [c.value for c in ws[3]][2:] == [280000, 291200, 260000, 312000, 0]
	# không có chỉ số: một dòng ghi chú
	data["cpi"] = {"available": False, "target_month": "2026-12-01", "index_target": None}
	ws = load_workbook(io.BytesIO(pc.build_workbook(data, META)))[pc.CPI_SHEET]
	assert ws["A1"].value == pc.NO_CPI_NOTE and ws.max_row == 1


def _norm97_data(cpi):
	data = _data()
	data["cpi"] = cpi
	return data


def _info_rows(wb):
	ws = wb[meta_mod.INFO_SHEET]
	return {r[0].value: r[1].value for r in ws.iter_rows() if r[0].value}


def test_NORM97_tep_so_sanh_thieu_chi_so_co_canh_bao():
	"""NORM-97 (FR-OUT-007): thiếu CPI tháng tính giá → A1 giữ nguyên, B1 cảnh báo, trang Thông tin có dòng."""
	warning = "Chưa hiệu chỉnh CPI: thiếu chỉ số giá tháng 12/2026; đang dùng giá gốc. Tháng gần nhất có chỉ số: 11/2026 (chỉ để tham khảo, không dùng để hiệu chỉnh)"
	cpi = {"available": False, "target_month": "2026-12-01", "index_target": None, "warning": warning}
	wb = load_workbook(io.BytesIO(pc.build_workbook(_norm97_data(cpi), META)))
	ws = wb[pc.CPI_SHEET]
	assert ws["A1"].value == pc.NO_CPI_NOTE
	assert ws["B1"].value == warning
	assert ws.max_row == 1
	assert ws["B1"].font.bold and ws["B1"].fill.fgColor.rgb.endswith("FFF4CE")
	assert _info_rows(wb)["Hiệu chỉnh CPI"] == warning


def test_NORM97_tep_so_sanh_co_chi_so_ghi_nhan_hieu_chinh():
	cpi = {"available": True, "target_month": "2026-12-01", "index_target": 106.34, "warning": None}
	wb = load_workbook(io.BytesIO(pc.build_workbook(_norm97_data(cpi), META)))
	assert wb[pc.CPI_SHEET]["B1"].value is None
	assert _info_rows(wb)["Hiệu chỉnh CPI"].startswith("Đã hiệu chỉnh CPI tháng 12/2026 (chỉ số 106,34)")


def test_NORM97_tep_so_sanh_khong_co_khoa_cpi_khong_them_dong():
	wb = load_workbook(io.BytesIO(pc.build_workbook(_data(), META)))
	assert "Hiệu chỉnh CPI" not in _info_rows(wb)
