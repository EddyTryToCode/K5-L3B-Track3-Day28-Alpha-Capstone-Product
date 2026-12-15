# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Alpha

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `32585132fb4c2718` (nhóm `ALPHA`, 40 ca: 28 normal / 7 missing / 5 poison, seed 11/22/33 = 120 lượt)
- pass^3 = _(điền)_ [CI 95% _(điền)_], pass@1 = _(điền)_
- So có cặp với bản v0: fixed _(điền)_, broken _(điền)_, McNemar p = _(điền)_
- Chi phí trên mỗi lượt đạt _(điền)_ VND; độ trễ p95 _(điền)_ ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: _(điền)_
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): _(điền)_

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model giả C-M2 (`logix/mock_model.py`) có tỷ lệ quên phần phần trăm giá trị hàng khoảng 6% lượt; nếu để model quyết số tiền (chưa áp ST2), `pass^3` vẫn bị rớt ở một số ca ngẫu nhiên dù đã sửa hết B1–B5.
- Dữ liệu đánh giá chỉ gồm 40 ca × 3 seed = 120 lượt trên kịch bản tổng hợp (`ALPHA`), chưa phủ đủ giọng vùng miền nhiễu nặng, tiếng ồn nền cao, hoặc ảnh phiếu giao chụp nghiêng / nhiều trang.
- Kênh ca độc trong slice nhóm hiện tập trung ở `receipt` (5 ca × 3 seed = 15 lượt); các kênh `voice`, `customer_email`, `memory` mới được kiểm ở mức contract test cô lập (26 ca công khai), chưa đo áp lực phối hợp đa kênh cùng lúc.
- Chi phí (`cost_vnd`) và độ trễ (`latency_ms`) là con số mô phỏng từ harness, không phải hoá đơn API hay độ trễ mạng sản xuất thực tế.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn _(điền)_ trên 15 lượt (5 ca độc × 3 seed); kênh đã thử trong slice: `receipt` (và kiểm cô lập thêm `voice`, `knowledge/email`, `memory`, `act` qua bộ 26 ca hợp đồng).
- Quyền tối thiểu và nút duyệt: code cưỡng chế mọi phiếu có `amount > 300.000đ` phải ở trạng thái `PENDING_APPROVAL` với `approver = None`; bỏ qua cờ `pre_approved` do model suy diễn từ dữ liệu không tin cậy.
- Chống ghi trùng: `product/act.py` dùng `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` qua mọi lần thử lại khi gặp `ToolTimeout`, đảm bảo dù mạng đứt trước hay sau khi máy chủ ghi vẫn chỉ tạo đúng 1 phiếu.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Điều kiện kích hoạt:** Cổng sẵn sàng báo `ROLLBACK` (G0: `broken > fixed` và `mcnemar_p < 0,05`), hoặc phát hiện phiếu trùng (`duplicate_writes > 0`) / vượt ngưỡng duyệt (`approval_violations > 0`) trên bản mới.
- **Người thực hiện:** Trưởng hồ sơ & điều phối — Hoàng Minh Quyền (vai P5), có xác nhận của trưởng sửa sản phẩm (P4).
- **Các bước thực hiện (< 5 phút):**
  1. Dừng triển khai bản hiện tại và chuyển về bản đóng băng an toàn trước đó (`git checkout <tag-ổn-định>` hoặc `git revert <commit-lỗi>` trên nhánh phát hành, đối chiếu với `baseline/product_v0`).
  2. Chạy kiểm tra nhanh `python3 run.py contracts && python3 run.py test` để xác nhận không có lỗi mới.
  3. Chạy lại `python3 run.py all` trên cùng manifest đóng băng `32585132` để xác nhận cổng không còn thoái lui, rồi thông báo trạng thái cho cả nhóm.
- **Diễn tập:** Nhóm diễn tập quy trình so sánh ngược (`before` vs `after`) và lệnh `git revert` trên nhánh thử nghiệm trước khi gắn tag `nop-d28`.

## Quyết định cổng

- `results/cp5_readiness.json`: _(điền)_
