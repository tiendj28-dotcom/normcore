// Dịch chuỗi giao diện: tra bảng do nc.py nạp vào window.nc_boot.messages (ASM-NORM114-05).
export const __ = (s, args) => {
	const table = (window.nc_boot && window.nc_boot.messages) || {};
	let out = table[s] || s;
	(args || []).forEach((a, i) => {
		out = out.split("{" + i + "}").join(a);
	});
	return out;
};
