# Sổ giả thuyết Vietlott Lab

Quy tắc: ghi đề cương và ngưỡng TRƯỚC khi xem kết quả; ghi cả kết quả âm tính; dự báo đã khóa thì không sửa. "z" là số độ lệch chuẩn so với ngẫu nhiên.

| # | Giả thuyết | Cách kiểm | Kết quả (01/01/2027) | Trạng thái |
|---|---|---|---|---|
| 1 | Bóng hoặc số bị lệch | 16 phép thử tần suất, cặp, tổng, khoảng lặp | không phép nào vượt ngưỡng | theo dõi |
| 2 | Kỳ sau phụ thuộc kỳ trước | 50 phép thử, trễ 1–10 kỳ | không vượt ngưỡng | theo dõi |
| 3 | Phần mềm yếu, gieo seed theo giờ quay | MSVC, glibc, Java, mọi giây trong ngày quay, 1.443 kỳ Power | 0 khớp | chạy mỗi kỳ |
| 4 | Phần mềm chạy một mạch từ kỳ Power #1 | quét đủ 2^32 seed, 3 bộ, 2 cách rút | 0 khớp | loại |
| 5 | Kết quả bị dùng lại | tìm kỳ trùng ≥5 số hoặc trùng cả 7 bóng | #1420/#1425 trùng 7 bóng, #647/#993 trùng 6 số | theo dõi, chờ lặp lại |
| 6 | Có phương pháp đoán hơn ngẫu nhiên | 20 phương pháp, chấm lùi từ kỳ 200 và chấm thật | z cao nhất 2,34 trong 40 lần thử, chưa vượt ngưỡng 3,5 | chạy mỗi kỳ |
| 7 | Nhà cái giữ jackpot (nổ ít hơn mức vé bán cho phép) | số vé ước từ số giải ba; giải nhì, giải nhất khớp trong 1,1% | vé trúng jackpot: Mega 189/209, Power 63/73; gộp thấp hơn khoảng 11%, z ≈ -1,8 | CHƯA đủ mạnh, theo dõi |
| 8 | Nhà cái né số nhiều người chọn | độ phổ biến từng số suy từ số giải ba, tách mẫu chéo | Mega z = -1,35; Power z = -0,81 | chưa đủ mạnh, theo dõi |

Giả thuyết 7 và 8 làm sau khi có dữ liệu số vé trúng, trên toàn bộ lịch sử, nên chỉ kỳ quay từ 01/01/2027 mới là dữ liệu xác nhận.
Lưu ý cho 7 (Pro góp ý): vé trùng dãy có thể làm phương sai lớn hơn Poisson. Đo phương sai thật từng kỳ: bằng 0,98 (Mega) và 0,91 (Power) lần Poisson, z tính theo phương sai thật gộp hai giải = -1,81, p hai phía khoảng 0,07. Chưa tính sai số của ước lượng vé bán. Vẫn chưa đủ mạnh.
Lưu ý cho 6 (Pro góp ý): z = 2,34 là số lớn nhất chọn từ 40 lần thử, không phải bằng chứng.

## Đề cương phiên 04/01/2027 (Pro đề xuất, chốt 01/01/2027, chưa chạy)
1. Trùng bóng theo khoảng cách kỳ, toàn lịch sử Mega và Power. Thống kê: số cặp trùng ≥5/6 số chính, và ≥6/7 bóng với Power, trong các cửa sổ 1, 5, 10, 30 kỳ và toàn bộ. So với 10.000 lịch sử mô phỏng công bằng; lấy p nhỏ nhất trên mọi cửa sổ và ngưỡng rồi hiệu chỉnh bằng chính các mô phỏng đó. Ngưỡng: p đã hiệu chỉnh ≤ 0,01.
2. Hụt jackpot: z theo phương sai thật, thêm sai số ước lượng vé bán (lấy từ chênh lệch giữa giải ba, giải nhì, giải nhất), tách theo giai đoạn và mức jackpot. Ngưỡng: |z| ≥ 3 trên toàn lịch sử; xác nhận chỉ bằng kỳ quay từ 01/01/2027.
Đã xác minh: Power #944 quay ngày 14/10/2023 (bộ vietvudanh ghi sai).

## Hàng đợi
- Bộ bóng/máy quay: có đổi hành vi theo giai đoạn không (change-point)?
- Mega và Power quay sát ngày nhau có liên quan không?
- Jackpot có hay nổ trước Tết, cuối quý, hoặc ngay sau khi lập đỉnh không?
- Bộ tạo số khác: MT19937, .NET Random, PHP, seed mili giây.
- Lotto 5/35 và Max 3D: dữ liệu đối chứng cùng nhà phát hành.
