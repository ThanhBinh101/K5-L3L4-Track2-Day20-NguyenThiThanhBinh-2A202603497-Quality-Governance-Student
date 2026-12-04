# Báo cáo công bố orders

## R1 · Chất lượng và đối soát

Trên dữ liệu tích hợp, Q01 sai 32/4.054 đơn vị và Q02 sai 8/2.000, cả hai tạo `HOLD`; Q03 sai 9/4.252 và Q04 sai 27/4.252 nên cách ly các lần nhận lỗi. Q05 đánh dấu 162/4.090 khóa trùng với `WARN`; Q06 có 60/4.252 lần nhận trễ hoặc lệch thời gian nhưng tỷ lệ đạt 98,59%, vượt ngưỡng 95%, nên vẫn `PASS`. Q05 dùng `WARN` vì trùng khóa là cảnh báo; nếu nâng severity/action lên `ERROR`/`HOLD`, lô sẽ bị giữ thay vì chỉ cảnh báo. Gold được đối soát theo từng nhóm cutoff/ngày/vùng/tiền tệ để lệch giữa nhóm không bị bù trừ bởi tổng lô; ở ca hold, O-1042 có 240.000 VND trong Silver nhưng ứng viên là 480.000 VND, nên con trỏ vẫn ở `gold-prev`.

Nguồn: `results/quality.json`, `results/integration.json`, `results/gate.json`.

## R2 · Nguồn đối chứng

Q01 bắt khóa `O-00073/2` ở `order_events.jsonl#L99`: sự kiện có amount 193.000 VND và status `cancelled`, nhưng khóa này không có dòng trong `payments_ledger.csv`; khóa này không nằm trong danh sách lỗi Q04 nên qua kiểm tra validity. Validity chỉ xác nhận giá trị có dạng nghiệp vụ hợp lệ, không chứng minh số tiền đúng hay giao dịch đã được ghi nhận. Hệ thống thật cần ledger thanh toán chuẩn theo `(order_id, source_seq)` cùng quy tắc đối soát và thời điểm chốt rõ ràng.

Nguồn: `results/quality.json` (integration), `data/integration/order_events.jsonl#L99` và `data/integration/payments_ledger.csv`.

## R3 · Hợp đồng và RACI

JUnit ghi ba ca: đổi tên ở version minor bị `BLOCK / BREAKING_REQUIRES_MAJOR`, major thiếu phê duyệt bị `BLOCK / MISSING_CONSUMER_APPROVAL`, còn major có phê duyệt đúng digest, migration và fixture thì `PASS / MIGRATION_VERIFIED`. Với `status` đổi thành `order_status`, đề xuất phát hành `2.0.0`, giữ hai cột chạy song song trong một chu kỳ chuyển đổi đã thông báo và chỉ gỡ `status` sau khi dashboard, training set và agent xác nhận chuyển xong. Cần đủ phê duyệt từ ba consumer bắt buộc; theo ownership, `orders_owner` là A, `orders_steward` và `platform_custodian` là R, `privacy_officer` là C.

Nguồn: `results/ci/results.xml`, `results/ci/summary.json`, `contracts/ownership.yaml`.

## R4 · Lineage và độ phủ

Run `normalize_orders` có ID `7924f02e-8cad-5692-bb04-7b3993fccb16`; đường tác động là `source.orders/status` → `bronze.order_events/after.status` → `silver.orders/status` → `serving.orders_agent/order_status`. Coverage 2/3 trong deck cho biết đã quan sát hai cạnh downstream nhưng cạnh nguồn tới Bronze còn thiếu, nên tác động tới view là `POSSIBLE_IMPACT`, chưa đủ xác nhận nguồn gốc đầu-cuối. Sự kiện OpenLineage hợp lệ của bước ingest/CDC cần cung cấp cạnh `source.orders/status` → `bronze.order_events/after.status`; lượt full có coverage 3/3 và xác nhận impact.

Nguồn: `results/lineage/deck/events.jsonl`, `results/lineage/deck/impact.json`, `results/lineage/full/impact.json`.

## R5 · Quyền đọc và lưu giữ

Request `req-01` của `agent_north` được allow cho NORTH và chỉ trả email dạng `n***@orders.invalid`; `req-03` yêu cầu SOUTH nên bị deny `REGION_DENIED`, không chạy SQL. Bộ detector đạt precision 1,00 và recall 1,00 trên 78 span của fixture, không có FP/FN trong bộ mẫu; nhãn hợp đồng vẫn là lớp bảo vệ dự phòng nếu giá trị PII khác định dạng detector. Theo Luật 91/2025/QH15 Điều 2 khoản 1, Điều 3 khoản 2–4 và Điều 14, cùng Nghị định 356/2025/NĐ-CP Điều 3 khoản 1, 7, 11 và Điều 9 khoản 2, cần bảo vệ họ tên, email, điện thoại, CCCD và cả mã khách hàng có thể liên kết; view giới hạn cột, lọc vùng, che email và redaction ghi chú nhưng không thay thế kiểm soát lưu trữ nguồn. Đề xuất quarantine tối đa 30 ngày cho đối soát/phát lại rồi xóa an toàn khi hết mục đích; hồ sơ vi phạm thuộc Điều 29 phải giữ tối thiểu 5 năm sau khi khắc phục.

Nguồn: `results/audit.jsonl`, `results/access.json`, `results/pii.json`, `docs/LEGAL_NOTES.md`.
