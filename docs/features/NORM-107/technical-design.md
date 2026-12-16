# NORM-107 — Thiết kế kỹ thuật: Bàn so sánh giá luôn báo "Không mở được Bàn so sánh giá" (ISSUE-13, NEW-01)

Nguồn: issue NORM-107; As-Built FEAT-028 (`PriceCompare.vue`, `api/price_compare.py`), FEAT-029 (kịch bản điều chỉnh: `api/scenario.get_open_scenario`, `create_scenario`); tiền lệ NORM-27 (bọc `frappe.call` thành Promise chuẩn ở `ProcedureEditor.vue`, test hành vi chạy trong Node). Giả định: `docs/decisions/assumptions/NORM-107.md` (ASM-NORM107-01..03).

Lỗi giao diện thuần. Không đổi API, DocType, công thức, `docs/golden/`, chuỗi dịch. Không đổi kết quả test hiện có.

## 1. Nguyên nhân (đã kiểm trên `origin/develop` 7936a21)

`normcore/public/js/price_compare/PriceCompare.vue`:

```js
callApi(method, args, failure) {            // dòng 396
	return frappe.call({...})                 // jQuery Deferred: có then/catch, KHÔNG có finally
		.then(...).catch(...);
},
loadScenario(run) {                         // dòng 408
	this.scenarioLoading = true;
	return this.callApi(...).then(...).catch(...)
		.finally(() => (this.scenarioLoading = false));   // dòng 413 → TypeError
},
```

Chuỗi gây lỗi:
1. `load(run)` gọi `get_comparison`, vào nhánh `.then`, gán `this.data` (bảng hiện ra).
2. Trong cùng `.then`, gọi `this.loadScenario(run)` → `.finally is not a function` ném **đồng bộ**.
3. Lỗi rơi vào `.catch` của `load` → `this.error = "Không mở được Bàn so sánh giá."` (hộp vàng `role="alert"`, dòng 11). Đoạn sau `loadScenario` (giữ dòng đang chọn `openDetail(keep)`) bị bỏ qua.
4. Lời gọi `get_open_scenario` vẫn chạy, nên `this.scenario` vẫn được gán và dòng "Kịch bản đang mở…" vẫn hiện; nhưng `scenarioLoading` kẹt ở `true` (`aria-busy="true"` mãi).
5. `newScenario()` → `.then(() => this.loadScenario(...).then(...))`: TypeError ném trong `.then` → `.catch` → `frappe.msgprint` đỏ, `showScenario` không bật.

## 2. Rà toàn bộ `.finally(` trong mã giao diện

Lệnh: `grep -rn "\.finally(" normcore --include=*.js --include=*.vue`.

| Vị trí | Chuỗi bắt đầu từ | Kết luận |
| :-- | :-- | :-- |
| `public/js/price_compare/PriceCompare.vue:413` | `callApi` → `frappe.call` **không bọc** | **Lỗi — sửa** |
| `public/js/procedure_editor/ProcedureEditor.vue:568, 636, 809` | `call()` bọc `Promise.resolve(frappe.call)` (dòng 467); `run` bọc `Promise.resolve(fn())` | Đúng (NORM-27) |
| `public/js/procedure_editor/ProcedureCompare.vue:205` | `call()` bọc `Promise.resolve` (dòng 183) | Đúng |
| `public/js/norm_grid/NormGrid.vue:575, 585` | `call()` bọc `Promise.resolve` (dòng 550); `run(fn)` chỉ nhận `this.call`/`this.cls` (đều qua `call`) | Đúng |
| `nc_procedure/doctype/nc_technical_service/nc_technical_service_list.js:150` | `Promise.resolve(dept.set_value(...))` | Đúng |

Không có `.always(`. `frappe.xcall` trả Promise chuẩn, không thuộc diện lỗi. **Chỉ một chỗ phải sửa.**

## 3. Thiết kế sửa — `PriceCompare.vue` (chỉ khối `<script>`)

Chọn cách 1 trong issue (bọc Promise ở gốc), giống NORM-27 (ASM-NORM107-01):

