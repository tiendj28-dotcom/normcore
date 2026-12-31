// Chạy mã thật của giao diện /nc trong Node, không cần Vue hay trình duyệt (NORM-115 T70).
// Tệp .js và khối <script> của .vue được nạp nguyên văn; `vue` thay bằng bản tối giản, component con thay bằng {}.
const fs = require("fs");
const path = require("path");

const APP = path.resolve(__dirname, "../../../public/js/nc_app");
const mounted = [];
const unmounted = [];
const watchers = [];
const valueOf = (src) => (typeof src === "function" ? src() : src && src.__ref ? src.value : src);
const vue = {
	ref: (v) => ({ __ref: true, value: v }),
	reactive: (o) => o,
	computed: (g) => ({ __ref: true, get value() { return g(); } }), // tính lại mỗi lần đọc
	watch(src, fn, opt) {
		const get = () => (Array.isArray(src) ? src.map(valueOf) : valueOf(src));
		const w = { get, fn, last: JSON.stringify(get()) };
		watchers.push(w);
		if (opt && opt.immediate) fn(get(), undefined);
	},
	onMounted: (f) => mounted.push(f),
	onBeforeUnmount: (f) => unmounted.push(f),
	onUnmounted: (f) => unmounted.push(f),
	nextTick: () => Promise.resolve(),
};

// Chạy các `watch` có giá trị đổi, như một nhịp cập nhật của Vue.
function flush() {
	for (const w of watchers) {
		const now = JSON.stringify(w.get());
		if (now === w.last) continue;
		w.last = now;
		w.fn(w.get());
	}
}

const cache = {};
function load(file, stubs = {}) {
	const full = path.resolve(APP, file);
	const key = path.relative(APP, full).split(path.sep).join("/");
	if (stubs[key]) return stubs[key];
	if (cache[full]) return cache[full];
	let src = fs.readFileSync(full, "utf8");
	if (full.endsWith(".vue")) src = src.match(/<script>([\s\S]*?)<\/script>/)[1];
	const out = (cache[full] = {});
	const names = [];
	src = src
		.replace(/^import\s+([\s\S]*?)\s+from\s+"([^"]+)";/gm, (_, what, from) => {
			const target = what.startsWith("{") ? what.replace(/\s+as\s+/g, ": ") : "{ default: " + what + " }";
			return `const ${target} = __import(${JSON.stringify(from)});`;
		})
		.replace(/^export default/m, "__out.default =")
		.replace(/^export (async function|function|const|let) (\w+)/gm, (_, kind, name) => (names.push(name), `${kind} ${name}`));
	src += "\n" + names.map((n) => `Object.defineProperty(__out, "${n}", { get: () => ${n}, enumerable: true });`).join("\n");
	const from = (spec) => {
		if (spec === "vue") return vue;
		const rel = path.relative(APP, path.resolve(path.dirname(full), spec)).split(path.sep).join("/");
		if (stubs[rel]) return stubs[rel];
		return spec.endsWith(".vue") ? { default: {} } : load(rel, stubs);
	};
	new Function("__out", "__import", src)(out, from);
	return out;
}

module.exports = { APP, load, vue, flush, mount: () => mounted.splice(0).forEach((f) => f()), unmount: () => unmounted.splice(0).forEach((f) => f()) };
