# DEF-NORM94-01 — Nền tảng Frappe v16: tài liệu chỉ đọc và CI còn ghi v15

- **Phát hiện bởi**: BA, NORM-94 (biên bản nghiệm thu, H-02). Không chặn NORM-94: mã sửa để chạy được cả v15 và v16.
- **Người sửa**: người vận hành / chủ dự án. Agent không sửa các tệp dưới đây (chỉ đọc, `.claude/hooks/guard.py`).
- **Căn cứ**: chủ dự án quyết ngày 01/12/2026 (biên bản đính kèm NORM-94, mục 2.2 H-02): "chấp nhận Frappe v16 như đang chạy, không cài lại v15". CF-005.

| Tệp | Hiện tại | Đề nghị sửa |
| :-- | :-- | :-- |
| `docs/srs.md` NFR-CMP-001 | "Chạy trên Frappe Framework v15, không cần ERPNext; …" | "Chạy trên Frappe Framework v16 (chấp nhận ngày 01/12/2026), không cần ERPNext; …" |
| `CLAUDE.md` mục 1, tiêu đề mục 4 | "Frappe Framework v15", "Quy ước kỹ thuật Frappe v15" | v16 |
| `.github/workflows/ci.yml:89` | `bench init --frappe-branch version-15` | `version-16` (và phiên bản Python/Node v16 yêu cầu) |
| Bench dev dùng chung (`$BENCH_DIR`), preview, staging | v15 (bench dev) | Cùng phiên bản với site nghiệm thu |

Sau khi đổi CI: chạy lại toàn bộ `bench run-tests --app normcore` trên v16; lỗi chỉ có ở v16 mở issue sửa riêng. `docs/architecture.md` ADR-001 không ghi số phiên bản (chỉ có ràng buộc C-01 ở mục 2): sửa C-01 qua AMD khi người đã sửa NFR-CMP-001.
