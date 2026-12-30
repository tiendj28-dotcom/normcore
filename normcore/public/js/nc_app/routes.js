// Bản ghi → màn hình /nc mà người dùng mở được (NORM-115 C9, T9). Không có vai phù hợp thì trả "".
const keys = () => new Set((((window.nc_boot || {}).boot || {}).personas || []).map((p) => p.key));

const BY_STATE = {
	"Nháp": ["bs.soan", "tk.xem"],
	"Chờ trưởng khoa duyệt": ["tk.xem"],
	"Chờ hội đồng thẩm định": ["hd.xem"],
	"Chờ ban hành": ["gd.xem"],
	"Chờ khoa xác nhận": ["tk.pa"],
	"Chờ phê duyệt": ["gd.pa"],
	"Đã duyệt nội bộ, chờ trình": ["tc.gia.pa"],
};
const BY_DOCTYPE = {
	"NC Clinical Procedure": ["bs.soan", "tk.xem", "gd.xem", "hd.xem"],
	"NC Norm Set": ["bs.dm", "tk.dm", "xn.dm"],
	"NC Costing Run": ["tc.tg.kq"],
	"NC Price Proposal": ["tc.gia.pa", "gd.pa", "tk.pa"],
	"NC Service Cost": ["tc.tg.gt", "tk.gt", "ks.gt"],
	"NC Technical Service": ["bs.moi", "vb.dm"],
	"NC Legal Document": ["vb.tv"],
	"NC Accounting Import": ["tc.dv.kt"],
	"NC Equipment Compliance": ["nl.hs"],
	"NC Benchmark Price": ["tc.gia.tc", "tv.gtc"],
};

export function screenOf(doctype, name, state) {
	const have = keys();
	if (doctype === "NC Procedure Change Request") return have.has("tk") ? "#tk.rs/yc:" + encodeURIComponent(name) : "";
	const all = [...((state && BY_STATE[state]) || []), ...(BY_DOCTYPE[doctype] || [])];
	const hit = all.find((s) => have.has(s.split(".")[0]));
	return hit ? "#" + hit + "/" + encodeURIComponent(name) : "";
}

// Việc chờ thuộc vai nào: theo trạng thái của bản ghi, không theo người (C9).
export const personaOf = (state) => ((BY_STATE[state] || [""])[0] || "").split(".")[0];
