# NORM-98 — Định dạng số, tiền, ngày theo Việt Nam (YC-05 + H-05) — thiết kế kỹ thuật

Nguồn: issue NORM-98 (ISSUE-05, mức Trung bình). Đối chiếu: `srs.md` NFR-LOC-001 ("Số hiển thị theo định dạng `1.234.567`; tiền là đồng Việt Nam không có phần lẻ; ngày theo `dd/mm/yyyy`"), `design.md` dòng 68 ("tiền: thêm ` đ`"), `CLAUDE.md` mục 4 (định dạng theo NFR-LOC-001), NORM-94 (YC-05, H-05, ASM-NORM94-10), golden (`golden_engine.py`: `r2`, `r4`, làm tròn giá theo `rounding_unit`).

Giả định và mâu thuẫn: `docs/decisions/assumptions/NORM-98.md` (ASM-NORM98-01..07), `docs/decisions/conflicts.md` CF-006 (dạng ngày `dd-mm-yyyy` của issue với `dd/mm/yyyy` của NFR-LOC-001).

**Không đổi cách tính, cách lưu, cách làm tròn.** Chỉ đổi cấu hình hiển thị của site và lớp hiển thị phía trình duyệt, Excel. Không chạm `docs/golden/`, `normcore/costing/`, `normcore/benchmark/`, không đổi giá trị lưu trong CSDL.

## 1. Hiện trạng (đã khảo sát mã trên `origin/develop` b255cce, Frappe v15.127.1 của bench dev)

| Chỗ | Hiện trạng | Hệ quả |
| :-- | :-- | :-- |
| System Settings | `number_format = #,###.##`, `date_format = yyyy-mm-dd`, `language = en` (theo issue); `currency_precision` trống; Currency VND của Frappe: `symbol` trống hoặc "₫", `number_format = #.###`, `fraction_units = 10` | Form, danh sách, `format_currency` ra "VND 1,970.39" |
| `public/js/sensitivity/Sensitivity.vue::money` | `format_currency(v \|\| 0)` (NORM-94) — đúng chuỗi thuần nhưng theo cấu hình site sai, hai chữ số lẻ | "VND 1,970.39" cạnh "0,00%" (`fmt` dùng `toLocaleString("vi-VN")` cố định) |
| `public/js/price_compare/PriceCompare.vue::money` | `frappe.format(v, {fieldtype: "Currency"})` → trả HTML `<div style="text-align: right">…</div>` rồi in bằng `{{ }}` | Bàn so sánh giá in thẻ HTML ra chữ (cùng lỗi YC-05 cũ) |
| `PriceCompare.vue::fmt`, `Sensitivity.vue::fmt`, `procedure_editor/ProcedureCompare.vue::cell`, `nc_service_cost.js` (dòng 34), `nc_costing_run.js` (dòng 23) | `Number(v).toLocaleString("vi-VN", …)` | Định dạng cố định trong mã, không theo System Settings |
| Form JS khác (`nc_price_proposal.js`, `nc_service_cost.js::money`, `nc_costing_run.js::money`, `nc_accounting_import.js`, `nc_equipment.js`, `nc_reconciliation.js`) | `frappe.format(v, {fieldtype: "Currency"})` ghép vào chuỗi HTML | Đúng cơ chế (HTML vào HTML); chỉ sai vì cấu hình site và hai chữ số lẻ |
| Lưu trữ | 54 trường Currency: 23 trường `precision = "2"`, 31 trường không đặt `precision` → Frappe lấy `currency_precision`, trống thì lấy số chữ số lẻ của `System Settings.number_format` (`frappe/model/meta.py::get_field_precision`) = 2 | Đổi `#,###.##` → `#.###,##` vẫn là 2 chữ số: **độ chính xác lưu/nhập không đổi**. Đặt `currency_precision = 0` hoặc bật `use_number_format_from_currency` (VND `#.###` → 0) sẽ làm 31 trường bị làm tròn về đồng khi nhập trên form → lệch golden `r2`. **Cấm** (ASM-NORM98-02) |
| Python thuần ở `exports/` (`explanation.money`, `price_comparison._vn`, `benchmark/proposal._vn_money`, `costing/cls_volume._fmt`) và ngày `strftime("%d/%m/%Y")` | Đã ra kiểu Việt (`287.745,46`, `01/12/2026`), có test FEAT chốt (`test_exports_explanation.py`, `test_price_proposal_logic.py`, `api/test_export_templates.py`) | Không đổi (ASM-NORM98-05). Module thuần không được gọi `frappe` (CLAUDE.md mục 4) |
| Excel Phụ lục, tệp so sánh | `MONEY_FMT = "#,##0.00"` (`exports/annex.py:19`, `exports/price_comparison.py:28`), ngày `dd/mm/yyyy` | Ô là số, mã định dạng Excel trung lập (Excel hiển thị dấu theo máy người xem); nhưng tiền còn hai chữ số lẻ |

