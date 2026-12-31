// Bản ghi → màn hình /nc mà người dùng mở được (NORM-115 C9, T9). Không có vai phù hợp thì trả "".
// Màn mở thêm theo quyền (boot.screens, NORM-115 T62) được tính như màn của vai đang có.
const boot = () => (window.nc_boot || {}).boot || {};
const keys = () => new Set((boot().personas || []).map((p) => p.key));
const extras = () => new Set((boot().screens || []).map((s) => s.id));

// Người đang dùng mở được màn này không: ẩn liên kết dẫn vào chỗ họ không có quyền.
export const canOpen = (id) => !!boot().read_only || keys().has(id.split(".")[0]) || extras().has(id);

// Màn theo trạng thái chỉ áp cho đúng loại bản ghi: "Nháp" có ở cả bộ định mức và lần tính giá (N6).
const BY_STATE = {
	"NC Clinical Procedure": { "Nháp": ["bs.soan", "tk.xem"], "Chờ trưởng khoa duyệt": ["tk.xem"], "Chờ hội đồng thẩm định": ["hd.xem"], "Chờ ban hành": ["gd.xem"] },
	"NC Price Proposal": { "Chờ khoa xác nhận": ["tk.pa"], "Chờ phê duyệt": ["gd.pa"], "Đã duyệt nội bộ, chờ trình": ["tc.gia.pa"] },
};
const BY_DOCTYPE = {
	"NC Clinical Procedure": ["bs.soan", "tk.xem", "gd.xem", "hd.xem", "bs.xem"],
	"NC Norm Set": ["bs.dm", "tk.dm", "xn.dm", "tc.dm"],
	"NC Costing Run": ["tc.tg.kq"],
	"NC Price Proposal": ["tc.gia.pa", "gd.pa", "tk.pa"],
	"NC Service Cost": ["tc.tg.gt", "tk.gt", "ks.gt"],
	"NC Technical Service": ["bs.moi", "vb.dm"],
	"NC Legal Document": ["vb.tv"],
	"NC Legal Section": ["vb.tv/muc:"],
	"NC Test System": ["xn.ht"],
	"NC EQA Program": ["xn.nk"],
	"NC Norm Template": ["qt.mau"],
	"NC Item": ["nl.mh"],
	"NC Item Price": ["nl.mh/gia:"],
	"NC Equipment": ["nl.tb"],
	"NC Room": ["nl.tb/phong:"],
	"NC Costing Parameter Set": ["tc.dv.ts"],
	"NC Allowance Rate Set": ["tc.dv.ts/pc:", "qt.dm/pc:"],
	"NC Accounting Import": ["tc.dv.kt"],
	"NC Equipment Compliance": ["nl.hs"],
	"NC Benchmark Price": ["tc.gia.tc", "tv.gtc"],
};

export function screenOf(doctype, name, state) {
	const have = keys();
	const more = extras();
	if (doctype === "NC Procedure Change Request") return have.has("tk") ? "#tk.rs/yc:" + encodeURIComponent(name) : "";
	const all = [...((BY_STATE[doctype] || {})[state] || []), ...(BY_DOCTYPE[doctype] || [])];
	const hit = all.find((s) => have.has(s.split(".")[0])) || all.find((s) => more.has(s.split("/")[0]) || (s === "bs.xem" && more.has("bs.ds")));
	return hit ? "#" + hit + (hit.includes("/") ? "" : "/") + encodeURIComponent(name) : "";
}
// Mọi loại bản ghi khác mở ở màn "Dữ liệu" (NORM-115 T62).
export const recordOf = (doctype, name, state) => screenOf(doctype, name, state) || "#du-lieu/" + encodeURIComponent(doctype) + "/" + encodeURIComponent(name);

// Việc chờ thuộc vai nào: theo trạng thái của bản ghi, không theo người (C9).
export const personaOf = (state) => ((Object.values(BY_STATE).map((m) => m[state]).find(Boolean) || [""])[0] || "").split(".")[0];
