# Bảo vệ quyết định đúng của nhiều quy trình hiện hành trong kiểm định tuần tự

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · Tiếng Việt

*Protecting multiple incumbent procedures in sequential testing under dependence uncertainty*

[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497)  
GEMTEX, ENSAIT, Université de Lille, France  
International Research Institute for Artificial Intelligence and Data Science (IAD), Dong A University, Da Nang, Vietnam

Bản thảo © 2026 Kim Phuc Tran · [Trích dẫn](CITATION.cff) · [Tài liệu nghiên cứu `76592d4`](https://github.com/kimphuctran/MIPST-KNOW/tree/76592d48f85d8db4aef7e0d556c365355505f3d5)

Một đội bảo trì muốn dùng chung một quy trình chẩn đoán cho nhiều cơ sở. Nếu áp suất và độ rung chưa từng được đo cùng lúc, họ có thể mất bao nhiêu chẩn đoán đúng khi đổi quy trình?

Tên tiếng Anh của bài toán là Multi-Incumbent Protection in Sequential Testing (MIPST). KNOW rút gọn từ knowledge, chỉ những gì ta biết về quan hệ phụ thuộc giữa các kết quả đo khi chọn chính sách. Tên phần mềm là MIPST-KNOW.

[Phòng thí nghiệm tương tác](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi) · [Kết quả nghiên cứu](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#results) · [Hướng dẫn tái lập](REPLICATION.md) · [Tải gói tái lập](downloads/MIPST_COR_Replication.zip)

## Khi chọn chính sách, người lập kế hoạch biết những gì?

Hai quy trình cùng chẩn đoán sai 10 trong 100 máy bơm. Nếu các ca sai trùng nhau, đổi quy trình vẫn giữ được mọi chẩn đoán đúng. Nếu không có ca sai nào trùng nhau, 10 chẩn đoán đúng trước đó sẽ bị mất. Tỷ lệ sai của từng quy trình không cho biết tình huống nào xảy ra.

Đội bảo trì cần thay nhiều quy trình bằng một chính sách duy nhất, tuân thủ ngân sách trên mọi nhánh. Ngay cả khi biết chính xác phân phối của từng cặp phép thử được phép mua, ta vẫn có thể chưa biết những ca sai nào trùng nhau. Thiếu thông tin đó khiến ta mất bao nhiêu khả năng bảo vệ quyết định đúng?

Với mỗi quy trình hiện hành, tỷ lệ lỗi mới là số trường hợp quy trình đó dự đoán đúng nhưng chính sách thay thế dự đoán sai, chia cho tổng số trường hợp. Tỷ lệ lỗi mới cao nhất là giá trị lớn nhất trong các tỷ lệ này. Tỷ lệ lỗi mới gộp tính mỗi lỗi của chính sách thay thế một lần nếu ít nhất một quy trình hiện hành dự đoán đúng. Tổn thất kể cả chi phí bằng tỷ lệ phân loại sai cộng với chi phí thu thập thông tin.

Với *m* quy trình hiện hành, [chọn chính sách trước khi biết phân phối đồng thời](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#gap) có thể làm tỷ lệ lỗi mới cao nhất sau tối ưu tăng gấp *m* lần. Có thể đạt đúng cận này với ba lớp, xác suất biên chính xác của từng phép thử nhị phân và [các tập phép thử rời nhau](study/results/disjoint_rows.csv), ngay cả khi tỷ lệ phép thử mua được trong ngân sách tiến về 0. Một [ví dụ giới hạn ở hai lần mua](study/results/grouped_parity.csv) cho tỷ số 7/6 dù đã đo mọi cặp được phép mua.

## Khám phá các thí nghiệm

Trên [mạng 60 phép thử](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#scale), thông tin theo cặp giúp giảm tỷ lệ lỗi mới cao nhất sau tối ưu từ 8,73% xuống 2,72%. Với thông tin theo cặp và sáu ràng buộc, [hai phép rút gọn giữ nguyên giá trị tối ưu](study/results/price_blocks.csv) giúp giảm số biến của bài toán quy hoạch tuyến tính từ 9.741 xuống 4.685. Sau năm lần chạy, trung vị tổng thời gian tính toán giảm từ 1,632 xuống 0,355 giây. Ở bài toán 10 lớp, phép rút gọn thứ hai làm giảm số biến nhưng tăng số hệ số khác 0.

Trong [thí nghiệm so sánh chính sách](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi#benchmark), mỗi quy trình trong ba quy trình hiện hành đặt ra hai yêu cầu. Tỷ lệ lỗi mới không được vượt quá 5% và tổn thất tính cả chi phí không được tăng. Mỗi chính sách có thể mua tối đa hai phép thử trong cùng một nhóm. [Hai phương pháp lập kế hoạch](study/results/paired_design.csv) dùng cùng sáu yêu cầu này. Trung bình trên tám tập đánh giá, tỷ lệ lỗi mới cao nhất là 8,07% với tối ưu bền vững và 9,54% khi dùng phân phối đồng thời thực nghiệm. Hai chính sách đạt cả sáu yêu cầu lần lượt trên ba và hai tập. Các lô khí dùng chung một chính sách đã khớp. Các vòng đánh giá thủy lực dùng lại bản ghi ở những vai trò khác nhau.

Khi chỉ tối thiểu hóa tổn thất tính cả chi phí, tỷ lệ lỗi mới cao nhất trung bình là 20,34%. Chính sách bền vững mất ít quyết định đúng hơn trên bảy tập đánh giá. Năm trong bảy lợi thế này vẫn giữ được với [mọi nghiệm có giá trị mục tiêu cách mức tối ưu không quá 10⁻⁸](study/TIES.md). Phương pháp dùng tín hiệu gốc có tổn thất trung bình tính cả chi phí thấp nhất.

[Phân tích chuyển giao](study/results/coverage.csv) cho thấy kết quả đảo chiều ở chế độ làm mát 3 của hệ thống thủy lực. Tỷ lệ mất quyết định đúng cao nhất trong các quy trình đối chiếu là 19,39% với chính sách kết hợp và 2,05% với tối thiểu hóa tổn thất. Riêng việc thay đổi tỷ trọng các lớp chưa đủ để giải thích hiện tượng này. Trên [tập lập kế hoạch cảm biến khí](study/results/gas_threshold.csv), khi yêu cầu thêm rằng tổn thất tính cả chi phí không tăng, ngưỡng tối thiểu ước tính tăng từ 4,57% lên 5,76%. Chạy `python reproduce.py --all` để tái lập cả hai phân tích.

Trong [bài toán truy cập hồ sơ dệt kim theo thứ tự](study/results/textile_check.csv), cả sáu yêu cầu đều khả thi trên dữ liệu tháng Bảy khi cố định tần suất từng cặp. Khi dùng các khoảng tin cậy đồng thời để tính đến sai số lấy mẫu, sáu yêu cầu không còn đồng thời khả thi. Với ngưỡng 5%, chính sách tính từ tần suất cặp cố định có tỷ lệ lỗi mới cao nhất là 3,46% trên toàn bộ dữ liệu tháng Tám và 5,90% trên tập con gồm các lô mới.

Phòng thí nghiệm so sánh 12 chính sách. [Gói tái lập](downloads/MIPST_COR_Replication.zip) chứa 28 bảng của nghiên cứu, trong đó có bảng so sánh hai phương pháp lập kế hoạch. Ngoài 11 chính sách trong bảng ban đầu, [một chương trình riêng](study/empirical_replay.py) tạo thêm [kết quả đối chiếu từng quy trình cũ khi dùng phân phối đồng thời thực nghiệm](study/results/empirical_replay.csv) để hiển thị trên trang web.

Có thể dùng phòng thí nghiệm khi không có kết nối mạng. Sau khi giải nén kho mã, mở `index.html`. Trình duyệt đọc các kết quả tổng hợp đi kèm và tính các công thức ngay trên thiết bị.

## Tái lập kết quả

Chạy các lệnh sau từ thư mục gốc của kho mã với Python 3.12. Dùng Node.js 24 để kiểm tra mã giao diện. Giữ các câu lệnh kiểm tra `assert` của Python ở trạng thái hoạt động.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

Chế độ mặc định kiểm tra các bảng đi kèm mà không cần kết nối mạng. [Hướng dẫn tái lập](REPLICATION.md) chỉ rõ chương trình nào tạo ra từng tệp trong 28 tệp CSV.

| Lệnh | Phạm vi |
|---|---|
| `python reproduce.py --synthetic` | Tính lại các ví dụ giải tích, trò chơi hữu hạn, so sánh bảng cục bộ và thí nghiệm về quy mô. |
| `python reproduce.py --stress` | Kiểm tra 24 bài toán nhỏ với cả bốn tổ hợp bật và tắt hai phép rút gọn. |
| `python reproduce.py --plots` | Vẽ lại cả hai hình từ các bảng kết quả đi kèm. |
| `python reproduce.py --all` | Tính lại các bảng của nghiên cứu, kiểm tra kết quả và vẽ lại hai hình. |
| `python build_web.py` | Cập nhật dữ liệu giao diện từ các bảng hiện có mà không cần khớp lại mô hình. |

Khi chạy toàn bộ quy trình, chương trình sẽ ghi đè các kết quả đã tạo. Để dùng lại tệp nén UCI, đặt hai tệp gốc chưa chỉnh sửa trong `inputs/` với tên `gas.zip` và `hyd.zip`, hoặc dùng `--inputs /path/to/folder` cùng với `--all`. Chương trình tự tải các tệp còn thiếu. [Mã chuẩn bị dữ liệu](study/prepare.py) kiểm tra mã băm SHA-256 của cả hai tệp. Thời gian tính phụ thuộc vào máy. Khi nhiều nghiệm cùng đạt giá trị tối ưu, các bộ giải có thể chọn các chính sách khác nhau.

## Phương pháp và kiểm tra kết quả

[Bộ giải](study/pool.py) dùng lá của cây quyết định hiện hành làm chỉ số cho các bảng xác suất cục bộ. Nếu tập phép thử trên từng đường đi tới lá nằm trọn trong một túi của phân rã cây, ta có thể bỏ chỉ số lá khi so sánh tổn thất tính cả chi phí. Để tính lỗi mới, chỉ cần một bit ghi nhận quy trình cũ đúng hay sai. [Mã nguồn](study/COMPACT.md) chọn cách biểu diễn có ít biến hơn cho phép tính này. Đồ thị dày vẫn có thể đòi hỏi bộ nhớ tăng theo hàm mũ.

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
| [Knitting-dataset](https://doi.org/10.17632/vs2vjzkw5h.1) · [TEX-KNOW](study/textile_data/README.md) | Bốn nhóm thông tin, 81 tổ hợp phản hồi. Tháng Bảy có 3.868 bản ghi dùng để lập kế hoạch. Trong 4.300 bản ghi tháng Tám có 1.168 bản ghi thuộc các lô mới. |

Xem [mã thực nghiệm](study/benchmark.py) để biết chính xác cách chia tập, các giá trị khởi tạo bộ sinh số ngẫu nhiên, cách chọn quy trình hiện hành và định nghĩa các phương pháp đối chứng. Kho mã cung cấp kết quả tổng hợp. Các bộ dữ liệu gốc vẫn chịu các điều khoản sử dụng của từng nguồn.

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