## 2. Phạm vi

### 2.1 Làm

1. **Cấu hình site bằng mã (H-05):** hàm `normcore.core.locale_vn.apply()` đặt System Settings và Currency VND; gọi từ patch (site đang chạy) và `after_install` (site mới). Thay ASM-NORM94-10 ở phần "định dạng số/ngày" (ngôn ngữ vẫn theo ASM-NORM86-01).
2. **Lớp hiển thị tiền phía trình duyệt:** tệp `normcore/public/js/nc_format.js` (nạp toàn Desk) — hàm `normcore.fmt.*` và bọc `frappe.form.formatters.Currency` để tiền VND hiện **không phần lẻ** trong form, lưới, danh sách, báo cáo, mà không đổi độ chính xác lưu/nhập.
3. **Trang tự render số:** `Sensitivity.vue`, `PriceCompare.vue`, `ProcedureCompare.vue`, `nc_service_cost.js`, `nc_costing_run.js` bỏ `toLocaleString("vi-VN")` và `frappe.format(…Currency)` trong `{{ }}`; dùng `normcore.fmt` (bên trong là `format_currency`/`format_number`/`frappe.datetime.str_to_user` của Frappe).
4. **Excel:** cột tiền của Phụ lục I–V và tệp so sánh giá hiện không phần lẻ (`#,##0`); giá trị ô giữ nguyên.

### 2.2 Không làm

- Không đổi `language` (ASM-NORM86-01 giữ: cấu hình site), `time_zone`, `rounding_method`, `float_precision` — không thuộc issue; `rounding_method` đổi thì đổi kết quả `flt` → cấm.
- Không đổi định dạng của bảng giải trình PDF (FR-OUT-005), thông báo phê duyệt dưới giá thành, khối tình trạng CLS: đã kiểu Việt, giữ hai chữ số lẻ của số giải trình như test FEAT đã chốt (ASM-NORM98-05).
- Không sửa test cũ. Không refactor các hàm định dạng thuần ở `exports/`.
- Không động vào `docs/golden/`, `test-cases.md`, `srs.md`.

## 3. Thiết kế

### 3.1 `normcore/core/locale_vn.py` (mới, phụ thuộc `frappe`)

```python
SYSTEM_SETTINGS = {
    "number_format": "#.###,##",          # NFR-LOC-001; 2 chữ số lẻ → độ chính xác lưu Currency giữ 2
    "date_format": "dd/mm/yyyy",          # NFR-LOC-001; CF-006
    "currency": "VND",
    "currency_precision": "",             # trống: lấy từ number_format (2). Gỡ "0" nếu người vận hành đã đặt theo NORM-94 H-05
    "use_number_format_from_currency": 0, # giữ tắt: bật sẽ làm độ chính xác lưu = 0 (ASM-NORM98-02)
}
CURRENCY_VND = {
    "enabled": 1,
    "symbol": "đ",
    "symbol_on_right": 1,
    "number_format": "#.###",             # chỉ để lớp hiển thị biết VND không phần lẻ (ASM-NORM98-03)
}

def apply() -> None: ...
```

