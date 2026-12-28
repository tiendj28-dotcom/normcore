import { createApp } from "vue";
import NcApp from "./NcApp.vue";

// Gắn ứng dụng /nc vào trang web nc.html (NORM-114, AMD-NORM114-01). Điều hướng bằng hash #<mã màn hình>.
const mount = document.getElementById("nc-app");
if (mount) {
	document.documentElement.lang = "vi";
	createApp(NcApp).mount(mount);
}
