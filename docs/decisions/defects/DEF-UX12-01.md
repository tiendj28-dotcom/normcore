# DEF-UX12-01 — Ba test canh giữ lưới định mức chặn mọi thay đổi SCR-DSK-014

- **Phát hiện bởi**: rà soát bản giao diện 1.2 (AMD-UX12-01), 16/12/2026.
- **Quyết định**: chủ dự án chọn sửa test (16/12/2026), không gộp bằng quyền admin bỏ qua CI.
- **Test liên quan**:
  - `normcore/tests/unit/test_feat_025_ui.py::TestFeat025Ui::test_luoi_va_api_norm_giu_nguyen` (AMD-025-02)
  - `normcore/tests/unit/test_feat_038_ui.py::TestFeat038Ui::test_luoi_va_api_norm_khong_doi`
  - `normcore/tests/unit/test_time_study_ui.py::TestNormSetFormButton::test_luoi_va_api_norm_khong_doi`

## Vấn đề

Ba test so `normcore/public/js/norm_grid/` và `normcore/api/norm.py` với `origin/develop` và đòi không có khác biệt. Chúng được viết để canh rằng FEAT-025, FEAT-038 và NC Time Study không đụng lưới định mức trong lúc làm các FEAT đó. Sau khi các FEAT đã gộp, test vẫn chạy với mọi PR: bất kỳ PR nào sửa lưới định mức (ở đây là bản 1.2 làm lại SCR-DSK-014 theo AMD-UX12-01) đều đỏ trong CI, vì trên PR `origin/develop` chính là nhánh gốc. Test không kiểm hành vi nào; nó chỉ cấm thay đổi tệp.

## Cách sửa

Giữ phần canh `normcore/api/norm.py` (bản 1.2 không đổi API, ADR-010), bỏ thư mục `normcore/public/js/norm_grid/` khỏi danh sách so sánh. Không đổi giá trị mong đợi, không thêm `skip`/`xfail`. Hành vi của lưới định mức vẫn được kiểm bằng các test khác của FEAT-012, FEAT-025, FEAT-038 (quyền ghi, nút theo trạng thái, API whitelisted).

## Ảnh hưởng

Không đổi mã nghiệp vụ, golden hay TC. Sau khi sửa, `pytest normcore/tests/unit normcore/tests/golden` trên nhánh `feat/ux-1.2-giao-dien-toi-gian` không còn lỗi do ba test này.