- `apply()`:
  1. Currency "VND": chưa có → `insert` (`currency_name = "VND"`, `fraction = "Hào"`, `fraction_units = 10` như `frappe/geo/country_info.json`) với `CURRENCY_VND`; có rồi → đặt các trường trong `CURRENCY_VND`. Làm **trước** bước 2 vì System Settings link tới Currency.
  2. `ss = frappe.get_single("System Settings")`; gán các khóa `SYSTEM_SETTINGS`; `ss.flags.ignore_permissions = True`; `ss.save()`. **Phải** dùng `save()` (không `db.set_single_value`) để `on_update` của System Settings ghi `tabDefaultValue` → `frappe.boot.sysdefaults`, `frappe.db.get_default("number_format")` nhận giá trị mới.
  3. `frappe.clear_cache()`.
- Lặp lại an toàn (chạy hai lần cho cùng kết quả). Không động trường nào ngoài hai bảng trên.
- Đổi được sau này: người quản trị sửa System Settings/Currency trên Desk; patch không chạy lại (patches.txt).

### 3.2 Patch và hook

- `normcore/patches/set_vn_locale.py::execute()` → `locale_vn.apply()`. Khai báo cuối mục `[post_model_sync]` của `normcore/patches.txt`.
- `normcore/hook_registry/NORM-98.json` (cách đăng ký NORM-60, không sửa `hooks.py`):

```json
{
 "after_install": ["normcore.core.locale_vn.apply"],
 "app_include_js": ["/assets/normcore/js/nc_format.js"]
}
```

- Site test `normcore.test`: `migrate` chạy patch → test tích hợp chạy dưới cấu hình mới (không test hiện có nào so chuỗi `formatdate`/`fmt_money` — đã grep `normcore/**/test_*.py`).

### 3.3 `normcore/public/js/nc_format.js` (mới, nạp qua `app_include_js`)

```js
frappe.provide("normcore.fmt");

// Số chữ số lẻ khi HIỂN THỊ tiền: theo Currency.number_format nếu có (VND "#.###" → 0); null = để Frappe tự quyết.
normcore.fmt.currency_decimals = (currency) => { ... get_number_format_info(nf).precision ... };
normcore.fmt.money = (v, currency) => ...;   // chuỗi thuần: format_currency(v ?? 0, cur, currency_decimals(cur)) → "1.970 đ"
normcore.fmt.num = (v, digits) => ...;       // chuỗi thuần: null/undefined/"" → "—"; digits bỏ trống = số chữ số lẻ thực của v (0..6, như toLocaleString cũ không thêm số 0); format_number(v, null, digits)
normcore.fmt.date = (d) => ...;              // "" khi trống; frappe.datetime.str_to_user(d) → "01/12/2026"

// Bọc formatter Currency (form, lưới, danh sách, báo cáo, frappe.format):
const _orig = frappe.form.formatters.Currency;
frappe.form.formatters.Currency = function (value, df, options, doc) {
	const d = normcore.fmt.currency_decimals(frappe.meta.get_field_currency(df || {}, doc));
	return d === null ? _orig.call(this, value, df, options, doc) : _orig.call(this, value, Object.assign({}, df, { precision: d }), options, doc);
};
```

- `currency` mặc định = `frappe.boot.sysdefaults.currency`; Currency đọc từ `frappe.model.get_value(":Currency", cur, "number_format")` (boot nạp mọi Currency `enabled = 1`, `frappe/boot.py::load_currency_docs`).
- Chỉ đổi **chuỗi hiển thị**. Ô nhập (`ControlCurrency.format_for_input`) không dùng formatter → vẫn nhập, hiện khi sửa đủ hai chữ số lẻ; giá trị lưu không đổi (ASM-NORM98-03).
- `money` của số âm: `format_number` cho "-1.970 đ". Trang nào đang thay "-" bằng "−" (U+2212) giữ cách đó.
- Không tạo `__()` mới (không có nhãn mới).

