"""Gắn mã phiên bản vào đường dẫn JS/CSS nạp qua hooks. Python thuần, hooks.py nạp ở cuối tệp.

nginx cho trình duyệt giữ /assets/ tới một năm, mà tệp thường (không phải *.bundle.*) có tên cố định, nên sau
khi cập nhật người dùng vẫn chạy bản cũ. Mã lấy từ nội dung tệp: tệp đổi thì đường dẫn đổi, tệp không đổi thì
trình duyệt dùng tiếp bản đã lưu. Tệp *.bundle.* đã có mã trong tên khi build nên giữ nguyên.
"""

import hashlib
from pathlib import Path

PREFIX = "/assets/normcore/"
PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"


def versioned(path: str, public_dir=None) -> str:
	if not path.startswith(PREFIX) or "?" in path:
		return path
	file = Path(public_dir or PUBLIC_DIR) / path[len(PREFIX) :]
	if not file.is_file():
		return path
	return f"{path}?v={hashlib.sha256(file.read_bytes()).hexdigest()[:10]}"