1. `callApi`: `return Promise.resolve(frappe.call({...})).then(...).catch(...)` — giữ nguyên tham số, `silent: true`, `error(r)`, cách dựng thông báo `serverMessage(serverError) || ... || failure`.
2. `load(run)`: cũng bọc `Promise.resolve(frappe.call({...}))` và **`return`** chuỗi (để test chờ được; ASM-NORM107-02). Logic trong `.then`/`.catch` giữ nguyên, kể cả nhánh tự bật CPI lần đầu (NORM-94/97) `return this.load(run)`.
3. `loadScenario(run)`: giữ `.then/.catch/.finally` như hiện có (đúng sau khi `callApi` trả Promise chuẩn). Không đổi hành vi: lỗi tải kịch bản → `scenario = null`, **không** hiện hộp lỗi trang (ASM-NORM107-03).
4. Không sửa tệp nào khác trong `public/js` (mục 2).

Kết quả mong đợi sau sửa:

| Tình huống | `error` | `scenarioLoading` sau khi xong | `scenario` | Console |
| :-- | :-- | :-- | :-- | :-- |
| Mở với `run`, `get_open_scenario` có kịch bản | `""` | `false` | đối tượng kịch bản | không lỗi |
| Mở với `run`, không có kịch bản / API kịch bản lỗi | `""` | `false` | `null` | không lỗi |
| `get_comparison` lỗi thật | thông báo máy chủ hoặc "Không mở được Bàn so sánh giá." | — | — | không lỗi |
| Không tham số `run` | `""` (chỉ `loadRuns`) | `false` | `null` | không lỗi |
| "Kịch bản mới" thành công | `""` | `false` | kịch bản mới | không lỗi; `showScenario = true` |
| Đang chọn một dòng rồi tải lại | `""` | `false` | — | `openDetail` của dòng đang chọn được gọi |

## 4. Test

### 4.1 Test hành vi chạy trong Node (theo tiền lệ NORM-27)

- `normcore/tests/unit/js/price_compare_harness.js`: đọc khối `<script>` thật của `PriceCompare.vue`, `export default` → `return`, dựng `vm` từ `data()` + `methods` (+ `computed` dạng getter nếu cần). `frappe.call` giả lập trả **đối tượng kiểu jQuery Deferred** (then/catch/done/fail, **không có finally**), giống `procedure_editor_harness.js`. Giả `__`, `frappe.confirm` (gọi ngay callback), `frappe.msgprint` (ghi vào danh sách), `frappe.model.can_create`, `normcore.fmt`. Ghi `console.error` và `unhandledRejection` vào `consoleErrors`. Kịch bản (đối số dòng lệnh) → in một dòng JSON `{error, scenarioLoading, scenario, showScenario, selected, detailCalls, msgprints, calls, consoleErrors}`; ném lỗi trong `main` → in `{crash}`.
  - `open_with_scenario`: `run = "TG-2026-018"`, `get_comparison` trả dữ liệu tối thiểu (`run`, `rows`, `cpi.available=false`), `get_open_scenario` trả `{name: "TG-2026-019", change_count: 2, created_on, rows: [], warnings: [], can_create: true}`.
  - `open_no_scenario`: `get_open_scenario` trả `message = null`.
  - `scenario_api_error`: `get_open_scenario` gọi `error()` rồi reject.
  - `comparison_error`: `get_comparison` lỗi với thông báo máy chủ "Lỗi máy chủ".
  - `no_run`: `run = ""`, chạy `mounted()` → chỉ gọi `loadRuns`.
  - `new_scenario`: sau `open_with_scenario`, gọi `newScenario()`.
  - `keep_selected`: `selected` = một `service_cost` có trong `rows`, gọi `load` → `openDetail` được gọi với mã đó.
- `normcore/tests/unit/test_norm107_price_compare_behavior.py` (`unittest`, chạy bằng `pytest`): hàm `run_scenario` như NORM-27 — **thiếu `node` thì `raise AssertionError`, không skip**. Test:

| Test | Kịch bản | Assertion (so khớp tuyệt đối) |
| :-- | :-- | :-- |
| `test_NORM107_mo_co_kich_ban_khong_hop_loi` | open_with_scenario | `error == ""`, `scenarioLoading is False`, `scenario["name"] == "TG-2026-019"`, `consoleErrors == []` |
| `test_NORM107_mo_khong_kich_ban_khong_hop_loi` | open_no_scenario | `error == ""`, `scenarioLoading is False`, `scenario is None`, `consoleErrors == []` |
| `test_NORM107_loi_api_kich_ban_khong_hien_hop_loi` | scenario_api_error | `error == ""`, `scenarioLoading is False`, `scenario is None`, `consoleErrors == []` |
| `test_NORM107_loi_so_sanh_van_bao_loi` | comparison_error | `error == "Lỗi máy chủ"`, `consoleErrors == []` |
| `test_NORM107_khong_tham_so_run` | no_run | `error == ""`, `"get_comparison" not in calls`, `consoleErrors == []` |
| `test_NORM107_kich_ban_moi` | new_scenario | `"create_scenario" in calls`, `showScenario is True`, `scenarioLoading is False`, `msgprints == []`, `consoleErrors == []` |
| `test_NORM107_giu_dong_dang_chon` | keep_selected | `detailCalls == [<mã đã chọn>]`, `error == ""` |

