// Hỏi máy chủ mỗi khi form đổi (chờ 300 ms) hoặc vừa lưu (NORM-115 T62), như ô ước tính của Desk.
import { onBeforeUnmount, onMounted, watch } from "vue";

export function useLive(props, run) {
	let timer = 0;
	let turn = 0;
	const now = async () => {
		const mine = ++turn;
		await run(() => mine === turn);
	};
	onMounted(now);
	onBeforeUnmount(() => (clearTimeout(timer), turn++));
	watch(
		() => [JSON.stringify(props.live || props.doc || null), props.version],
		() => {
			clearTimeout(timer);
			timer = setTimeout(now, 300);
		}
	);
}
