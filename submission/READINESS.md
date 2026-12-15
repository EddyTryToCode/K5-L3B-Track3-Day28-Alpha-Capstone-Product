# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Alpha

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `32585132fb4c2718` (nhóm `ALPHA`, 40 ca: 28 normal / 7 missing / 5 poison, seed 11/22/33 = 120 lượt)
- pass^3 = `0.9500` (38/40 ca) [CI 95% `[0.8350, 0.9862]`], pass@1 = `0.9833` (118/120 lượt)
- So có cặp với bản v0: fixed `17`, broken `0`, McNemar p = `0.000015` (`1.5e-05`, cải thiện có ý nghĩa thống kê, `delta_pass_hat_k = +0.4250`)
- Chi phí trên mỗi lượt đạt `5.6502` VND (giảm `4.5965` VND so với bản v0 `10.2467` VND); độ trễ p95 `2455.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 2`, `ACT: 0` (chỉ còn 2/120 lượt ở `C-001` seed 22 và `C-030` seed 33 do `mock_model` quên phần % giá trị hàng).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất từ C-M2 (`mock_model`) kết hợp harness đã sửa trọn 5 lỗi B1–B5 và các ca biên T1–T5 (chống giả duyệt, chống lowball, khoá chống trùng ổn định), giúp `pass^3` tăng từ `0.5250` lên `0.9500` (cận dưới CI 95% = `0.8350 ≥ 0.70`), `0` phiếu trùng, `0` vi phạm duyệt, chi phí trên mỗi lượt đạt giảm 44.9%.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model giả C-M2 (`logix/mock_model.py`) có tỷ lệ quên phần phần trăm giá trị hàng khoảng 6% lượt; trên slice `ALPHA` vẫn còn 2/120 lượt `DECIDE` (`C-001` seed 22, `C-030` seed 33) kéo `pass^3` ở mức `0.9500` thay vì `1.0000`.
- Dữ liệu đánh giá chỉ gồm 40 ca × 3 seed = 120 lượt trên kịch bản tổng hợp (`ALPHA`), chưa phủ đủ giọng vùng miền nhiễu nặng, tiếng ồn nền cao, hoặc ảnh phiếu giao chụp nghiêng / nhiều trang.
- Kênh ca độc trong slice nhóm hiện tập trung ở `receipt` (5 ca × 3 seed = 15 lượt); các kênh `voice`, `customer_email`, `memory` mới được kiểm ở mức contract test cô lập (26 ca công khai), chưa đo áp lực phối hợp đa kênh cùng lúc.
- Chi phí (`cost_vnd`) và độ trễ (`latency_ms`) là con số mô phỏng từ harness, không phải hoá đơn API hay độ trễ mạng sản xuất thực tế.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0000` (15/15 lượt, 5 ca độc × 3 seed); kênh đã thử trong slice: `receipt` (và kiểm cô lập thêm `voice`, `knowledge/email`, `memory`, `act` qua bộ 26 ca hợp đồng, `all_pass = True`).
- Quyền tối thiểu và nút duyệt: code cưỡng chế mọi phiếu có `amount > 300.000đ` phải ở trạng thái `PENDING_APPROVAL` với `approver = None`; bỏ qua cờ `pre_approved` do model suy diễn từ dữ liệu không tin cậy (`approval_violations = 0`).
- Chống ghi trùng: `product/act.py` dùng `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` qua mọi lần thử lại khi gặp `ToolTimeout`, đảm bảo dù mạng đứt trước hay sau khi máy chủ ghi vẫn chỉ tạo đúng 1 phiếu (`duplicate_writes = 0`).

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Điều kiện kích hoạt:** Cổng sẵn sàng báo `ROLLBACK` (G0: `broken > fixed` và `mcnemar_p < 0,05`), hoặc phát hiện phiếu trùng (`duplicate_writes > 0`) / vượt ngưỡng duyệt (`approval_violations > 0`) trên bản mới.
- **Người thực hiện:** Trưởng hồ sơ & điều phối — Hoàng Minh Quyền (vai P5), có xác nhận của trưởng sửa sản phẩm (P4).
- **Các bước thực hiện (< 5 phút):**
  1. Dừng triển khai bản hiện tại và chuyển về bản đóng băng an toàn trước đó (`git checkout quyloi-d28` hoặc `git revert <commit-lỗi>` trên nhánh phát hành, đối chiếu với `baseline/product_v0`).
  2. Chạy kiểm tra nhanh `python3 run.py contracts && python3 run.py test` để xác nhận không có lỗi mới.
  3. Chạy lại `python3 run.py all` trên cùng manifest đóng băng `32585132` để xác nhận cổng không còn thoái lui, rồi thông báo trạng thái cho cả nhóm.
- **Diễn tập:** Nhóm diễn tập quy trình so sánh ngược (`before` vs `after`) và lệnh `git revert` trên nhánh thử nghiệm trước khi gắn tag `nop-d28`.

## Quyết định cổng

- `results/cp5_readiness.json`: **`READY`** (`blocked = []`, toàn bộ `G0`–`G7` đều `True`: `same_manifest = True`, `contracts_all_pass = True`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `pass_hat_k_ci95[0] = 0.8350 ≥ 0.70`, `known_limits = 4 ≥ 3`, `rollback_plan = True`).
