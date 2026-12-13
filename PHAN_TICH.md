# Phân tích và thiết kế: giải nén chuỗi lệnh robot

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `decode_v1(commands)` | Chuỗi `str` gồm `L`, `R`, `U`, `D`, chữ số, `[` và `]` | Chuỗi lệnh đã giải nén; `""` cũng hợp lệ | Cú pháp sai hoặc không phải `str`: `ValueError("Chuỗi lệnh không hợp lệ")` |
| `decode_v2(commands)` | Như `decode_v1` | Cùng kết quả với `decode_v1` | Như `decode_v1` |
| `route_message(commands)` | Như trên | `"<số bước> bước: <tối đa 12 bước>"`; thêm `...` nếu dài hơn 12 | In `Từ chối: Chuỗi lệnh không hợp lệ` |

`10[U]` trả về `UUUUUUUUUU`; `R2[]L` trả về `RL`; `k[]` là chuỗi rỗng. Ngoặc thiếu/thừa, `[R]`, `0[R]`, `3R`, `2[R]3`, ký tự lạ như `2[x]` đều bị từ chối. Chuỗi lồng sâu được xử lý bằng vòng lặp, không dùng đệ quy.

## 2. Giải pháp 1

Ý tưởng: Duyệt chuỗi một lần, dùng ngăn xếp lưu số lần lặp và phần lệnh cha. Khi gặp `]`, giải nén phần hiện tại rồi nối vào phần cha.

Minh họa trên `2[L3[R]]D`: mở `2[` rồi `3[`, đọc `R`; đóng ngoặc trong tạo `RRR`, đóng ngoặc ngoài tạo `LRRRLRRR`, cuối cùng nối `D`.

Mã giả:

```text
parts = []; stack = []
với từng token:
  lệnh -> thêm vào parts
  số k theo sau bởi [ -> đẩy (k, parts); bắt đầu parts mới
  ] -> lấy (k, cha); thêm join(parts) * k vào cha; parts = cha
nếu còn ngoặc mở hoặc token sai: báo ValueError
trả về join(parts)
```

## 3. Giải pháp 2

Ý tưởng: Duyệt chuỗi để dựng cấu trúc danh sách lệnh lồng nhau (AST), sau đó duyệt các danh sách từ trong ra ngoài bằng ngăn xếp. Cách này tách bước phân tích cú pháp khỏi bước tạo kết quả và không gọi hàm đệ quy.

Minh họa trên `2[L3[R]]D`: AST là `[(2, [L, (3, [R])]), D]`; duyệt từ trong ra ngoài biến `[R]` thành `RRR`, rồi tạo `LRRRLRRR` và nối `D`.

Mã giả:

```text
dựng AST bằng ngăn xếp; mỗi nhóm lưu (số_lần_lặp, danh_sách_con)
nếu gặp token sai hoặc ngoặc chưa khớp: báo ValueError
duyệt danh sách con trước danh sách cha:
  lệnh -> thêm lệnh; nhóm -> thêm kết_quả_con * số_lần_lặp
trả về kết quả của danh sách gốc
```

## 4. Đo thời gian và số thao tác

Đo bằng `timeit.repeat(number=1, repeat=3)`, lấy lần nhanh nhất. Chuỗi lồng có dạng `1[` lặp n lần, sau đó `R` và n dấu `]`; chuỗi phẳng là 100.000 ký tự `R`. Bộ đếm thao tác tăng `so_thao_tac += 1` cho mỗi lần thêm phần tử: GP1 đếm lệnh và nhóm đã giải nén; GP2 đếm lần thêm vào AST và lần thêm khi dựng kết quả.

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---:|---:|---:|---:|
| 1.000 tầng | 0,001139 | 0,001666 | 1.001 | 2.002 |
| 2.000 tầng | 0,002459 | 0,005159 | 2.001 | 4.002 |
| 4.000 tầng | 0,005867 | 0,009452 | 4.001 | 8.002 |
| 100.000 ký tự phẳng | 0,016059 | 0,027189 | 100.000 | 200.000 |

Phiên bản Python và máy đo: Python 3.14.6, Windows, Lenovo 83JC, AMD Ryzen 7 7435HS. Thời gian thực tế có thể khác theo máy.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n + S), giải mã trực tiếp | O(n + S), dựng AST rồi giải mã; S là tổng kích thước các kết quả trung gian |
| Bộ nhớ phụ (Big-O) | O(n + m), với m là kích thước kết quả | O(n + m), với m là kích thước kết quả; AST cần thêm cấu trúc |
| Kết quả đo | Nhanh hơn trong các trường hợp đã đo | Chậm hơn trong các trường hợp đã đo |
| Dễ đọc, dễ bảo trì | Ngắn gọn, xử lý cú pháp và giải mã cùng lúc | Rõ hai giai đoạn, dễ tái sử dụng AST nhưng nhiều cấu trúc hơn |
| Phù hợp với bối cảnh | Tốt, chạy lặp nên chịu được lồng sâu | Tốt, chạy lặp và tách cú pháp khỏi giải mã; phù hợp để tính phần xem trước |

Giải pháp được chọn và lý do: **Giải pháp 2** cho `route_message`. Dù giải mã đầy đủ chậm hơn trong phép đo, AST cho phép tính chính xác tổng số bước và chỉ giữ 12 ký tự đầu, không cần cấp phát toàn bộ chuỗi đã giải nén. Việc duyệt lặp cũng xử lý 3.000 tầng mà không gặp `RecursionError`.

## 6. Chạy tay

| Ký tự | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| `2` | Đọc số `2` | Đọc số `2` |
| `[` | Stack `[(2, [])]`; bắt đầu phần con | Stack `[(2, root)]`; bắt đầu danh sách con |
| `L` | `parts = [L]` | Danh sách hiện tại `[L]` |
| `3` | Đọc số `3` | Đọc số `3` |
| `[` | Stack có `(2, [])`, `(3, [L])`; bắt đầu phần con | Stack có `(2, root)`, `(3, [L])`; bắt đầu danh sách con |
| `R` | `parts = [R]` | Danh sách hiện tại `[R]` |
| `]` | Nối phần `R` lặp 3 lần vào cha: `[L, RRR]` | Thêm nhóm `(3, [R])` vào danh sách cha |
| `]` | Nối `LRRR` lặp 2 lần vào cha: `[LRRRLRRR]` | Thêm nhóm `(2, [L, (3, [R])])` vào AST gốc |
| `D` | `parts = [LRRRLRRR, D]`; kết quả `LRRRLRRRD` | Thêm `D` vào AST; duyệt từ trong ra ngoài cho kết quả `LRRRLRRRD` |

Độ sâu lồng lớn nhất mỗi giải pháp chịu được: không đặt giới hạn bằng đệ quy; cả hai dùng ngăn xếp tường minh và đã kiểm tra 3.000 tầng. Giới hạn thực tế phụ thuộc bộ nhớ và độ dài đầu vào/đầu ra.
