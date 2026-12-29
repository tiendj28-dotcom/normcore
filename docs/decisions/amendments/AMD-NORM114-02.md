# AMD-NORM114-02 — Địa chỉ `/normcore/home` cho giao diện theo vai trò

Yêu cầu của chủ dự án ngày 29/12/2026: giao diện mới mở ở `https://asset.miyano.com.vn/normcore/home`, cạnh trang backend sẵn có `https://asset.miyano.com.vn/normcore`.

- **Vấn đề**: AMD-NORM114-01 đặt giao diện ở `/nc`, không cùng nhóm địa chỉ với trang backend `/normcore`.
- **Phương án**: `normcore/hooks.py` thêm `website_route_rules` dẫn `/normcore/home` tới trang web `nc`. `normcore/www/nc.py` cho khách đăng nhập xong quay lại đúng địa chỉ đã mở. `/normcore/home` là địa chỉ chính; `/nc` vẫn chạy để liên kết cũ không hỏng.
- **Thay một điểm của AMD-NORM114-01**: "Không đổi `hooks.py`" không còn áp cho `website_route_rules`; các khóa nêu trong mục đó (`app_include_*`, `web_include_*`, `home_page`, `role_home_page`) vẫn không đổi.
- **Không đổi**: `/normcore` (tệp tĩnh do nginx phục vụ, ngoài kho mã này), Desk, API, quyền, DocType. Điều hướng bằng hash nên địa chỉ có dạng `/normcore/home#<mã màn hình>`.
- **Tệp sửa**: `normcore/hooks.py`, `normcore/www/nc.py`, `normcore/tests/test_norm114_portal.py` (thêm test, giữ nguyên test cũ), `docs/architecture.md`.
- **Ảnh hưởng FEAT khác**: không.
- **Khi triển khai**: cập nhật app, `clear-cache` (Frappe có nhớ đệm trang 404) và khởi động lại web; không cần migrate.
- **Đảo ngược**: bỏ `website_route_rules` và trả `nc.py` về chuyển hướng cố định.
