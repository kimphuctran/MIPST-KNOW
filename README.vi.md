# Bảo vệ quyết định đúng của nhiều quy trình hiện hành trong kiểm định tuần tự

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille

Một đội bảo trì muốn dùng chung một quy trình chẩn đoán cho nhiều cơ sở. Nếu áp suất và độ rung chưa từng được đo cùng lúc, họ có thể mất bao nhiêu chẩn đoán đúng khi đổi quy trình?

MIPST viết tắt của Multi-Incumbent Protection in Sequential Testing. KNOW rút gọn từ knowledge, chỉ những gì ta biết về quan hệ phụ thuộc giữa các kết quả đo khi chọn chính sách. Tên phần mềm là MIPST-KNOW.

[Phòng thí nghiệm tương tác](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi) · [Mã nguồn](https://github.com/kimphuctran/MIPST-KNOW) · [Kết quả tổng hợp](study/results/)

## Khi chọn chính sách, người lập kế hoạch biết những gì?

Hai quy trình cùng chẩn đoán sai 10 trong 100 máy bơm. Nếu các ca sai trùng nhau, đổi quy trình vẫn giữ được mọi chẩn đoán đúng. Nếu không có ca sai nào trùng nhau, 10 chẩn đoán đúng trước đó sẽ bị mất. Tỷ lệ sai của từng quy trình không cho biết tình huống nào xảy ra.

Đội bảo trì cần thay nhiều quy trình bằng một chính sách duy nhất, tuân thủ ngân sách trên mọi nhánh. Ngay cả khi biết chính xác phân phối của từng cặp phép thử được phép mua, ta vẫn có thể chưa biết những ca sai nào trùng nhau. Thiếu thông tin đó khiến ta mất bao nhiêu khả năng bảo vệ quyết định đúng?

Với mỗi quy trình hiện hành, tỷ lệ lỗi mới là số trường hợp quy trình đó dự đoán đúng nhưng chính sách thay thế dự đoán sai, chia cho tổng số trường hợp. Tỷ lệ lỗi mới cao nhất là giá trị lớn nhất trong các tỷ lệ này. Tỷ lệ lỗi mới gộp tính mỗi lỗi của chính sách thay thế một lần nếu ít nhất một quy trình hiện hành dự đoán đúng. Tổn thất kể cả chi phí bằng tỷ lệ phân loại sai cộng với chi phí thu thập thông tin.

Với m quy trình hiện hành, nếu phải chọn chính sách trước khi biết phân phối đồng thời, tỷ lệ lỗi mới lớn nhất sau tối ưu có thể tăng gấp m lần. Bài báo xây dựng một họ phép thử nhị phân đạt đúng cận này. Chương trình tuyến tính dùng từng lá của mỗi quy trình làm chỉ số cho các bảng xác suất cục bộ. Nhờ vậy, các đường đi của quy trình cũ không làm tăng độ rộng của đồ thị.

Ba thí nghiệm so sánh thông tin từ từng phép thử và từng cặp, đánh giá lại chính sách khi điều kiện vận hành thay đổi và minh họa cận lý thuyết khi tăng số quy trình.

## Khám phá tri thức khoa học với HCLM

Tôi nghiên cứu cách chọn quan sát có khả năng bác bỏ một giả thuyết và xác định khi nào bằng chứng đủ mạnh để thay đổi quy trình. Với Human-Centered Learning Mechanics (HCLM), con người đặt mục tiêu cải thiện, xác định những gì cần bảo vệ và quyết định khi nào nên dừng.

### Những câu hỏi còn lại sau dự báo

Mô hình hộp đen có thể xếp hạng các kết quả có khả năng xảy ra. Phân tích đóng góp của từng biến có thể giải thích thứ hạng đó. Chỉ dựa vào hai thông tin này, ta chưa biết phép đo tiếp theo có đáng chi phí hay không, những quyết định đúng nào sẽ bị mất và ai có quyền phê duyệt thay đổi.

### Cách tôi kiểm tra một đề xuất

Trước khi xem kết quả, hãy nêu các giả thuyết cạnh tranh, phép thử khả thi và giới hạn rủi ro. So sánh việc thử tiếp với dừng lại. Ghi rõ bằng chứng nào sẽ đảo ngược quyết định, rồi để người phụ trách chấp thuận, hoãn hoặc từ chối. Ngay cả khi mô hình dự báo khó diễn giải, ta vẫn có thể kiểm tra quy tắc ra quyết định.

### Kết quả của nghiên cứu này

Nghiên cứu này giải quyết khâu lập kế hoạch. Một chính sách phải bảo vệ nhiều quy trình hiện có khi chọn phép thử trong giới hạn ngân sách cứng. Trên dữ liệu thủy lực, chính sách có thể đáp ứng ràng buộc lúc lập kế hoạch nhưng làm mất nhiều quyết định đúng hơn khi chế độ làm mát thay đổi. Vì vậy, cần kiểm tra độc lập trước khi áp dụng.

### Hướng kiểm chứng tiếp theo

Tiềm năng lớn nhất nằm ở những nơi thời gian hoặc vật liệu thử nghiệm khan hiếm. Trong bảo trì dự báo, có thể chọn đo áp suất hay độ rung để phân biệt rò rỉ bơm với thay đổi chế độ vận hành. Trong quan trắc môi trường, có thể ưu tiên mẫu đối chứng giúp phân biệt độ trôi cảm biến với biến đổi chất lượng nước. Cả hai cần thử nghiệm tiến cứu và đo chi phí thực.

[Bài nghiên cứu HCLM](https://arxiv.org/abs/2605.22940) · [Mô hình diễn giải được và hộp đen](https://arxiv.org/abs/1811.10154) · [Chương trình nghiên cứu](https://sites.google.com/view/kim-phuc-tran)

[Phân tích chuyển giao](study/results/coverage.csv) cho thấy kết quả đảo chiều ở chế độ làm mát 3 của hệ thống thủy lực. Tỷ lệ mất quyết định đúng cao nhất trong các quy trình đối chiếu là 19,39% với chính sách kết hợp và 2,05% với tối thiểu hóa tổn thất. Riêng việc thay đổi tỷ trọng các lớp chưa đủ để giải thích hiện tượng này. Trên [tập lập kế hoạch cảm biến khí](study/results/gas_threshold.csv), khi yêu cầu thêm rằng tổn thất tính cả chi phí không tăng, ngưỡng tối thiểu ước tính tăng từ 4,57% lên 5,76%. Chạy `python reproduce.py --all` để tái lập cả hai phân tích.

## Khám phá các thí nghiệm

- [Quy mô tính toán](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#scale) so sánh thông tin riêng lẻ và thông tin theo cặp trên các mạng mô phỏng có từ 15 đến 60 phép thử nhị phân. Trong mô hình 60 phép thử, thông tin theo cặp giúp giảm giá trị tối ưu của tỷ lệ lỗi mới cao nhất từ 8,73% xuống 2,72%. Bài toán quy hoạch tuyến tính với sáu ràng buộc có 9.741 biến. Hiệu quả tính toán phụ thuộc vào cấu trúc mạng.
- [Đánh giá lại chính sách](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#benchmark) so sánh 11 chính sách trên tám mẫu dành riêng cho đánh giá. Mỗi chính sách được xem tối đa hai nhóm tín hiệu trong cùng một cụm. Đơn giá, cách phân cụm và ngưỡng 5% khi xét đồng thời các điều kiện đều do người thiết kế thí nghiệm lựa chọn. Phương pháp đối chứng dùng dữ liệu gốc có đầu vào phong phú hơn các chính sách chỉ nhận một bit từ mỗi nhóm tín hiệu.
- [Giá trị của thông tin](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#gap) minh họa mức bảo vệ thay đổi ra sao khi người thiết kế biết quy luật phụ thuộc trước khi chọn chính sách. Trong ví dụ nhị phân với xác suất biên chính xác, tỷ số giữa hai tỷ lệ trong trường hợp xấu nhất bằng số quy trình hiện hành. Số phép thử có sẵn và ngân sách đều tăng theo số quy trình.

Có thể dùng phòng thí nghiệm khi không có kết nối mạng. Sau khi giải nén kho mã, mở `index.html`. Trình duyệt đọc các kết quả tổng hợp đi kèm và tính các công thức ngay trên thiết bị.

## Tái lập kết quả

Chạy các lệnh sau từ thư mục gốc của kho mã với Python 3.12. Dùng Node.js 24 để kiểm tra mã giao diện. Giữ các câu lệnh kiểm tra `assert` của Python ở trạng thái hoạt động.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

Chế độ mặc định kiểm tra các bảng đi kèm. Phạm vi gồm 42 cấu hình của ví dụ nhị phân, 72 phép đối chiếu độc lập giữa các mô hình quy hoạch tuyến tính (LP), 16 lần chạy trên mạng có cấu trúc và 154 dòng kết quả ứng dụng, kể cả các tập lập kế hoạch.

| Lệnh | Phạm vi |
|---|---|
| `python reproduce.py --synthetic` | Tính lại các ví dụ giải tích, trò chơi hữu hạn, so sánh bảng cục bộ và thí nghiệm về quy mô. |
| `python reproduce.py --all` | Thực hiện thêm bước chuẩn bị hai tệp nén UCI, khớp và đánh giá lại chính sách, tạo lại biểu đồ so sánh và dữ liệu cho giao diện. |
| `python build_web.py` | Cập nhật `lab-data.js` từ các tệp CSV hiện có mà không cần khớp lại mô hình. |

Khi chạy toàn bộ quy trình, chương trình sẽ ghi đè các kết quả đã tạo. Để dùng lại tệp nén UCI, đặt hai tệp gốc chưa chỉnh sửa trong `inputs/` với tên `gas.zip` và `hyd.zip`, hoặc dùng `--inputs /path/to/folder` cùng với `--all`. Chương trình tự tải các tệp còn thiếu. [Mã chuẩn bị dữ liệu](study/prepare.py) kiểm tra mã băm SHA-256 của cả hai tệp. Thời gian tính phụ thuộc vào máy. Khi nhiều nghiệm cùng đạt giá trị tối ưu, các bộ giải có thể chọn các chính sách khác nhau.

## Phương pháp và kiểm tra kết quả

[Bộ giải dùng bảng cục bộ](study/pool.py) biểu diễn phân phối đồng thời bất lợi bằng các bảng trên những tập phép thử giao nhau. Mỗi bảng gắn với một nút lá của cây quyết định hiện hành. Khi các bảng thống nhất về phân phối trên các tọa độ chung, có thể ghép chúng thành một phân phối toàn cục. Chính sách đề xuất có thể sử dụng mọi cây quyết định hợp lệ, kể cả lựa chọn ngẫu nhiên. Mô hình cho nghiệm chính xác đối với các ràng buộc đã đặt ra. Nếu nhiều phép thử có thể được mua cùng nhau hoặc nhiều cặp được đo đồng thời, bộ nhớ cần thiết vẫn có thể tăng theo hàm mũ.

- [Kiểm tra trên các bài toán nhỏ](study/results/pool_checks.csv) đối chiếu nghiệm cục bộ với một mô hình LP độc lập xét toàn bộ kết quả có thể xảy ra. [Kết quả theo quy mô](study/results/pool_scale.csv) gồm độ rộng cây, kích thước mô hình, thời gian chạy và sai số dư sau khi tối ưu lại phân phối bất lợi cho chính sách đã tìm được.
- [Các ví dụ nhị phân](study/results/exact_binary.csv) phân biệt cận thu được từ ví dụ cụ thể với cận suy ra bằng giải tích. Khi dải xác suất biên có độ rộng dương, hai cận có thể khác nhau.
- [Kết quả đánh giá lại](study/results/benchmark.csv) báo cáo tỷ lệ lỗi mới cao nhất (`H`), ba tỷ lệ thành phần, tỷ lệ gộp, tỷ lệ phân loại sai, số phép thử kỳ vọng và tổn thất kể cả chi phí (`J`). Nếu `gap` âm, chính sách đề xuất có tổn thất thấp hơn cả quy trình hiện hành tốt nhất. Với các chính sách tối ưu bền vững, `worst_fit` là giá trị tối ưu trên tập phân phối dùng khi lập kế hoạch. Khi xét mục tiêu kết hợp, giá trị không dương cho biết có thể thỏa mãn đồng thời tất cả các yêu cầu trong mô hình.

Các ràng buộc khi lập kế hoạch chỉ áp dụng cho tập phân phối đã xác định. Chúng không bảo đảm hiệu quả trên các bản ghi tương lai. Chẳng hạn, với cảm biến khí, chính sách bảo vệ đồng thời có tỷ lệ lỗi mới cao nhất là 3,45% khi lập kế hoạch và 5,92% khi đánh giá trên lô 10.

## Dữ liệu

| Nguồn | Nhóm tín hiệu và cách đánh giá |
|---|---|
| [UCI Gas Sensor Array Drift](https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset) | 16 cảm biến. Các lô 1–6 dùng để huấn luyện, lô 7 cung cấp tần suất khi lập kế hoạch, các lô 8–10 được đánh giá riêng. |
| [UCI Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) | 14 kênh cảm biến. Mục tiêu là dự đoán mức rò rỉ bên trong bơm. Ba mức làm mát 3, 20 và 100 lần lượt đổi vai trò giữa huấn luyện, lập kế hoạch và đánh giá. |
| [Digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) và [Wine](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html) của scikit-learn | Tương ứng 16 vùng ảnh và 13 đặc trưng hóa học. Dữ liệu được chia phân tầng, với khoảng 50% để huấn luyện, 25% để lập kế hoạch và 25% để đánh giá. |

Xem [mã thực nghiệm](study/benchmark.py) để biết chính xác cách chia tập, các giá trị khởi tạo bộ sinh số ngẫu nhiên, cách chọn quy trình hiện hành và định nghĩa các phương pháp đối chứng. Kho mã cung cấp kết quả tổng hợp. Các bộ dữ liệu gốc vẫn chịu các điều khoản sử dụng của từng nguồn.
