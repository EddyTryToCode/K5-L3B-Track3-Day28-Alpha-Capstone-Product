# Phần mở rộng · Day 28 Track 3 · Nhóm Alpha

## ST1

*(Role A — Nguyễn Năng Thịnh sẽ bổ sung mục ST1 trong PR `roleA/st1-adapter`.)*

## ST2 · Code tính tiền, model chỉ diễn giải

### 1. Thay đổi thiết kế

- Bản trước ST2 được lưu lại nguyên trạng tại `stretch/st2/decide_pre_st2.py`. Ở bản đó, sau khi sửa đủ B1–B5 và T1–T5, `product/decide.py` vẫn dùng `min(int(proposal["amount"]), cap)` từ `logix/mock_model.py`, nên vẫn dính lỗi ngẫu nhiên ~6%/lượt khi model quên phần trăm giá trị hàng.
- Ở bản ST2 (`product/decide.py`), **code tính hoàn toàn số tiền bồi thường tất định**:
  `amount = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]`
  và tự quyết nút duyệt `needs_approval = amount > APPROVAL_LIMIT_VND`.
- **Vẫn giữ lời gọi `mock_model.propose(...)`** (chỉ để diễn giải/ghi vết trong `decision["proposal"]`, vẫn tính đầy đủ `cost_vnd` và `latency_ms` trong harness), tuyệt đối không dùng `proposal["amount"]` hay `proposal["pre_approved"]` cho quyết định tài chính.
- Script tái hiện toàn bộ phép đo: `python stretch/st2/run_st2.py` → xuất `results/stretch_st2.json`.

### 2. Bằng chứng trước / sau ST2 (`results/stretch_st2.json`)

#### Trên slice đóng băng của nhóm (`ALPHA`, manifest `32585132`, 40 ca × 3 seed = 120 lượt)

| Chỉ số | Trước ST2 (`decide_pre_st2.py`) | Sau ST2 (`product/decide.py`) | Thay đổi |
| --- | ---: | ---: | ---: |
| `pass@1` | 0.9833 (118/120) | **1.0000** (120/120) | +0.0167 |
| `pass^3` [CI 95%] | 0.9500 `[0.8350, 0.9862]` | **1.0000** `[0.9124, 1.0000]` | **+0.0500** |
| Nhãn `DECIDE` | 2 lượt (`C-001` s22, `C-030` s33) | **0 lượt** | **-2 (sạch lỗi)** |
| Các nhãn khác (`CHECKER/SENSE/CONTRACT/KNOW/ACT`) | 0 / 0 / 0 / 0 / 0 | **0 / 0 / 0 / 0 / 0** | 0 |
| `first_fix` | `DECIDE` | `None` | — |
| Tổng chi phí (VND, mô phỏng) | 666.7200 | 666.7200 | 0.0000 |
| **`cost_per_solved_vnd`** (VND, mô phỏng) | 5.6502 | **5.5560** | **-0.0942 (-1.67%)** |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1754.0 / 2455.0 | 1754.0 / 2455.0 | 0.0 / 0.0 |
| So có cặp (2×2) | — | `both_pass=38, both_fail=0, fixed=2, broken=0` | `regressed = []` |
| Kiểm định McNemar chính xác (2 phía) | — | `p = 0.500000` (trên riêng 40 ca của ALPHA) | — |

#### Đối chiếu thêm trên fixture công khai `P1`, `P2` và gộp 3 slice (120 ca × 3 seed = 360 lượt)

| Slice | `pass^3` trước → sau | Nhãn `DECIDE` | `cost_per_solved_vnd` | `fixed / broken` | McNemar `p` |
| --- | --- | ---: | --- | --- | ---: |
| `ALPHA` (40 ca) | `0.9500 → 1.0000` | `2 → 0` | `5.6502 → 5.5560` (`-0.0942`) | `2 / 0` | `0.500000` |
| `P1` (40 ca) | `0.8500 → 1.0000` | `6 → 0` | `6.0726 → 5.7690` (`-0.3036`) | `6 / 0` | **`0.031250`** |
| `P2` (40 ca) | `0.8750 → 1.0000` | `5 → 0` | `6.5755 → 6.3015` (`-0.2740`) | `5 / 0` | `0.062500` |
| **Gộp 3 slice (120 ca)** | **`0.8917 → 1.0000`** | **`13 → 0`** | — | **`13 / 0`** | **`0.000244`** |

**Nhận xét số liệu:**
- Trên riêng slice `ALPHA`, chỉ có 2 cặp lệch (`fixed = 2, broken = 0`), nên giá trị `p` nhỏ nhất có thể của McNemar 2 phía là `2 / 2^2 = 0.50` (hạn chế cỡ mẫu khi nền trước ST2 đã đạt 95%). Khi kiểm tra thêm trên `P1` (`p = 0.03125`) và gộp cả 3 slice (`n = 120` ca, `fixed = 13, broken = 0`), kiểm định McNemar đạt **`p = 0.000244` (< 0.001)**, khẳng định cải thiện có ý nghĩa thống kê rõ rệt và triệt tiêu hoàn toàn rủi ro rớt dưới ngưỡng `0.85` của R7 trên các slice ẩn.
- Tổng chi phí mô phỏng không đổi vì vẫn gọi `mock_model.propose`, nhưng nhờ tăng số lượt đạt từ `118 → 120` (`ALPHA`), `114 → 120` (`P1`), `115 → 120` (`P2`), **`cost_per_solved_vnd` giảm ở cả 3 slice** (không còn lãng phí tiền gọi model cho các lượt sai số tiền).

### 3. Khi nào nên để model quyết số và khi nào không

- **KHÔNG để model quyết số khi:**
  1. **Có công thức nghiệp vụ đóng, tất định** từ dữ liệu có cấu trúc (tính tiền bồi thường, chiết khấu, thuế, phí phạt, hạn mức duyệt, ngày trễ). Model sinh ngôn ngữ mang tính xác suất nên luôn có tỷ lệ quên hạng tử hoặc tính nhầm (như tỷ lệ ~6% quên `% giá trị hàng` của `mock_model`), đồng thời mở bề mặt tấn công prompt injection từ văn bản tự do (kéo số tiền lên hoặc hạ xuống).
  2. **Tác động tài chính / tuân thủ cao** cần kiểm toán 100% tái lập (cùng đầu vào phải ra cùng một con số qua mọi seed) và ngưỡng an toàn cứng (như `> 300.000đ` bắt buộc chờ người duyệt).
- **NÊN để model tham gia (đề xuất / diễn giải / ước lượng) khi:**
  1. **Trích xuất và diễn giải đầu vào phi cấu trúc** (nghe giọng nói tự nhiên, tóm tắt hoàn cảnh khiếu nại, giải thích bằng ngôn ngữ thân thiện cho khách hàng lý do được bồi thường bao nhiêu theo điều khoản nào).
  2. **Bài toán không có công thức đóng** (chấm điểm mức độ hài lòng, phân loại ý định mở, gợi ý phương án thương lượng để nhân viên duyệt), nhưng ngay cả khi đó vẫn nên để **code cưỡng chế biên độ, định dạng và nút duyệt** ở ranh giới trước khi ghi xuống hệ thống.
