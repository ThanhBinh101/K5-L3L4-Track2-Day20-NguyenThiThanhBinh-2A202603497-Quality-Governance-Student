# Phản tư kỹ thuật

| Nội dung | Ghi nhận |
|---|---|
| Một quyết định kỹ thuật đã đổi sau phép kiểm. Ghi tên phép kiểm và thay đổi. | Test `test_deck_case_coverage_2_of_3_possible_impact` cho thấy khóa impact phải ở dạng `dataset/field`; tôi bỏ namespace OpenLineage khỏi khóa để khớp contract và phân biệt impact possible/confirmed đúng. |
| Một giới hạn còn lại và tình huống ảnh hưởng đến kết quả. | Detector PII dựa trên biểu thức định dạng nên có thể bỏ sót số viết sai chuẩn, dữ liệu bị tách bởi ký tự lạ hoặc định danh chưa có trong bộ mẫu; dữ liệu thật cần thêm kiểm soát theo schema và rà soát chính sách. |
| Mức dùng AI theo RULES, công cụ và phần đã dùng nếu có, cùng cách tự kiểm. | Có dùng OpenAI Codex để hỗ trợ viết/sửa CP1–CP5, SQL, workflow và báo cáo. Tôi kiểm bằng `python run.py test` (88 passed, 26 skipped), `python run.py all`, `python evaluate.py` và đối chiếu các kết quả sinh trong `results/`; evaluator đạt 85/85 điểm D. |