Mọi test này phải **đỏ** trên mã hiện tại (TypeError → `error == "Cannot open the price comparison."` / `msgprints` có lỗi) và xanh sau sửa.

### 4.2 Test tĩnh chống tái phạm

`normcore/tests/unit/test_norm107_deferred_finally.py` — `test_NORM107_khong_finally_tren_deferred`: với mọi tệp `*.vue`, `*.js` dưới `normcore/public/js` có chứa `.finally(`, mọi lần xuất hiện `frappe.call(` / `frappe\n\t*.call(` phải nằm ngay trong `Promise.resolve(` (regex: trong 40 ký tự trước `frappe` có `Promise.resolve(`). Danh sách vi phạm phải `== []`. Trên `develop` hiện tại test này đỏ (PriceCompare.vue: `callApi` và `load`); sau sửa xanh. Không sửa test cũ nào.

### 4.3 Kiểm trình duyệt (QA, staging)

Không có Playwright trong repo; không thêm khung E2E mới (ASM-NORM107-01). QA mở trên staging, đính ảnh: `/app/price-compare?run=TG-2026-018` (issue ghi `/desk/price-compare`, cùng trang `price-compare`), `/app/price-compare` (không `run`), "Xem kịch bản", "Kịch bản mới", và khi mở kịch bản TG-2026-019 dòng "Kịch bản đang mở" vẫn hiện; console không lỗi.

## 5. Tiêu chí nghiệm thu

| # | Điều kiện kiểm được | Test / cách kiểm | Liên quan |
| :-: | :-- | :-- | :-- |
| 1 | Mở với `run` có kịch bản: không hộp cảnh báo, `scenarioLoading` về `false`, không lỗi console | `test_NORM107_mo_co_kich_ban_khong_hop_loi` | FR-BM-001..006 (FEAT-028), FEAT-029 |
| 2 | Mở với `run` không có kịch bản hoặc API kịch bản lỗi: không hộp cảnh báo | `test_NORM107_mo_khong_kich_ban_khong_hop_loi`, `test_NORM107_loi_api_kich_ban_khong_hien_hop_loi` | FEAT-029 |
| 3 | Lỗi thật của `get_comparison` vẫn hiện hộp cảnh báo đúng thông báo | `test_NORM107_loi_so_sanh_van_bao_loi` | FEAT-028 |
| 4 | Không tham số `run`: không hộp cảnh báo, không gọi `get_comparison` | `test_NORM107_khong_tham_so_run` | FEAT-028 |
| 5 | "Kịch bản mới" chạy được, mở panel kịch bản | `test_NORM107_kich_ban_moi` | FEAT-029 |
| 6 | Tải lại giữ dòng đang chọn | `test_NORM107_giu_dong_dang_chon` | FEAT-028 |
| 7 | Không còn `.finally` trên `frappe.call` chưa bọc trong `public/js` | `test_NORM107_khong_finally_tren_deferred` | NORM-27 |
| 8 | Test UI cũ FEAT-028/029, NORM-94/97 vẫn xanh, không sửa | `pytest normcore/tests/unit` | — |
| 9 | Staging: TG-2026-018 và không `run` không có hộp vàng, console sạch; "Xem kịch bản", "Kịch bản mới" chạy; "Kịch bản đang mở" hiện khi mở TG-2026-019 | QA trình duyệt, ảnh chụp | issue NORM-107 |

## 6. Giả định và rủi ro

- ASM-NORM107-01..03: xem `docs/decisions/assumptions/NORM-107.md`.
- Rủi ro: bọc `Promise.resolve` đổi thời điểm callback sang microtask — không ảnh hưởng vì không có mã nào dựa vào `.done/.fail` đồng bộ của Deferred trong `PriceCompare.vue` (đã kiểm: chỉ dùng `then/catch`).
- Rủi ro: harness Node dựng `vm` không qua Vue; computed phụ thuộc DOM (nếu có) phải giả lập tối thiểu, không sửa mã sản phẩm để chiều harness.
