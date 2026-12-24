# Bảng chấm hai bot Vietlott (thử song song 24/12/2026 – 23/01/2027, 30 ngày)

Chấm khả năng **TILAS Luck (B) thay được DQT Vietlott (A)**, không chấm may rủi trúng thưởng.
Tiêu chí của A không quan sát được thì ghi N/A, không cho 0 điểm. Hai bot chỉ so trên phần quan sát chung.

| # | Tiêu chí | Điểm | Đo bằng |
|---|---|---:|---|
| 1 | Độ tin cậy: chạy đủ mọi kỳ, lỗi được báo (không im lặng) | 25 | `audit.jsonl` có đủ mọi kỳ quay; lịch sử chạy GitHub Actions; tin ERROR trên Telegram; với A: có tin mỗi ngày quay không |
| 2 | Chính xác: jackpot, kết quả, ngày, mã kỳ | 20 | So `audit.jsonl` với trang kết quả chính thức (mẫu ≥5 kỳ mỗi trò); với A: số jackpot trong tin |
| 3 | Quyết định mua/không mua đúng luật | 20 | Mỗi kỳ: jackpot so ngưỡng (Mega 65/100, Power 257/280) ra đúng `decision`; A và B cùng kết luận? kỳ lệch thì ai đúng |
| 4 | Giả lập nhánh mua, nhắc mua, trần ngân sách | 20 | `selftest.py` chạy mỗi lần (18 tình huống: dưới/bằng/trên ngưỡng, nổ giải, hết ngân sách, nhắc 15:31, dò giải, chạy trùng, thiếu dữ liệu) |
| 5 | Mức làm phiền, độ hữu ích | 10 | Số tin/tuần mỗi bot; tỉ lệ tin có việc cần làm |
| 6 | Truy vết, phục hồi | 5 | Có nhật ký từng kỳ, chạy lại không báo trùng, sửa được khi nguồn đổi |
| | **Tổng** | **100** | |

**Điều kiện tắt A** (B phải đạt tất cả):
- ≥ 90/100 điểm.
- 100% kỳ quay trong 30 ngày có trong `audit.jsonl`, không bỏ sót âm thầm.
- Không sai quyết định mua, không vượt ngân sách.
- 100% tình huống giả lập đạt (self-test xanh ở mọi lần chạy).
- Không còn chức năng thiết yếu của A mà B chưa thay được.

Đạt thì Ti tắt A, giữ khả năng bật lại A thêm 30 ngày.
Vé ma (1 dãy mỗi kỳ, không gửi, tự dò) chỉ để kiểm khâu chọn số và dò giải, **không** cộng điểm theo số lần trúng.
Kiểm thử ngược 10 năm (`backtest-report.md`) dùng để thẩm định chiến lược, tách khỏi điểm vận hành.