### 3.4 Các trang tự render số

| Tệp | Đổi |
| :-- | :-- |
| `public/js/sensitivity/Sensitivity.vue` | `money(v) { return format_currency(v \|\| 0, this.cur, normcore.fmt.currency_decimals(this.cur)); }` (giữ dạng `return format_currency(` mà `test_sensitivity_ui.py:94` đòi; `cur` = `frappe.boot.sysdefaults.currency`); `fmt(v, d)` → `normcore.fmt.num(v, d)` |
| `public/js/price_compare/PriceCompare.vue` | `money` → `normcore.fmt.money(v)` (bỏ `frappe.format` trả HTML); `fmt` → `normcore.fmt.num`; dòng 533 `toLocaleString` → `normcore.fmt.num(v, 2)`; `date` → `normcore.fmt.date` |
| `public/js/procedure_editor/ProcedureCompare.vue::cell` | `Number(v).toLocaleString("vi-VN")` → `normcore.fmt.num(v)` (không truyền `digits`: giữ đủ phần lẻ thực của định mức, không thêm số 0) |
| `nc_costing/doctype/nc_service_cost/nc_service_cost.js` dòng 34, `nc_costing/doctype/nc_costing_run/nc_costing_run.js` dòng 23 | thân hàm `Number(v \|\| 0).toLocaleString("vi-VN", …)` → `normcore.fmt.num(v \|\| 0, digits \|\| 0)` |
| Form JS dùng `frappe.format(…Currency)` ghép vào HTML | Không sửa: tự đúng qua bộ bọc formatter ở 3.3 |

Rà lại bằng `grep -rn "toLocaleString" normcore --include=*.js --include=*.vue` → 0 kết quả (trừ `node_modules`, tệp build).

### 3.5 Excel

- `exports/annex.py`: `MONEY_FMT = "#,##0"` (giữ tên hằng; `MONEY0_FMT` đã là `#,##0`). `exports/price_comparison.py`: `MONEY_FMT = "#,##0"`. Giá trị ô giữ nguyên số thực (tổng, công thức trong Excel không lệch). `PCT_FMT`, `DATE_FMT`, `K_FORMAT` giữ.
- Test hiện có so với hằng (`pc.MONEY_FMT`, `a.MONEY0_FMT`), không so chuỗi cứng → không phải sửa test cũ.
- Mã định dạng Excel `#,##0` là mã trung lập: Excel/LibreOffice hiện dấu nghìn theo ngôn ngữ máy người xem (máy tiếng Việt: `1.970`). Ghi vào As-Built.

