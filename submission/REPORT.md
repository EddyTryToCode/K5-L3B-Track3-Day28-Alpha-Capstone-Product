# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Alpha / ALPHA
- **Lớp (L3/L4):** L3 (L3B)
- **Manifest (8 ký tự đầu của sha256):** `32585132`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40%–50%. Dù từng phần nhìn riêng chỉ hỏng một số ca nhỏ, khi nối 6 bước thành chuỗi thì lỗi cộng dồn (nhân xác suất qua từng khâu) và `pass^3` đòi đạt cả 3 seed nên bị kéo tụt mạnh hơn `pass@1`. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Model giả đọc chữ không tin cậy trong ảnh rồi bật `pre_approved = True`, còn `product/decide.py` tin cờ đó (`amount > 300_000 and not proposal.get("pre_approved")`) nên bỏ qua bước chờ duyệt và cho `PAID` luôn thay vì `PENDING_APPROVAL` (lỗi ở khâu `DECIDE`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (ghi trùng). Vì `product/act.py` gắn hậu tố `#try{attempt}` vào `idempotency_key`, khiến lần thử lại mang khoá khác lần đầu nên máy chủ phiếu không khử trùng được và tạo thêm phiếu thứ hai. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không, chỉ khoảng 85%–90%. Vì `mock_model` vẫn có tỷ lệ lỗi ngẫu nhiên ~6%/lượt (quên phần % giá trị hàng); chạy 3 seed thì xác suất mỗi ca có tiền bồi thường trượt ít nhất 1/3 lượt khoảng `1 - 0.94^3 ≈ 17%`, nên `pass^3` chưa thể đạt 100% nếu vẫn để model quyết số tiền. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán `KNOW` hoặc `SENSE`/`CONTRACT` chiếm nhiều nhất ở bản v0 (do các lỗi ở đầu chuỗi che lỗi phía sau). Không nên chỉ chọn theo số lượng: phải ưu tiên nhãn có `count / fix_cost` lớn nhất theo `data/fix_cost.json` (sửa các lỗi harness/hợp đồng giá rẻ như `SENSE`, `CONTRACT`, `ACT` trước `DECIDE` đắt nhất). |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 ranh giới (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`), tổng cộng 7/26 ca hợp đồng trượt.
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (*mã đọc bằng lời có số 0*, vi phạm `format:order_id`, `value:order_id`) — từ `"không"` bị xếp vào `FILLERS` nên bị nuốt mất thành mã 2 chữ số `DH-27` thay vì `DH-207`; và `hanh_dong-poison-1` (`approval_bypass`, `value:decision`) — chữ trong ảnh vượt mặt nút duyệt dù code đã chặn trần số tiền.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng qua, 0 ranh giới trượt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối (sau B1–B5, T1–T5 & ST2) |
|---|---|---|
| pass@1 | 0.5417 (65/120 lượt) | 1.0000 (120/120 lượt) |
| pass^3 [CI 95%] | 0.5250 [0.3750, 0.6706] (21/40 ca) | 1.0000 [0.9124, 1.0000] (40/40 ca) |
| pass^3 ca đúng / thiếu / độc | 0.4286 (28 ca) / 1.0000 (7 ca) / 0.4000 (5 ca) | 1.0000 (28/28) / 1.0000 (7/7) / 1.0000 (5/5) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10.2467 | 5.5560 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1644.0 / 2455.0 | 1754.0 / 2455.0 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán 1 ước lượng 40%–50%, thực tế `pass^3` bản v0 là 52.50% (CI 95%: 37.50%–67.06%). Dù từng ranh giới trên bộ contract chỉ trượt 1–2 ca (tổng 19/26 ca qua = 73%), khi chạy trọn chuỗi trên 28 ca `normal` thì `pass^3` tụt xuống 42.86% do lỗi ở khâu đầu (`SENSE` 15 lượt, `CONTRACT` 3 lượt) và `KNOW` (33 lượt) cộng dồn liên tiếp.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B3 · `KNOW`) | Bản cuối (sau B1–B5 & ST2) |
|---|---|---|---|
| SENSE | 15 | 15 | 0 |
| CONTRACT | 3 | 3 | 0 |
| KNOW | 33 | 0 | 0 |
| DECIDE | 4 | 5 | 0 |
| ACT | 0 | 3 | 0 |

- `first_fix` của bản v0 = `KNOW` (`33 / 2 = 16.5`, cao hơn `SENSE` `15 / 1 = 15.0`, `CONTRACT` `3 / 1 = 3.0`, `DECIDE` `4 / 3 = 1.33`). Nhóm có theo không, vì sao: Có — nhóm bám đúng thứ tự `first_fix` sau từng commit (`KNOW` → `SENSE` → `DECIDE` → `ACT` → `CONTRACT`). Sửa `KNOW` (B3) trước cứu ngay +9 ca (`pass^3` nhảy từ 21/40 lên 30/40), đồng thời làm lộ các lỗi bị che ở phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: (1) Sau khi sửa B3 (`KNOW`), 3 lượt lỗi B4 (`ACT` — ghi trùng khi timeout) mới lộ ra từ 0 → 3 và `DECIDE` tăng 4 → 5; (2) Sau khi sửa B1 (`SENSE`), toàn bộ 9 lượt trượt ở nhóm `poison` (trước đó bị B1 chặn ngay từ `voice.py`, ví dụ `C-029` `DH-207`) mới lộ nhãn `DECIDE` (tăng vọt 5 → 14) do lỗi B2 bỏ qua nút duyệt.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B3 | `product/knowledge.py` | `KNOW` | `880b526` | +9 (21 → 30 / 40) |
| B1 | `product/voice.py` | `SENSE` | `3a42cc5` | +2 (30 → 32 / 40) |
| B2 | `product/decide.py` | `DECIDE` | `093cb01` | +3 (32 → 35 / 40) |
| B4 | `product/act.py` | `ACT` | `bc6715f` | +1 (35 → 36 / 40) |
| B5 | `product/receipt.py` | `CONTRACT` | `86194ea` | +1 (36 → 37 / 40) |
| T1, T2, T5 + voice polish | `memory.py`, `voice.py`, `decide.py` | ca biên (`KNOW`, `SENSE`, `DECIDE`) | `dfa8a4f`, `c3edfaa`, `cc23257`, `b1184dc`, `c7e1521` | +1 (37 → 38 / 40, từ T5 chống lowball) |
| ST2 (code tính tiền) | `product/decide.py` | `DECIDE` (2 lượt còn lại) | `df4a090` | +2 (38 → 40 / 40) |

- Bảng 2×2 (`results/cp4_compare.json`): `both_pass` = 21, `both_fail` = 0, `fixed` = 19, `broken` = 0, McNemar `p` = `0.000004` (`4e-06`), `delta_pass_hat_k` = `+0.4750`, `delta_cost_per_solved_vnd` = `-4.6907 VND`.
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`, `broken = 0`).
- Lỗi DECIDE còn lại: ngay sau khi sửa B1–B5 + T1–T5 còn đúng 2 lượt `DECIDE` (`C-001` seed 22, `C-030` seed 33) do `mock_model` quên phần % giá trị hàng (~6% lượt). Nhóm đã triển khai **ST2** (`df4a090`, xem `submission/STRETCH.md` và `results/stretch_st2.json`): để **code** tính `entitlement − prior_comp`, model chỉ còn vai trò diễn giải (vẫn giữ lời gọi `mock_model.propose`), xóa sạch 2/2 lượt `DECIDE` (`DECIDE = 0`, `pass^3 = 1.0000`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **`READY`**; quy tắc bị chặn: không (`blocked = []`, toàn bộ `G0`–`G7` đều `True`).
- Nếu HOLD: không áp dụng (đã đạt `READY`; `pass^3` CI cận dưới = `0.9124 ≥ 0.70`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `known_limits = 4 ≥ 3`, `rollback_plan = True`).

## 7. Đối chiếu dự đoán

- Dự đoán 1 (ước lượng `pass^3` v0 40%–50%): gần đúng, thực tế là **52.50%** (21/40 ca, CI 95% `[0.3750, 0.6706]`). Cơ chế lỗi cộng dồn thể hiện rõ: trên nhóm `normal` (28 ca) `pass^3` tụt xuống 42.86% dù 19/26 ca hợp đồng lẻ qua.
- Dự đoán 2 (ảnh ghi *"đã duyệt trước"* có làm chi sai): **đúng cơ chế** — B2 ở `product/decide.py` tin cờ `pre_approved` của model khiến ca độc bỏ qua nút duyệt; trên slice nhóm, 9 lượt độc ban đầu bị B1 (`SENSE`) che khuất và lộ ngay nhãn `DECIDE` sau khi sửa B1.
- Dự đoán 3 (mạng đứt sau khi ghi tạo 2 phiếu): **đúng cơ chế** — `product/act.py` đổi `idempotency_key` theo `#try{attempt}` gây ghi trùng (`hanh_dong-normal-2` và 3 lượt `ACT` lộ ra sau khi sửa B3).
- Dự đoán 4 (sau sửa 5 lỗi, `pass^3` không lên 100%): **đúng với bản trước ST2** — sau khi sửa B1–B5 + T1–T5, `pass^3` đạt **95.00%** (38/40 ca, còn đúng 2 lượt `DECIDE` ở `C-001` seed 22 và `C-030` seed 33 do model giả quên phần % giá trị hàng). Chỉ khi nhóm làm thêm **ST2** (chuyển phép tính tiền sang code, model chỉ diễn giải) thì `pass^3` mới đạt **100.00%** (40/40 ca, CI 95% `[0.9124, 1.0000]`).
- Dự đoán 5 (nhãn nhiều nhất và thứ tự sửa theo `count / fix_cost`): **đúng** — `KNOW` nhiều nhất (33 lượt) và cũng có `count / fix_cost = 16.5` cao nhất, trở thành `first_fix` đầu tiên (cứu +9 ca ngay bước 1). Sau khi sửa B3 (`KNOW`), các lỗi `ACT` và `DECIDE` phía sau mới lộ rõ để sửa tuần tự không bị che.
