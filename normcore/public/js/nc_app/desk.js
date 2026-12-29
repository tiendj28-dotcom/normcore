// Liên kết sang trang quản trị (Desk). Gốc địa chỉ lấy từ boot (AMD-NORM115-02 mục 3): /app (v15) hoặc /desk (v16).
const slugOf = (doctype) => String(doctype).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

export function deskBase() {
	const base = (window.nc_boot && window.nc_boot.desk_base) || "/app";
	return base.replace(/\/+$/, "");
}

// deskUrl("NC Clinical Procedure", "QT-...") → "/desk/nc-clinical-procedure/QT-..."; không có tên thì mở danh sách.
export function deskUrl(doctype, name) {
	const path = deskBase() + "/" + slugOf(doctype);
	return name ? path + "/" + encodeURIComponent(name) : path;
}

// Từ slug dựng sẵn ("nc-service-cost") hoặc đường dẫn cũ "/app/...".
export function deskUrlFromSlug(slug, name) {
	const path = deskBase() + "/" + slug;
	return name ? path + "/" + encodeURIComponent(name) : path;
}