## 4. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | TC | Yêu cầu | Test |
| :-: | :-- | :-- | :-- | :-- |
| 1 | Sau `migrate` (patch) và sau `after_install`: `System Settings.number_format = "#.###,##"`, `date_format = "dd/mm/yyyy"`, `currency = "VND"`, `currency_precision` trống, `use_number_format_from_currency = 0`; `frappe.db.get_default("number_format") == "#.###,##"` | — | NFR-LOC-001 / H-05 | `normcore/core/test_locale_vn.py::test_NORM98_system_settings` |
| 2 | Currency VND: `enabled = 1`, `symbol = "đ"`, `symbol_on_right = 1`, `number_format = "#.###"`; tạo được khi site chưa có VND | — | NFR-LOC-001 | `test_NORM98_currency_vnd`, `test_NORM98_tao_vnd_khi_chua_co` |
| 3 | `apply()` chạy hai lần cho cùng kết quả, không lỗi | — | H-05 | `test_NORM98_apply_lap_lai` |
| 4 | Độ chính xác lưu không đổi: `get_field_precision` của `NC Service Cost.full_cost` và một trường Currency không đặt `precision` (`NC Equipment.annual_maintenance_cost`) đều = 2; lưu 1970.39 đọc lại 1970.39 | — | BR-COST (golden `r2`) | `test_NORM98_do_chinh_xac_luu_giu_2` |
| 5 | `frappe.utils.formatdate("2026-12-01") == "01/12/2026"`; `frappe.utils.fmt_money(1234567.5) == "1.234.567,50"` (máy chủ theo cấu hình) | — | NFR-LOC-001 | `test_NORM98_dinh_dang_may_chu` |
| 6 | `nc_format.js` có `normcore.fmt.money/num/date/currency_decimals` và bọc `frappe.form.formatters.Currency`; được đăng ký trong `hook_registry/NORM-98.json` và `hooks.app_include_js` chứa đường dẫn | — | NFR-LOC-001 | `normcore/tests/unit/test_norm98_format_ui.py::test_NORM98_nc_format_*` |
| 7 | Không còn `toLocaleString(` trong `normcore/**/*.js`, `*.vue` (trừ bản build, `node_modules`); không `.vue` nào gọi `frappe.format(` | — | NFR-LOC-001 / YC-05 | `test_NORM98_khong_dinh_dang_cung` |
| 8 | Trang độ nhạy: cột Gốc/Thử/Chênh lệch hiện "1.970 đ" (chuỗi thuần, không thẻ HTML, không phần lẻ), % "0,00%"; lần tính gốc không đổi | TC-CLS-40 | FR-COST-030 / YC-05 | `tests/unit/test_sensitivity_ui.py` (đã có, phải xanh) + `test_NORM98_sensitivity_money` (quét `money` dùng `currency_decimals`) + QA kiểm trình duyệt |
| 9 | Bàn so sánh giá: cột tiền là chuỗi thuần "1.970 đ", không thẻ HTML | TC-BM-04 (hiển thị) | FR-BM-006 | `test_NORM98_price_compare_money` + test UI price-compare hiện có xanh + QA kiểm trình duyệt |
| 10 | Form, danh sách (ví dụ NC Service Cost, NC Price Proposal): tiền "x.xxx đ" không phần lẻ; ngày `dd/mm/yyyy`; ô nhập khi sửa vẫn nhận hai chữ số lẻ | — | NFR-LOC-001 | QA kiểm trình duyệt (ảnh chụp trong acceptance) |
| 11 | Phụ lục I–V và tệp so sánh: ô tiền có `number_format == "#,##0"`, giá trị ô giữ phần lẻ (ví dụ 287745.46) | TC-OUT-* hiện có | FR-OUT-001, FR-OUT-007 | `test_NORM98_annex_money_khong_phan_le` (đơn vị, `exports/annex.py`) + `test_exports_annex.py`, `test_exports_price_comparison.py` (đã có) xanh |
| 12 | Golden khớp, toàn bộ test hiện có xanh (không sửa test cũ) | TC-COST-*, TC-CLS-* | BR-COST, BR-CLS | `golden_engine.py`, `golden_cls.py`, `pytest normcore/tests/golden`, `run-tests --app normcore` |

## 5. Rủi ro

- **Golden:** rủi ro duy nhất là đổi độ chính xác lưu. Thiết kế khóa bằng tiêu chí 4 và cấm `currency_precision = 0`, `use_number_format_from_currency = 1`, đổi `rounding_method`.
- **Site nghiệm thu đã đặt tay `currency_precision = 0` theo NORM-94 H-05:** patch đưa về trống (ASM-NORM98-04). Giá trị đã nhập trong lúc đặt 0 (nếu có) không tự sửa; ghi vào As-Built để người vận hành rà.
- **Bọc formatter của Frappe:** phụ thuộc chữ ký `frappe.form.formatters.Currency(value, docfield, options, doc)` của v15 (và v16, ASM-NORM94-01). Dev đối chiếu `frappe/public/js/frappe/form/formatters.js` trên bench và ghi phiên bản vào implementation-log.
- **Hiển thị không phần lẻ** làm tổng các dòng hiển thị có thể lệch tổng hiển thị 1 đồng (làm tròn hiển thị). Giá trị lưu và Excel không lệch.
