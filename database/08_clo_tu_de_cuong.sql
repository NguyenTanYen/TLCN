SET NAMES utf8mb4;

INSERT INTO clos (course_id, clo_code, description)
SELECT c.id, v.code, v.d FROM courses c JOIN (
SELECT 'CLAD432480' AS cc, 'G1.1' AS code, 'Trình bày được đặc điểm của các công nghệ cloud' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.2' AS code, 'Trình bày được đặc điểm của các ứng dụng, dịch' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.3' AS code, 'vụ mạng trên cloud Trình bày được đặc điểm thiết lập các chính sách' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.4' AS code, 'quản trị trên môi trường cloud Trình bày đặc điểm của các kỹ thuật quản trị' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.5' AS code, 'virtual networks, storage, application trên cloud Trình bày đặc điểm bảo mật trên cloud' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G2.1' AS code, 'Cài đặt và cấu hình được các máy ảo, mạng ảo' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G2.2' AS code, 'Cài đặt và cấu hình các dịch vụ, ứng dụng, thiết lập các chính sách quản trị hệ thống trên cloud' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G2.3' AS code, 'Cài đặt và cấu hình bảo mật, dự phòng trên cloud' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G4.1' AS code, 'trình chiếu Đánh giá và lựa chọn các công nghệ phù hợp cho' AS d UNION ALL
SELECT 'CLAD432480' AS cc, 'G4.2' AS code, 'bài toán thực tế Kỹ năng xử lý các lỗi trong quá trình cài đặt và cấu hình các công nghệ mạng' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.1' AS code, '- Giải thích được các khái niệm trong mô hình dữ liệu quan hệ: quan hệ, phụ thuộc hàm, các ràng buộc trên quan' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.2' AS code, 'hệ, siêu khóa, khóa chính, khóa dự tuyển, khóa ngoại - Giải thích được hệ tiên đề Armstrong, các khái niệm bao đóng của tập phụ thuộc hàm, bao đóng của tập thuộc tính. - Giải thích được thuật toán tìm bao đóng của tập thuộc tính, thuật toán xác định khóa. - Giải thích được khái niệm dạng chuẩn, các dạng chuẩn và tính chất tương ứng.' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.1' AS code, '- Viết được biểu thức đại số quan hệ và câu truy vấn SQL để thực hiện một yêu cầu truy vấn dữ liệu. - Xác định được các phụ thuộc hàm giữa các thuộc tính trong cơ sở dữ liệu và khóa của lược đồ quan hệ. - Xác định được dạng chuẩn và chuẩn hóa được lược đồ' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.2' AS code, 'quan hệ. Giải thích được các thuật ngữ và các ký hiệu được sử dụng trong mô hình thực thể kết hợp. Giải thích được các bước chuyển một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G3.1' AS code, 'Giải quyết các vấn đề liên quan đến cơ sở dữ liệu theo nhóm' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G3.2' AS code, 'Trình bày vấn đề dưới dạng văn bản, thư điện tử, đồ họa' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.1' AS code, 'Phân tích một bài đặc tả cho trước để tạo nên một lược đồ CSDL sử dụng mô hình thực thể - kết hợp.' AS d UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.2' AS code, 'Biến đổi một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp (MAC), chữ ký số' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.3' AS code, '(Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.1' AS code, 'dịch vụ an toàn (security services) thông tin Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều hành' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.2' AS code, 'Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã trong' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G3.1' AS code, 'các giao thức truyền dữ liệu trên mạng Làm việc nhóm và chia sẻ ý tưởng' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng máy tính' AS d UNION ALL
SELECT 'ETHA332080' AS cc, 'G4.2' AS code, 'Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G1.3' AS code, '(MAC), chữ ký số (Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G3.1' AS code, 'trong các giao thức truyền dữ liệu trên mạng Làm việc nhóm và chia sẻ ý tưởng' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng' AS d UNION ALL
SELECT 'INSE330380' AS cc, 'G4.2' AS code, 'máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G1.1' AS code, 'Tóm tắt về cơ sở dữ liệu hướng đối tượng' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G1.2' AS code, 'Tóm tắt về cơ sở dữ liệu bán cấu trúc XML' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G1.3' AS code, 'Tóm tắt về cơ sở dữ liệu NoSQL' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G1.4' AS code, 'Tóm tắt về cơ sở dữ liệu phân cấp Blockchain' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G2.1' AS code, 'Giải thích các kỹ thuật lưu trữ dữ liệu NoSQL' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G2.2' AS code, 'Giải thích các kỹ thuật xử lý dữ liệu NoSQL' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G3.1' AS code, 'Cài đặt và cấu hình cơ sở dữ liệu NoSQL' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G3.2' AS code, 'Sử dụng cơ sở dữ liệu NoSQL để lưu trữ và xử lý dữ liệu' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm để thảo luận và giải quyết các vấn đề' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G4.2' AS code, 'liên quan. Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d UNION ALL
SELECT 'ADDB331784' AS cc, 'G4.3' AS code, 'Đọc hiểu tài liệu tiếng Anh chuyên ngành đức khoa học:' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G1.1' AS code, 'Phân tích IONIC và sử dụng công nghệ này trong ứng' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G1.2' AS code, 'dụng di động. Triển khai các thành phần của công nghệ IONIC trong' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G2.1' AS code, 'ứng dụng di động. Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G2.2' AS code, 'Giám sát, làm việc theo nhóm' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G3.1' AS code, 'Thiết kế, Xây dựng một ứng dụng trên điện thoại di động với IONIC.' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G3.2' AS code, 'Triển khai bước liên quan đến việc đóng gói và các ứng dụng di động.' AS d UNION ALL
SELECT 'ADMP431879' AS cc, 'G3.3' AS code, 'Đánh giá và chọn các mô hình trong lập trình di động (IONIC) để phù hợp với vấn đề thực tế.' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.1' AS code, 'Trình bày được đặc điểm của các công nghệ định tuyến, nguyên lý hoạt động của các giao thức định tuyến (RIP, OSPF, EIGRP)' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.2' AS code, 'Trình bày được đặc điểm của VLAN, đặc điểm và nguyên lý hoạt động của các giao thức VTP, STP, EtherChannel' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.3' AS code, 'Trình bày được đặc điểm của ACL, phân loại ACL và cấu hình các loại ACL' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.4' AS code, 'Trình bày đặc điểm của NAT, phân loại NAT và phương pháp cấu hình' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.5' AS code, 'Trình bày đặc điểm của mạng WAN, công nghệ mạng WAN: PPP, MPLS, VPN' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G2.1' AS code, 'Cài đặt và cấu hình được các giao thức định tuyến tĩnh và động (RIP, OSPF, EIGRP) với' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G2.2' AS code, 'IPv4 và IPv6 Cài đặt và cấu hình được VLAN, STP, VTP, EtherChannel, định tuyến cho các VLAN' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G2.3' AS code, 'Cài đặt và cấu hình được ACL, NAT, HSRP, PPP, MPLS, VPN trên thiết bị Cisco' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G3.3' AS code, 'Sử dụng tiếng Anh chuyên ngành CNTT' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G4.1' AS code, 'Thiết lập yêu cầu, xác định chức năng, thiết kế mạng, đánh giá và lựa chọn các công nghệ phù hợp cho bài toán thực tế' AS d UNION ALL
SELECT 'ADNT330580' AS cc, 'G4.2' AS code, 'Kỹ năng vận hành, xử lý các lỗi trong quá trình cài đặt và cấu hình các công nghệ mạng trên thiết bị phần cứng' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G1.1' AS code, 'Nắm vững những nguyên lý, cách tiếp cận và phương pháp lập trình hướng đối tượng với Java.' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G1.2' AS code, 'Nắm vững các cấu trúc dữ liệu và các giải thuật thích hợp với những dữ liệu có trong ngôn ngữ lập trình hướng đối tượng Java, cấu trúc máy ảo Java (JVM: Java' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G2.1' AS code, 'Virtual Machine), các thành phần trên nền JVM. Sử dụng nhuần nhuyễn phần mềm NetBean hay Eclipse trong việc thực hiện các bài tập và các đồ án, tiểu luận' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G2.2' AS code, 'chuyên ngành. Hiểu rõ và viết tốt các chương trình thể hiện tính chất căn bản nhất của hướng đối tượng với Java.' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G3.1' AS code, 'Tinh thần làm việc trong nhóm, cùng nghiên cứu và trao đổi giải quyết vấn đề trên cơ sở lập trình hướng đối tượng với Java.' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G4.1' AS code, 'chiếu Đánh giá và lựa chọn các mô hình trong lập trình hướng' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G4.2' AS code, 'đối tượng với Java để phù hợp cho bài toán thực tế Vận dụng kỹ thuật lập trình hướng đối tượng với Java để giải quyết một vấn đề trong thực tế.' AS d UNION ALL
SELECT 'ADPL331379' AS cc, 'G4.3' AS code, 'Thiết kế, đánh giá và lựa chọn các mô hình trong Java để phù hợp cho bài toán thực tế' AS d UNION ALL
SELECT 'BDAN333977' AS cc, 'G2.1' AS code, 'thống dữ liệu lớn. Phân tích và sử dụng hợp lý Apache Hive, Pig, và Spark SQL để giải quyết bài toán trong lĩnh vực dữ liệu lớn.' AS d UNION ALL
SELECT 'BDAN333977' AS cc, 'G3.1' AS code, 'Làm việc theo nhóm. Trình bày và giao tiếp hiệu quả, trực tiếp cũng như bằng văn bản.' AS d UNION ALL
SELECT 'BDAN333977' AS cc, 'G3.2' AS code, 'Sử dụng hiệu quả các tài liệu kỹ thuật tiếng Anh phục vụ cho lĩnh vực.' AS d UNION ALL
SELECT 'BDAN333977' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết kế, và hiện thực hóa một phần hệ thống xử lý dữ liệu lớn sử dụng Pig, Hive, Spark SQL' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G1.1' AS code, 'Mô tả Trình bày tổng quan về dữ liệu lớn' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G1.2' AS code, 'Mô tả các kỹ thuật lưu trữ dữ liệu lớn' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G1.3' AS code, 'Mô tả các kỹ thuật xử lý dữ liệu lớn' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G2.1' AS code, 'Trình bày các thành phần của hệ thống dữ liệu lớn' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G2.2' AS code, 'So sánh công cụ hỗ trợ dữ liệu lớn' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng Apache Hive' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng Apache Spark' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G3.3' AS code, 'Cài đặt và sử dụng MongoDB' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G3.4' AS code, 'Sử dụng ngôn ngữ R trong phân tích dữ liệu lớn' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G4.1' AS code, 'Tìm kiếm tài liệu và đọc tài liệu tiếng Anh' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G4.2' AS code, 'Làm việc nhóm' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G4.3' AS code, 'Tổng hợp tài liệu và viết báo cáo' AS d UNION ALL
SELECT 'BDES333877' AS cc, 'G4.4' AS code, 'Trình bày trước đám đông' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.1' AS code, 'Trình bày được các thành phần của một hệ thống máy tính, mô hình máy tính nhiều cấp, tính toán được các thông số liên quan tới hiệu suất' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.2' AS code, 'Trình bày được vai trò, thông số, đặc điểm của một số thành phần liên quan như : chu kỳ lệnh, ngắt, IO, Bus' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.3' AS code, 'Trình bày được một số thông tin liên quan tới các loại bộ nhớ : cache, internal memory, external memory,' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.4' AS code, 'virtual memory Trình bày được kiến trúc một số loại xử lý của Intel' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.5' AS code, 'Trình bày được cách thức biểu diễn dữ liệu trong máy tính' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.6' AS code, 'Trình bày được cấu trúc tổng quát của chương trình hợp ngữ, các thành phần tạo nên chương trình hợp ngữ, thực' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.1' AS code, 'hiện chương trình hợp ngữ trên máy tính PC Dùng Debug để chạy từng bước chương trình hợp ngữ' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong nhóm' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G3.2' AS code, 'Có khả năng trình bày lưu loát trước đám đông' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.1' AS code, 'Có khả năng sử dụng một số môi trường tích hợp để thực hiện bài toán bằng lập trình hợp ngữ (debug để phân tích, chạy thử từng bước, trình mô phỏng 8086,…)' AS d UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.2' AS code, 'Có khả năng dung hợp ngữ để giải quyết một số bài toán cơ bản khoa học:' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.1' AS code, 'Trình bày được những đặc điểm cơ bản cần lưu ý' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.2' AS code, 'khi xây dựng hệ thống mạng Trình bày được đặc điểm của một số công cụ hỗ' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.3' AS code, 'trợ phổ biến trong xây dựng hệ thống mạng Trình bày được các giai đoạn thiết kế mạng theo PDIOO, Trình bày được vai trò của sơ đồ mạng' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.4' AS code, 'trong quản trị mạng Trình bày phương pháp thiết kế mạng theo mô' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.5' AS code, 'hình 3 lớp: Core, Distribution, Access Trình bày được các bước thiết kế mạng LAN, WLAN; trình bày được các bước thiết kế mạng' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.6' AS code, 'WAN Trình bày được phương pháp thiết kế mạng đảm' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G2.1' AS code, 'bảo tính bảo mật, tính sẵn sàng cho hệ thống Lập hồ sơ lấy thông tin về nhu cầu khách hàng, lập hồ sơ thiết kế hệ thống mạng' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G2.2' AS code, 'Thiết kế mạng LAN, WLAN, WAN theo yêu cầu' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G2.3' AS code, 'cụ thể, module quản trị mạng Thiết kế mạng đảm bảo tính bảo mật, tính sẵn' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G3.1' AS code, 'sàng Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'CNDE430780' AS cc, 'G4.1' AS code, 'Đánh giá và lựa chọn mô hình thiết kế phù hợp cho bài toán thực tế' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.1' AS code, 'Trình bày được các khái niệm cơ bản của khai phá dữ liệu' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.2' AS code, 'Trình bày được các bước chính của quá trình khai phá dữ liệu' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.3' AS code, 'Hiểu được ý nghĩa, các ứng dụng, và các thách thức của việc khai phá dữ liệu.' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.1' AS code, 'Hiểu các loại thuộc tính của dữ liệu, áp dụng, và thực nghiệm được các thống kê mô tả trên dữ liệu' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.2' AS code, 'Hiểu, áp dụng, và thực nghiệm được các đồ thị trực quan hóa dữ liệu' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.3' AS code, 'Hiểu, vận dụng, và thực nghiệm được các độ đo tương tự giữa các đối tượng dữ liệu' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.4' AS code, 'Hiểu, áp dụng, và thực nghiệm được các bước của quá trình tiền xử lý dữ liệu: làm sạch, tích hợp, thu giảm, biến đổi và rời rạc hóa dữ liệu' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.1' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích luật kết hợp' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.2' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân loại' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.3' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán gom cụm' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.4' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích ngoại biên' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G1.1' AS code, 'Xây dựng được các cấu trúc dữ liệu bao gồm danh sách,' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G1.2' AS code, 'hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm Xây dựng được các thuật toán xử lý trên các cấu trúc dữ' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G2.1' AS code, 'liệu Lựa chọn một cấu trúc dữ liệu phù hợp cho một bài toán cụ thể' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G2.2' AS code, 'Hiện thực các cấu trúc dữ liệu và giải thuật trên máy tính' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'DASA230179' AS cc, 'G4.1' AS code, 'Xây dựng phần mềm vận dụng các cấu trúc dữ liệu và giải thuật gồm danh sách, hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.1' AS code, 'Nhận diện và phân tích được các nguy cơ và các kiểu tấn công vào cơ sở dữ liệu.' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.2' AS code, 'Nâng cao ý thức về tầm quan trọng của việc bảo mật cơ sở dữ liệu' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.1' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển truy cập dữ liệu và phân quyền người dùng' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được các kỹ thuật chống truy cập trực tiếp vào dữ liệu' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.3' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển dữ liệu đầu vào' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.4' AS code, 'Tóm tắt và so sánh được các phương pháp audit trên cơ sở dữ liệu' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng các tính năng bảo mật trong các hệ quản trị cơ sở dữ liệu' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng các công cụ, phần mềm hỗ trợ để bảo mật cơ sở dữ liệu' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.3' AS code, 'Đọc hiểu được tài liệu tiếng Anh chuyên ngành' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp (MAC), chữ ký số (Digital signature)' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.3' AS code, 'Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G3.1' AS code, 'trong các giao thức truyền dữ liệu trên mạng Làm việc nhóm và chia sẻ ý tưởng' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G4.1' AS code, 'Khả năng phân tích và sử dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính' AS d UNION ALL
SELECT 'DIFO432180' AS cc, 'G4.2' AS code, 'và an toàn mạng máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.1' AS code, 'Áp dụng được kiến thức cơ bản về logic mệnh đề, logic vị từ, suy diễn logic để kiểm tra một chứng minh đúng hay sai.' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.2' AS code, 'Áp dụng được phương pháp biểu đồ Karnaugh tìm công thức đa thức tối tiểu.' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.3' AS code, 'Xây dựng được biểu đồ Hasse từ một quan hệ thứ thứ tự. Áp dụng biểu đồ Hasse tìm phần tử lớn nhất , phần tử nhỏ nhất.' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.1' AS code, 'Giải thích được các phương pháp biểu diễn đồ thị bằng ma trận trên máy tính.' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.2' AS code, 'Cài đặt được các giải thuật (BFS, DFS, Prim, Kruskal, Dijkstra, Ford-Bellman, Floyd...) trong LTĐT.' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.1' AS code, 'Phân tích, lập luận để chỉ ra một quan hệ là tương đương, thứ thự, hay không là hai quan hệ đó.' AS d UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, nghiêm túc.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.1' AS code, 'Sau khi học xong học phần này, người học có thể: Phân loại các vấn đề trong xử lý ảnh số và đề xuất các giải pháp phù hợp.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.2' AS code, 'Cài đặt và đánh giá được các thuật toán cho một số vấn đề cơ bản xử lý ảnh số.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.3' AS code, 'Tư duy một cách hệ thống và toàn diện cho một số vấn đề cơ bản xử lý ảnh số.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.4' AS code, 'Hình thành được tinh thần học tập chăm chỉ, trung thực.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G3.1' AS code, 'Cải thiện kỹ năng làm việc nhóm.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G3.2' AS code, 'Cải thiện kỹ năng soạn slide báo cáo và thuyết trình.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G3.3' AS code, 'Đọc hiểu, tìm kiếm tài liệu bằng tiếng Anh.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết lập yêu cầu, xác định chức năng, lập mô hình cho một số vấn đề cơ bản của xử lý ảnh số.' AS d UNION ALL
SELECT 'DIPR430685' AS cc, 'G4.2' AS code, 'Phân tích, thiết kế, cài đặt được phần mềm cho một số vấn đề cơ bản của xử lý ảnh số.' AS d UNION ALL
SELECT 'ECOM430984' AS cc, 'G1.1' AS code, 'Giải thích được các mô hình kinh doanh thương mại điện tử và xu hướng.' AS d UNION ALL
SELECT 'ECOM430984' AS cc, 'G1.2' AS code, 'Giải thích được hoạt động tiếp thị số trong thương mại điện tử.' AS d UNION ALL
SELECT 'ECOM430984' AS cc, 'G2.1' AS code, 'Xem xét toàn diện các yếu tố cấu thành nền tảng thương mại điện tử và các vấn đề liên quan' AS d UNION ALL
SELECT 'ECOM430984' AS cc, 'G3.1' AS code, 'Làm việc theo nhóm. Trình bày và giao tiếp hiệu quả, trực tiếp cũng như bằng văn bản.' AS d UNION ALL
SELECT 'ECOM430984' AS cc, 'G3.2' AS code, 'Sử dụng được các tài liệu chuyên ngành bằng tiếng Anh liên quan đến thương mại điện tử' AS d UNION ALL
SELECT 'ECOM430984' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết kế, cài đặt và thực hiện hoạt động tiếp thị số cho web site thương mại điện tử' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.1' AS code, 'Phân biệt được các khái niệm và một số ứng dụng của hệ thống nhúng trong thực tế.' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.2' AS code, 'Phân tích được các thành phần và vai trò của chúng trong hệ nhúng' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.3' AS code, 'Phân tích được các bước thiết kế, phát triển, cài đặt hệ thống nhúng' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.4' AS code, 'Phân tích được các thành phần trong mô hình lập trình của vi điều khiển ARM' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.5' AS code, 'Khai thác được một số lệnh cơ bản trong tập lệnh của ARM' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.6' AS code, 'Tạo một dự án trong Keil C để lập trình một số ứng dụng nhúng cơ bản' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G2.1' AS code, 'Phân tích và viết ứng dụng nhúng cơ bản theo yêu cầu đơn giản cho trước' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G2.2' AS code, 'Xây dựng sơ đồ nguyên lý một số ứng dụng nhúng cơ bản' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết lập yêu cầu, lập mô hình cho hệ thống nhúng đơn giản' AS d UNION ALL
SELECT 'ESYS431080' AS cc, 'G4.2' AS code, 'Triển khai phần mềm cho một số ứng dụng nhúng cơ bản khoa học:' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G1.1' AS code, 'Trình bày được một số cơ sở toán học về xác suất và ma trận, lý thuyết trường' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G1.2' AS code, 'Trình bày được một số thông tin cơ bản về lý thuyết truyền tin' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G1.3' AS code, 'Trình bày được một số vấn đề liên quan tới tín hiệu' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G1.4' AS code, 'Trình bày được nội dung về entropi, lượng tin' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G1.5' AS code, 'Trình bày được cơ sở lý thuyết của kênh truyền tin rời' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G2.1' AS code, 'rạc Phân tích đề bài và xây dựng từ mã cho một số loại mã cổ điển' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G2.2' AS code, 'Sử dụng lý thuyết mã hóa để tìm hiểu, nghiên cứu một số vấn đề thực tế' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong nhóm' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G3.2' AS code, 'Có khả năng trình bày lưu loát' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G4.1' AS code, 'Đánh giá và lựa chọn loại mã phù hợp cho một kênh truyền thông' AS d UNION ALL
SELECT 'FOIT331380' AS cc, 'G4.2' AS code, 'Phát triển chương trình minh họa cho một số loại mã được dung trong thực tế khoa học:' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G1.1' AS code, 'đầu ra năng lực CDIO - Trình bày được các kiến thức cơ bản về Nhà nước và pháp luật 1.1.1' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G1.2' AS code, '- Phân tích được các quy định của pháp luật Việt Nam trong các ngành luật cơ bản như Luật dân sự, Luật 1.1.1 2 hình sự, Luật hôn nhân gia đình' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G1.3' AS code, '- Phân tích được quyền và nghĩa vụ pháp lý của chủ 1.1.1 thể trong một quan hệ pháp luật nhất định' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G2.1' AS code, '- Vận dụng, liên hệ kiến thức đã học để giải quyết các vấn đề pháp lý phát sinh trong thực tế 2.2.4' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G2.2' AS code, '- Kỹ năng đọc hiểu được các thuật ngữ pháp lý 3.1.1' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết 3.1.2 3 các vấn đề pháp lý liên quan' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G3.1' AS code, 'Tuân thủ các quy định pháp luật 2.5.1' AS d UNION ALL
SELECT 'GELA236939' AS cc, 'G3.2' AS code, '- Thực hiện các nghĩa vụ công dân, tuân thủ nội quy, quy chế 2.5.2' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G1.1' AS code, 'Giải thích được các phương pháp biểu diễn dữ liệu trên máy tính.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G1.2' AS code, 'Áp dụng được các phép toán số học và logic cơ bản để giải quyết bài toán lập trình C/C++.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G2.1' AS code, 'Xây dựng được chương trình máy tính với C/C++ trong môi trường MS Visual Studio.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G2.2' AS code, 'Ứng dụng các kiểu dữ liệu cơ bản, biến, hằng, các phép toán và cấu trúc điều khiển của ngôn ngữ C/C++ trong lập trình giải các bài toán đơn giản.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G2.3' AS code, 'Sử dụng được kiểu dữ liệu trừu tượng, mảng, chuỗi, hàm, các lệnh nhập/xuất có định dạng trên chương trình viết bằng C/C++.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G3.1' AS code, 'Vận dụng lưu đồ khối vào tư duy giải thuật cho bài toán lập trình.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G3.2' AS code, 'Giải bài toán theo hướng tiếp cận có tính hệ thống bằng lưu đồ khối.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G4.1' AS code, 'Phát hiện và xử lý vấn đề trong giải bài toán lập trình.' AS d UNION ALL
SELECT 'INPR130285' AS cc, 'G4.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, chú ý đến chi tiết và phong cách lập trình chuyên nghiệp.' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G1.1' AS code, 'Phân tích được ý nghĩa, tầm quan trọng và các thách thức của truy tìm thông tin.' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G1.2' AS code, 'Phân tích được kiến trúc tổng quát của một hệ thống truy tìm thông tin' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G1.3' AS code, 'Phân tích được các bước quan trọng của quá trình tiền xử lý tài liệu và cấu trúc chỉ mục ngược (inverted' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G1.4' AS code, 'index) Phân tích được kiến trúc của một hệ thống tìm kiếm thông tin trên web' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G2.1' AS code, 'Hiểu, áp dụng, và cài đặt được việc xây dựng chỉ mục ngược cho tài liệu dùng các thư viện mã nguồn mở' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G2.2' AS code, 'Hiểu, áp dụng và cài đặt được mô hình Boolean, mô hình không gian vector dùng các thư viện mã nguồn mở' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G2.3' AS code, 'Hiểu, áp dụng và cài đặt được mô hình xác suất, mô hình ngôn ngữ dùng các thư viện mã nguồn mở' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G2.4' AS code, 'Đánh giá và so sánh thực nghiệm được các mô hình truy tìm thông tin sử dụng các tập dữ liệu chuẩn' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G2.5' AS code, 'Hiểu, áp dụng, và cài đặt được các thuật toán phân tích liên kết Google PageRank và HITS' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'INRE431084' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu đức khoa học:' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G1.1' AS code, 'Giải thích các khái niệm cơ bản, giải thích được các thuật ngữ. Giải thích cấu trúc các thành phần của hệ thống thông tin và phân biệt các hệ thống thông tin.' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G1.2' AS code, 'Giải thích được các mô hình phát triển hệ thống, các kỹ thuật thu thập thông tin, phân tích và đặc tả yêu cầu, các mô hình thiết kế' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G2.1' AS code, 'Ứng dụng được UML trong phân tích và thiết kế thành phần chức năng của một HTTT.' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G2.2' AS code, 'Ứng dụng được UML trong phân tích và thiết kế thành phần dữ liệu của một HTTT.' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G3.1' AS code, 'Giải quyết theo nhóm các vấn đề liên quan đến phân tích và thiết kế HTTT' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G3.2' AS code, 'Trình bày vấn đề dưới dạng văn bản, thư điện tử, đồ họa' AS d UNION ALL
SELECT 'ISAD330384' AS cc, 'G4.1' AS code, 'Vận dụng kiến thức của môn học để phân tích và thiết kế một hệ thống thông tin' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.1' AS code, '- Trình bày được khái niệm về tư tưởng Hồ Chí Minh 1.1.1' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.2' AS code, '- Nêu được những cơ sở hình thành tư tưởng Hồ Chí 1.1.1' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.3' AS code, 'Minh.. - Kể tên được hệ thống quan điểm tư tưởng Hồ Chí Minh 1.1.1' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.4' AS code, '- Trình bày được vai trò của tư tưởng Hồ Chí Minh đối 1.1.1 2 với sự thắng lợi của cách mạng Việt Nam và cách mạng' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.1' AS code, 'thế giới. - Trình bày được cơ sở lý luận của Chủ ngĩa Mác Lênin và 1.1.1 2 tư tưởng Hồ Chí Minh trong đường lối của Đảng và Nhà' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.2' AS code, 'nước. - Kỹ năng tự tìm kiếm tài liệu liên quan đến môn học và 2.2.3 3 trình bày được nội dung của các tài liệu này.' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết các 3.1.2 3 vấn đề liên quan đến nội dung môn học.' AS d UNION ALL
SELECT 'LLCT120314' AS cc, 'G3.1' AS code, '- Thực hiện trách nhiệm công dân, ý thức kỷ luật và thái 2.5.1 2 độ nghề nghiệp đúng đắn.' AS d UNION ALL
SELECT 'LLCT130105' AS cc, 'G1.1' AS code, '+ Những nội dung cơ bản của chủ nghĩa duy vật biện chứng gồm vấn đề vật chất và ý thức, phép 2 biện chứng duy vật và lý luận nhận thức duy vật 1.1.1 biện chứng. + Những nội dung cơ bản của chủ nghĩa duy vật lịch sử, gồm vấn dề hình thái kinh tế - xã hội, giai' AS d UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.2' AS code, 'cấp và dân tộc, nhà nước và cách mạng xã hội, ý thức xã hội, triết học về con người. - Hình thành kỹ năng tự tìm kiếm và xử lý tài liệu 2.2.2 3 liên quan đến môn học và trình bày được nội dung' AS d UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.4' AS code, 'của các tài liệu này. - Xác định các kỹ năng tư duy và học tập suốt đời. 2.4.6 3 2.5.1' AS d UNION ALL
SELECT 'LLCT130105' AS cc, 'G3.1' AS code, '- Thực hiện trách nhiệm công dân, ý thức kỷ luật và thái độ nghề nghiệp đúng đắn. - Có khả năng làm việc trong các nhóm 3.1.2' AS d UNION ALL
SELECT 'LLCT130105' AS cc, 'G3.2' AS code, '- Có khả năng giao tiếp, thuyết trình bằng lời nói, 3.2.3 2 hình vẽ 3.2.5' AS d UNION ALL
SELECT 'MALE431984' AS cc, 'G1.1' AS code, 'Thực hiện, kiểm tra & phân tích kết quả cho các giải thuật học máy phổ biến' AS d UNION ALL
SELECT 'MALE431984' AS cc, 'G2.1' AS code, 'Phân tích, lựa chọn, đánh giá các mô hình cho hệ thống học máy' AS d UNION ALL
SELECT 'MALE431984' AS cc, 'G3.1' AS code, 'Làm việc trong các nhóm để thảo luận và giải quyết các vấn đề liên quan đến học máy. Trình bày hiệu quả các vấn đề lý thuyết và kỹ thuật trong lĩnh vực học máy' AS d UNION ALL
SELECT 'MALE431984' AS cc, 'G3.2' AS code, 'Sử dụng hiệu quả các tài liệu kỹ thuật bằng tiếng Anh liên quan đến học máy và các giải thuật học máy phổ biến' AS d UNION ALL
SELECT 'MALE431984' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết kế, hiện thực hóa một hệ thống máy học đơn giản.' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.2' AS code, 'trong Android. Xác định cấu trúc và các thành phần trong ứng dụng' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.3' AS code, 'Android Mô tả cơ chế bảo mật, cách lưu trữ và xử lí dữ liệu' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.4' AS code, 'trong Android. Thiết kế và tối ưu hoá giao diện Android bằng XML và' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.5' AS code, 'mã nguồn. Sử dụng thành thạo thư viện Google Maps cho những ứng dụng định vị, thư viện SQLite và Content Provider cho những ứng dụng lưu trữ, thư viện Animation cho' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.1' AS code, 'những ứng có hoạt ảnh chẳng hạn game, thư viện Networking cho những ứng dụng theo mô hình client - server, phone, sms. Hiểu và giải thích nguyên lí hoạt động cũa những thành phần trong ứng dụng Android' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.2' AS code, 'Phân tích yêu cầu, thiết kế kiến trúc và các thành phần trong ứng dụng Android' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.3' AS code, 'Lập trình các lớp, chức năng trong mỗi thành phần.' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.4' AS code, 'Tìm và xử lí lỗi, deploy ứng dụng lên thiết bị thực.' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G3.1' AS code, 'Tìm và chọn những tài liệu hỗ trợ phân tích, thiết kế và giải quyết vấn đề.' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G3.2' AS code, 'Tương tác với các thành viên trong nhóm trong quá trình phát triển ứng dụng.' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.1' AS code, 'Có khả năng đọc tài liệu, chuẩn bị báo cáo bằng tiếng anh.' AS d UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.2' AS code, 'Có khả năng thuyết trình bằng tiếng anh' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.1' AS code, 'Áp dụng Struts MVC Framework 1.x,2.x và vận dụng tốt công nghệ này với Hibernate Framework..' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.2' AS code, 'Trình bày được cách thức kết hợp sử dụng của các loại thẻ trong lập trình ứng dụng trên' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.3' AS code, 'web. Phân biệt và so sánh được ưu điểm và nhược điểm của các phương pháp triển khai ứng dụng theo các mô hình' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G2.1' AS code, 'đã học (page centric, three layers, MVC). Phân tích và Thiết kế một ứng dụng web cho một ứng' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G2.2' AS code, 'dụng thông tin quản lý cụ thể Xây dựng website ứng dụng thông tin quản lý trên web. Biết các bước tiến hành để đóng gói và triển khai ứng' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G3.1' AS code, 'dụng web lên webserver Tomcat hay JBoss. Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G4.1' AS code, 'chiếu Thiết kế, đánh giá và lựa chọn các mô hình trong lập' AS d UNION ALL
SELECT 'MTSE431179' AS cc, 'G4.2' AS code, 'trình web để phù hợp cho bài toán thực tế Triển khai, Vận dụng kỹ thuật lập trình ứng dụng trên web để giải quyết một vấn đề trong thực tế.' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G1.1' AS code, 'Giải thích được các tiêu chuẩn, kiến trúc của an ninh mạng' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G1.2' AS code, 'Phân tích vai trò của mã hóa dữ liệu trong truyền thông và mạng Internet đảm bảo an ninh mạng; thuật toán mã hóa dữ liệu cơ bản. Giải thích đặc điểm, hoạt động và phân loại của các lỗ' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G1.3' AS code, 'hổng, cuộc tấn công mạng máy tính Giải thích các bước đánh giá an toàn một hệ thống' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G2.1' AS code, 'mạng, các giải pháp an ninh mạng Phân tích và thực hiện một số thuật toán mã hóa dữ' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G2.2' AS code, 'liệu Phân tích và cấu hình các công cụ phân tích lỗ hổng' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G2.3' AS code, 'mạng. Triển khai một số dạng tấn công mạng cơ bản. Triển khai dịch vụ dùng giao thức an toàn mạng SSH,' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G3.1' AS code, 'VPN, HTTPS và triển khai các giải pháp an toàn mạng: ACL, Firewall, IDS/IPS, Honeypot Kỹ năng làm việc nhóm, trình bày kết quả làm LAB,' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G4.1' AS code, 'đọc tài liệu tiếng anh về an ninh mạng Cập nhật các kỹ thuật mới về an ninh mạng và lựa chọn các giải pháp an ninh mạng thích hợp cho các hệ' AS d UNION ALL
SELECT 'NSEC430880' AS cc, 'G4.2' AS code, 'thống thực Phân tích và khắc phục sự cố trong quá trình triển khai và cấu hình đức khoa học:' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.1' AS code, 'Áp dụng được những nguyên lý, cách tiếp cận và phương pháp lập trình hướng đối tượng để xây dựng' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.2' AS code, 'chương trình máy tính. Sử dụng được các cấu trúc dữ liệu và các giải thuật thích hợp với những dữ liệu có trong ngôn ngữ lập trình' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.3' AS code, 'hướng đối tượng C#. Áp dụng được cấu trúc .NET Framework, các thành' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.1' AS code, 'phần trên nền .NET 3.5 vào chương trình. Sử dụng nhuần nhuyễn phần mềm Microsoft Visual Studio 2013/2015/2017 trong việc thực hiện các bài tập' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.2' AS code, 'và các đồ án, tiểu luận chuyên ngành. Xây dựng được các chương trình thể hiện tính chất căn bản nhất của hướng đối tượng.' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G3.1' AS code, 'Làm việc trong nhóm, cùng nghiên cứu và trao đổi giải' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G3.2' AS code, 'quyết vấn đề trên cơ sở lập trình hướng đối tượng. Trình bày trước đám đông sử dụng phương tiện trình' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.1' AS code, 'chiếu Đánh giá và lựa chọn các mô hình trong lập trình hướng đối tượng để phù hợp cho bài toán thực tế' AS d UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.2' AS code, 'Vận dụng kỹ thuật lập trình hướng đối tượng để giải quyết một vấn đề trong thực tế.' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.1' AS code, 'Vận dụng ngôn ngữ UML trong phân tích và thiết kế phần mềm' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.2' AS code, 'Thiết kế được sơ đồ lớp đối tượng cho một' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.3' AS code, 'phần mềm Áp dụng mẫu thiết kế cơ bản cho một vấn đề' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G2.1' AS code, 'trong phát triển phần mềm Làm việc hiệu quả trong một nhóm' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G2.2' AS code, 'Trình bày trước đám đông sử dụng phương' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.1' AS code, 'tiện trình chiếu Đánh giá được điểm mạnh, điểm yếu của một' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.2' AS code, 'bản thiết kế phần mềm Thiết kế một phần mềm theo tư duy hướng đối tượng' AS d UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.3' AS code, 'Vận dụng mẫu thiết kế để giải quyết cho một bài toán thực tế' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.1' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 1 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.2' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 2 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.3' AS code, 'Thiết kế các thí nghiệm để khảo sát 3 định luật Newton 1.1 2 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.4' AS code, 'Thiết kế thí nghiệm để xác định công dịch chuyển các 1.1 2 vật, động năng và thế năng của các vật. 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.5' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn động 1.1 2 lượng, và định lý về xung lượng. 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.6' AS code, 'Thiết kế thí nghiệm khảo sát chuyển động quay của một 1.1 2 vật rắn và xác định mômen quán tính của vật rắn đó 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.7' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn mô men 1.1 2 động lượng 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.8' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn năng 1.1 2 lượng khi chuyển hóa cơ năng thành nhiệt năng 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.9' AS code, 'Thiết kế thí nghiệm khảo sát các định luật về chất khí. 1.1 2 2.2 2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.10' AS code, 'Lắp ráp được dụng cụ và thiết bị điện theo sơ đồ mạch 1.1 2 điện đối với một bài thí nghiệm. 2 2.2 2 2.4' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.11' AS code, 'Phân loại các phép đo; các loại sai số. 1.1 2 2.2 2' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.12' AS code, '2.4 Vận dụng các công thức tính sai số để tính được sai số 1.1 2' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.1' AS code, 'đối với các loại phép đo khác nhau. 2 2.2 2 2.4 Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.3' AS code, 'Có khả năng làm việc theo nhóm để thảo luận và giải 3.2 2 quyết các vấn đề liên quan đến vật lý.' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.1' AS code, 'CDIO Hiểu rõ các khái niệm, định lý, định luật liên quan đến cơ 1.1 2 học chất điểm, hệ chất điểm, cơ học vật rắn và cơ học chất lỏng.' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.2' AS code, 'Hiểu rõ các khái niệm, hiện tượng liên quan đến dao động 1.1 2 và sóng cơ học.' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.3' AS code, 'Hiểu rõ các khái niệm, các quá trình biến đổi và các 1.1 2 nguyên lý nhiệt động học của chất khí.' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.1' AS code, 'Vận dụng kiến thức về cơ học để giải bài toán có liên 2.1 3 quan. 2.3 2 2.4' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.2' AS code, 'Vận dụng kiến thức về dao động và sóng cơ học để giải 2.1 3 thích các hiện tượng và giải các bài toán liên quan. 2.3 2 2.4' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.3' AS code, 'Vận dụng kiến thức về nhiệt học để giải thích các hiện 2.1 3 tượng liên quan đến nhiệt độ và giải bài toán về nhiệt học 2.3 2 2.4' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.1' AS code, 'Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.3' AS code, 'Có khả năng đọc hiểu các tài liệu vật lý bằng tiếng Anh 3.3' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.1' AS code, 'Sau khi học xong môn học này, người học có thể: Áp dụng các giải thuật, kỹ thuật lập trình để giải quyết hiệu quả các bài toán thực tế.' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.2' AS code, 'Lựa chọn được giải thuật phù hợp cho một số bài toán lập trình thông qua phân tích và đánh giá độ phức tạp của giải thuật.' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.1' AS code, 'Tìm ra giải thuật thích hợp hoặc hình thành giải thuật mới cho bài toán từ những phân tích, đánh' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.2' AS code, 'giá các giải pháp/giải thuật đã có. Đề xuất phương án cải tiến giải thuật, chương trình sẵn có thông qua phân tích ưu, khuyết điểm.' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G3.1' AS code, 'Phát hiện vấn đề và xử lý trong giải bài toán bằng máy tính với C/C++.' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.1' AS code, 'Thể hiện thái độ làm việc chăm chỉ và chú ý đến chi tiết' AS d UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.2' AS code, 'Nhận thức được tầm ảnh hưởng của tổ chức dữ liệu đến thuật toán.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.1' AS code, 'Minh họa được tầm quan trọng của ngành CNPM trong CNTT.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.2' AS code, 'Minh họa được những lợi điểm của phương pháp hướng đối tượng trong CNPM.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.1' AS code, 'So sánh quy trình phát triển phần mềm và quy trình phát triển phần mềm HĐT.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.2' AS code, 'Khảo sát, xác định, phân tích và lập mô hình yêu cầu cho một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.3' AS code, 'Thiết kế và cài đặt các thành phần của một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.4' AS code, 'Kiểm thử các yêu cầu chất lượng của một hệ thống phần mềm.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong 1 nhóm.' AS d UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.2' AS code, 'Viết báo cáo khoa học, trình bày trước đám đông sử dụng phương pháp trình chiếu.' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G1.1' AS code, 'Minh họa được các khái niệm chính trong quản lý dự án' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G1.2' AS code, 'Phát hiện được tầm quan trọng của quản lý dự án' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G1.3' AS code, 'Chỉ rõ vai trò của những người tham gia dự án' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G2.1' AS code, 'Minh họa các khái niệm và vấn đề liên quan đến quản lý yêu cầu của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G2.2' AS code, 'Minh họa các khái niệm và vấn đề liên quan đến quản lý thời gian của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G2.3' AS code, 'Minh họa các khái niệm và vấn đề liên quan đến quản lý chi phí của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G2.4' AS code, 'Minh họa các khái niệm và vấn đề liên quan đến quản lý nhân lực của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G2.5' AS code, 'Minh họa các khái niệm và vấn đề liên quan đến quản lý rủi ro của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G2.6' AS code, 'Minh họa các khái niệm và vấn đề liên quan đến quản lý chất lượng và cấu hình của dự án phần mềm Phân tích, lập kế hoạch và quản lý yêu cầu của dự án' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G3.2' AS code, 'Quản lý thời gian và chi phí của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G3.3' AS code, 'Quản lý nhân lực của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G3.4' AS code, 'Quản lý chất lượng, rủi ro và cấu hình của dự án phần mềm' AS d UNION ALL
SELECT 'SOPM431679' AS cc, 'G4.1' AS code, 'Tìm kiếm tài liệu và đọc tài liệu chuyên ngành bằng' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa trong' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.2' AS code, 'kiểm thử phần mềm. Trình bày được test strategies, test type, test level và có' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.3' AS code, 'khả năng ứng dụng vào dự án cụ thể. Áp dụng được kĩ thuật thiết kế test case (test design' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.4' AS code, 'techniques) và ứng dụng vào trong dự án cụ thể. So sánh các loại defects' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.5' AS code, 'Viết được test report và có khả năng áp dụng vào một' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.1' AS code, 'dự án cụ thể Thiết kế test case cho mỗi yêu cầu kiểm thử.' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.2' AS code, 'Thực thi test case và ghi nhận lỗi.' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.3' AS code, 'Report và phân tích kết quả kiểm thử.' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.4' AS code, 'Sử dụng một trong những công cụ quản lí lỗi sau:' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.5' AS code, 'Bugzilla, JRA. Sử dụng một trong những công cụ kiểm thử tự động:' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G3.1' AS code, 'Selenium, Robotium, AutoIT. Làm việc trong nhóm, cùng nghiên cứu và trao đổi giải' AS d UNION ALL
SELECT 'SOTE431079' AS cc, 'G3.2' AS code, 'quyết vấn đề trong kiểm thử. Trình bày trước đám đông sử dụng phương tiện trình chiếu bằng tiếng Anh.' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G1.1' AS code, 'Chỉ rõ được lịch sử ra đời, vai trò và công dụng của ngôn ngữ mô hình hóa UML' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G2.1' AS code, 'Minh họa công dụng của các loại lược đồ trong UML' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G2.2' AS code, 'Minh họa ý nghĩa của những ký hiệu trong các loại lược đồ UML' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G2.3' AS code, 'Phát hiện được các đặc điểm chính của quy trình phát triển hợp nhất RUP' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G2.4' AS code, 'Vận dụng được các pha chính và các luồng công việc trong RUP vào quy trình phát triển phần mềm' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G3.1' AS code, 'Xác định được ý nghĩa của các lược đồ thiết kế sử dụng ngôn ngữ mô hình hóa UML' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G3.2' AS code, 'Sử dụng được một trong các công cụ thiết kế hỗ trợ UML để lập lược đồ thiết kế phần mềm' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G3.3' AS code, 'Sử dụng được các công cụ hỗ trợ từng giai đoạn trong quá trình phát triển một sản phẩm phần mềm' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G4.1' AS code, 'Tìm kiếm tài liệu và đọc tài liệu tiếng Anh' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G4.2' AS code, 'Tổng hợp tài liệu và viết báo cáo' AS d UNION ALL
SELECT 'TOEN430979' AS cc, 'G4.3' AS code, 'Trình bày trước đám đông' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G1.1' AS code, 'Phân tích và so sánh được các rủi ro hàng đầu đối với ứng dụng Web' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G1.2' AS code, 'Xây dựng được tư duy và ý thức về bảo mật ứng dụng Web' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G2.1' AS code, 'Phân tích được cơ chế hoạt động, xác thực, phân quyền của các ứng dụng Web' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được những giải pháp phòng chống các tấn công vào ứng dụng Web' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G3.1' AS code, 'Hệ thống hóa và phân loại được các thư viện phần mềm được sử dụng để giả lập tấn công, phát hiện và ngăn chặn các tấn công vào ứng dụng Web' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G3.2' AS code, 'Cài đặt các thư viện phần mềm để giả lập tấn công, phát hiện và ngăn chặn các tấn công vào ứng dụng Web' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d UNION ALL
SELECT 'WESE331479' AS cc, 'G4.3' AS code, 'Đọc hiểu tài liệu tiếng Anh chuyên ngành' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G1.1' AS code, 'Phân tích được tổng quan về mạng không dây và tiềm năng phát triển của mạng không dây. Chọn lựa các công nghệ truyền trên môi trường không dây, các phương pháp điều chế tín hiệu' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G1.2' AS code, 'Phân tích được các rủi ro và các mối đe dọa của mạng không dây, các công nghệ lớp vật lý của mạng không' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G1.3' AS code, 'dây, định dạng các frame quản lý Phân biệt được một số thông tin liên quan tới các chuẩn' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G1.4' AS code, 'mạng WLAN và WPAN, WWAN Phân tích được một số vấn đề liên quan tới an toàn mạng WLAN' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G2.1' AS code, 'Thực hiện được một số kỹ thuật phá vỡ an toàn mạng wireless' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện trong việc đề ra chính sách an toàn mạng Wireless' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong nhóm' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G3.2' AS code, 'Có khả năng trình bày lưu loát trước đám đông' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G4.1' AS code, 'Có khả năng kiểm tra kiến trúc an ninh mạng không dây' AS d UNION ALL
SELECT 'WISE432380' AS cc, 'G4.2' AS code, 'Có khả năng đánh giá một số công cụ tấn công mạng Wireless khoa học:' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G1.1' AS code, 'Giải thích các khái niệm cốt lõi của mô hình điện toán đám mây: cách sử dụng, đặc điểm, ưu điểm và thử thách khi sử dụng mô hình này.' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G1.2' AS code, 'Minh họa các khái niệm cơ bản về dịch vụ đám mây và mô tả cách sử dụng chúng trong các hệ thống đám mây' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G1.3' AS code, 'như Amazon S3 và Google App Engine. Xác định các nguyên tắc cơ bản trong việc quản lý tài nguyên trong điện toán đám mây.' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G2.1' AS code, 'Áp dụng các khái niệm cơ bản về data center để đánh giá tính được mất khi cân bằng giữa các yếu tố gồm: khả năng vận hành, hiệu quả và chi phí.' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G2.2' AS code, 'Sử dụng các dịch vụ đám mây trong thiết kế và thực hiện các giải pháp cho bài toán.' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G3.1' AS code, 'Làm việc nhóm hiệu quả' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G4.1' AS code, 'Đánh giá và lựa chọn giải pháp cụ thể về điện toán đám mây cho các bài toán trong thực tế.' AS d UNION ALL
SELECT 'CLCO332779' AS cc, 'G4.2' AS code, 'Phân tích các mô hình lập trình đám mây khác nhau và áp dụng chúng để giải quyết các vấn đề trên đám mây.' AS d
) v ON v.cc = c.course_code
WHERE NOT EXISTS (SELECT 1 FROM clos k WHERE k.course_id = c.id);

INSERT IGNORE INTO clo_pi_mapping (clo_id, pi_id, level)
SELECT k.id, pi.id, v.lv FROM (
SELECT 'CLAD432480' AS cc, 'G1.1' AS code, 'Trình bày được đặc điểm của các công nghệ cloud' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.2' AS code, 'Trình bày được đặc điểm của các ứng dụng, dịch' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.3' AS code, 'vụ mạng trên cloud Trình bày được đặc điểm thiết lập các chính sách' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.4' AS code, 'quản trị trên môi trường cloud Trình bày đặc điểm của các kỹ thuật quản trị' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G1.5' AS code, 'virtual networks, storage, application trên cloud Trình bày đặc điểm bảo mật trên cloud' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G2.1' AS code, 'Cài đặt và cấu hình được các máy ảo, mạng ảo' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G2.2' AS code, 'Cài đặt và cấu hình các dịch vụ, ứng dụng, thiết lập các chính sách quản trị hệ thống trên cloud' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G2.3' AS code, 'Cài đặt và cấu hình bảo mật, dự phòng trên cloud' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G4.1' AS code, 'trình chiếu Đánh giá và lựa chọn các công nghệ phù hợp cho' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CLAD432480' AS cc, 'G4.2' AS code, 'bài toán thực tế Kỹ năng xử lý các lỗi trong quá trình cài đặt và cấu hình các công nghệ mạng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.1' AS code, '- Giải thích được các khái niệm trong mô hình dữ liệu quan hệ: quan hệ, phụ thuộc hàm, các ràng buộc trên quan' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.2' AS code, 'hệ, siêu khóa, khóa chính, khóa dự tuyển, khóa ngoại - Giải thích được hệ tiên đề Armstrong, các khái niệm bao đóng của tập phụ thuộc hàm, bao đóng của tập thuộc tính. - Giải thích được thuật toán tìm bao đóng của tập thuộc tính, thuật toán xác định khóa. - Giải thích được khái niệm dạng chuẩn, các dạng chuẩn và tính chất tương ứng.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.1' AS code, '- Viết được biểu thức đại số quan hệ và câu truy vấn SQL để thực hiện một yêu cầu truy vấn dữ liệu. - Xác định được các phụ thuộc hàm giữa các thuộc tính trong cơ sở dữ liệu và khóa của lược đồ quan hệ. - Xác định được dạng chuẩn và chuẩn hóa được lược đồ' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.2' AS code, 'quan hệ. Giải thích được các thuật ngữ và các ký hiệu được sử dụng trong mô hình thực thể kết hợp. Giải thích được các bước chuyển một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.1' AS code, 'Phân tích một bài đặc tả cho trước để tạo nên một lược đồ CSDL sử dụng mô hình thực thể - kết hợp.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.2' AS code, 'Biến đổi một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.1' AS code, '- Giải thích được các khái niệm trong mô hình dữ liệu quan hệ: quan hệ, phụ thuộc hàm, các ràng buộc trên quan' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.2' AS code, 'hệ, siêu khóa, khóa chính, khóa dự tuyển, khóa ngoại - Giải thích được hệ tiên đề Armstrong, các khái niệm bao đóng của tập phụ thuộc hàm, bao đóng của tập thuộc tính. - Giải thích được thuật toán tìm bao đóng của tập thuộc tính, thuật toán xác định khóa. - Giải thích được khái niệm dạng chuẩn, các dạng chuẩn và tính chất tương ứng.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.1' AS code, '- Viết được biểu thức đại số quan hệ và câu truy vấn SQL để thực hiện một yêu cầu truy vấn dữ liệu. - Xác định được các phụ thuộc hàm giữa các thuộc tính trong cơ sở dữ liệu và khóa của lược đồ quan hệ. - Xác định được dạng chuẩn và chuẩn hóa được lược đồ' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.2' AS code, 'quan hệ. Giải thích được các thuật ngữ và các ký hiệu được sử dụng trong mô hình thực thể kết hợp. Giải thích được các bước chuyển một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G3.1' AS code, 'Giải quyết các vấn đề liên quan đến cơ sở dữ liệu theo nhóm' AS d, 'KTDL-2026' AS prog, 'PI4.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G3.2' AS code, 'Trình bày vấn đề dưới dạng văn bản, thư điện tử, đồ họa' AS d, 'KTDL-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.1' AS code, 'Phân tích một bài đặc tả cho trước để tạo nên một lược đồ CSDL sử dụng mô hình thực thể - kết hợp.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.2' AS code, 'Biến đổi một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.1' AS code, '- Giải thích được các khái niệm trong mô hình dữ liệu quan hệ: quan hệ, phụ thuộc hàm, các ràng buộc trên quan' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.2' AS code, 'hệ, siêu khóa, khóa chính, khóa dự tuyển, khóa ngoại - Giải thích được hệ tiên đề Armstrong, các khái niệm bao đóng của tập phụ thuộc hàm, bao đóng của tập thuộc tính. - Giải thích được thuật toán tìm bao đóng của tập thuộc tính, thuật toán xác định khóa. - Giải thích được khái niệm dạng chuẩn, các dạng chuẩn và tính chất tương ứng.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.1' AS code, '- Viết được biểu thức đại số quan hệ và câu truy vấn SQL để thực hiện một yêu cầu truy vấn dữ liệu. - Xác định được các phụ thuộc hàm giữa các thuộc tính trong cơ sở dữ liệu và khóa của lược đồ quan hệ. - Xác định được dạng chuẩn và chuẩn hóa được lược đồ' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.2' AS code, 'quan hệ. Giải thích được các thuật ngữ và các ký hiệu được sử dụng trong mô hình thực thể kết hợp. Giải thích được các bước chuyển một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G3.2' AS code, 'Trình bày vấn đề dưới dạng văn bản, thư điện tử, đồ họa' AS d, 'ATTT-2026' AS prog, 'PI5.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.1' AS code, 'Phân tích một bài đặc tả cho trước để tạo nên một lược đồ CSDL sử dụng mô hình thực thể - kết hợp.' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.2' AS code, 'Biến đổi một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.1' AS code, '- Giải thích được các khái niệm trong mô hình dữ liệu quan hệ: quan hệ, phụ thuộc hàm, các ràng buộc trên quan' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G1.2' AS code, 'hệ, siêu khóa, khóa chính, khóa dự tuyển, khóa ngoại - Giải thích được hệ tiên đề Armstrong, các khái niệm bao đóng của tập phụ thuộc hàm, bao đóng của tập thuộc tính. - Giải thích được thuật toán tìm bao đóng của tập thuộc tính, thuật toán xác định khóa. - Giải thích được khái niệm dạng chuẩn, các dạng chuẩn và tính chất tương ứng.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.1' AS code, '- Viết được biểu thức đại số quan hệ và câu truy vấn SQL để thực hiện một yêu cầu truy vấn dữ liệu. - Xác định được các phụ thuộc hàm giữa các thuộc tính trong cơ sở dữ liệu và khóa của lược đồ quan hệ. - Xác định được dạng chuẩn và chuẩn hóa được lược đồ' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G2.2' AS code, 'quan hệ. Giải thích được các thuật ngữ và các ký hiệu được sử dụng trong mô hình thực thể kết hợp. Giải thích được các bước chuyển một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.1' AS code, 'Phân tích một bài đặc tả cho trước để tạo nên một lược đồ CSDL sử dụng mô hình thực thể - kết hợp.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSY230184' AS cc, 'G4.2' AS code, 'Biến đổi một mô hình thực thể - kết hợp sang mô hình quan hệ' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp (MAC), chữ ký số' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.3' AS code, '(Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.1' AS code, 'dịch vụ an toàn (security services) thông tin Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều hành' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.2' AS code, 'Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã trong' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng máy tính' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ETHA332080' AS cc, 'G4.2' AS code, 'Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.3' AS code, '(MAC), chữ ký số (Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.2' AS code, 'máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.3' AS code, '(MAC), chữ ký số (Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.2' AS code, 'máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.3' AS code, '(MAC), chữ ký số (Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.2' AS code, 'máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.3' AS code, '(MAC), chữ ký số (Digital signature) Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.1' AS code, 'Áp dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính và an toàn mạng' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INSE330380' AS cc, 'G4.2' AS code, 'máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.1' AS code, 'Trình bày được đặc điểm của các công nghệ định tuyến, nguyên lý hoạt động của các giao thức định tuyến (RIP, OSPF, EIGRP)' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.2' AS code, 'Trình bày được đặc điểm của VLAN, đặc điểm và nguyên lý hoạt động của các giao thức VTP, STP, EtherChannel' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.3' AS code, 'Trình bày được đặc điểm của ACL, phân loại ACL và cấu hình các loại ACL' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.4' AS code, 'Trình bày đặc điểm của NAT, phân loại NAT và phương pháp cấu hình' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G1.5' AS code, 'Trình bày đặc điểm của mạng WAN, công nghệ mạng WAN: PPP, MPLS, VPN' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G2.1' AS code, 'Cài đặt và cấu hình được các giao thức định tuyến tĩnh và động (RIP, OSPF, EIGRP) với' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G2.2' AS code, 'IPv4 và IPv6 Cài đặt và cấu hình được VLAN, STP, VTP, EtherChannel, định tuyến cho các VLAN' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G2.3' AS code, 'Cài đặt và cấu hình được ACL, NAT, HSRP, PPP, MPLS, VPN trên thiết bị Cisco' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G4.1' AS code, 'Thiết lập yêu cầu, xác định chức năng, thiết kế mạng, đánh giá và lựa chọn các công nghệ phù hợp cho bài toán thực tế' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ADNT330580' AS cc, 'G4.2' AS code, 'Kỹ năng vận hành, xử lý các lỗi trong quá trình cài đặt và cấu hình các công nghệ mạng trên thiết bị phần cứng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDAN333977' AS cc, 'G2.1' AS code, 'thống dữ liệu lớn. Phân tích và sử dụng hợp lý Apache Hive, Pig, và Spark SQL để giải quyết bài toán trong lĩnh vực dữ liệu lớn.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDAN333977' AS cc, 'G3.1' AS code, 'Làm việc theo nhóm. Trình bày và giao tiếp hiệu quả, trực tiếp cũng như bằng văn bản.' AS d, 'KTDL-2026' AS prog, 'PI4.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDAN333977' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết kế, và hiện thực hóa một phần hệ thống xử lý dữ liệu lớn sử dụng Pig, Hive, Spark SQL' AS d, 'KTDL-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G1.1' AS code, 'Mô tả Trình bày tổng quan về dữ liệu lớn' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G1.2' AS code, 'Mô tả các kỹ thuật lưu trữ dữ liệu lớn' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G1.3' AS code, 'Mô tả các kỹ thuật xử lý dữ liệu lớn' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G2.1' AS code, 'Trình bày các thành phần của hệ thống dữ liệu lớn' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G2.2' AS code, 'So sánh công cụ hỗ trợ dữ liệu lớn' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng Apache Hive' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng Apache Spark' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.3' AS code, 'Cài đặt và sử dụng MongoDB' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.4' AS code, 'Sử dụng ngôn ngữ R trong phân tích dữ liệu lớn' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.1' AS code, 'Tìm kiếm tài liệu và đọc tài liệu tiếng Anh' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.2' AS code, 'Làm việc nhóm' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.3' AS code, 'Tổng hợp tài liệu và viết báo cáo' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.4' AS code, 'Trình bày trước đám đông' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G1.1' AS code, 'Mô tả Trình bày tổng quan về dữ liệu lớn' AS d, 'KTDL-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G1.2' AS code, 'Mô tả các kỹ thuật lưu trữ dữ liệu lớn' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G1.3' AS code, 'Mô tả các kỹ thuật xử lý dữ liệu lớn' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G2.1' AS code, 'Trình bày các thành phần của hệ thống dữ liệu lớn' AS d, 'KTDL-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G2.2' AS code, 'So sánh công cụ hỗ trợ dữ liệu lớn' AS d, 'KTDL-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng Apache Hive' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng Apache Spark' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.3' AS code, 'Cài đặt và sử dụng MongoDB' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G3.4' AS code, 'Sử dụng ngôn ngữ R trong phân tích dữ liệu lớn' AS d, 'KTDL-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.1' AS code, 'Tìm kiếm tài liệu và đọc tài liệu tiếng Anh' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.2' AS code, 'Làm việc nhóm' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.3' AS code, 'Tổng hợp tài liệu và viết báo cáo' AS d, 'KTDL-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'BDES333877' AS cc, 'G4.4' AS code, 'Trình bày trước đám đông' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.1' AS code, 'Trình bày được các thành phần của một hệ thống máy tính, mô hình máy tính nhiều cấp, tính toán được các thông số liên quan tới hiệu suất' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.2' AS code, 'Trình bày được vai trò, thông số, đặc điểm của một số thành phần liên quan như : chu kỳ lệnh, ngắt, IO, Bus' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.3' AS code, 'Trình bày được một số thông tin liên quan tới các loại bộ nhớ : cache, internal memory, external memory,' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.4' AS code, 'virtual memory Trình bày được kiến trúc một số loại xử lý của Intel' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.5' AS code, 'Trình bày được cách thức biểu diễn dữ liệu trong máy tính' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.6' AS code, 'Trình bày được cấu trúc tổng quát của chương trình hợp ngữ, các thành phần tạo nên chương trình hợp ngữ, thực' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.1' AS code, 'hiện chương trình hợp ngữ trên máy tính PC Dùng Debug để chạy từng bước chương trình hợp ngữ' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.1' AS code, 'Có khả năng sử dụng một số môi trường tích hợp để thực hiện bài toán bằng lập trình hợp ngữ (debug để phân tích, chạy thử từng bước, trình mô phỏng 8086,…)' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.2' AS code, 'Có khả năng dung hợp ngữ để giải quyết một số bài toán cơ bản khoa học:' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.1' AS code, 'Trình bày được các thành phần của một hệ thống máy tính, mô hình máy tính nhiều cấp, tính toán được các thông số liên quan tới hiệu suất' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.2' AS code, 'Trình bày được vai trò, thông số, đặc điểm của một số thành phần liên quan như : chu kỳ lệnh, ngắt, IO, Bus' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.3' AS code, 'Trình bày được một số thông tin liên quan tới các loại bộ nhớ : cache, internal memory, external memory,' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.4' AS code, 'virtual memory Trình bày được kiến trúc một số loại xử lý của Intel' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.5' AS code, 'Trình bày được cách thức biểu diễn dữ liệu trong máy tính' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.6' AS code, 'Trình bày được cấu trúc tổng quát của chương trình hợp ngữ, các thành phần tạo nên chương trình hợp ngữ, thực' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.1' AS code, 'hiện chương trình hợp ngữ trên máy tính PC Dùng Debug để chạy từng bước chương trình hợp ngữ' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.1' AS code, 'Có khả năng sử dụng một số môi trường tích hợp để thực hiện bài toán bằng lập trình hợp ngữ (debug để phân tích, chạy thử từng bước, trình mô phỏng 8086,…)' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.2' AS code, 'Có khả năng dung hợp ngữ để giải quyết một số bài toán cơ bản khoa học:' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.1' AS code, 'Trình bày được các thành phần của một hệ thống máy tính, mô hình máy tính nhiều cấp, tính toán được các thông số liên quan tới hiệu suất' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.2' AS code, 'Trình bày được vai trò, thông số, đặc điểm của một số thành phần liên quan như : chu kỳ lệnh, ngắt, IO, Bus' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.3' AS code, 'Trình bày được một số thông tin liên quan tới các loại bộ nhớ : cache, internal memory, external memory,' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.4' AS code, 'virtual memory Trình bày được kiến trúc một số loại xử lý của Intel' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.5' AS code, 'Trình bày được cách thức biểu diễn dữ liệu trong máy tính' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.6' AS code, 'Trình bày được cấu trúc tổng quát của chương trình hợp ngữ, các thành phần tạo nên chương trình hợp ngữ, thực' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.1' AS code, 'hiện chương trình hợp ngữ trên máy tính PC Dùng Debug để chạy từng bước chương trình hợp ngữ' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.1' AS code, 'Có khả năng sử dụng một số môi trường tích hợp để thực hiện bài toán bằng lập trình hợp ngữ (debug để phân tích, chạy thử từng bước, trình mô phỏng 8086,…)' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.2' AS code, 'Có khả năng dung hợp ngữ để giải quyết một số bài toán cơ bản khoa học:' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.1' AS code, 'Trình bày được các thành phần của một hệ thống máy tính, mô hình máy tính nhiều cấp, tính toán được các thông số liên quan tới hiệu suất' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.2' AS code, 'Trình bày được vai trò, thông số, đặc điểm của một số thành phần liên quan như : chu kỳ lệnh, ngắt, IO, Bus' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.3' AS code, 'Trình bày được một số thông tin liên quan tới các loại bộ nhớ : cache, internal memory, external memory,' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.4' AS code, 'virtual memory Trình bày được kiến trúc một số loại xử lý của Intel' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.5' AS code, 'Trình bày được cách thức biểu diễn dữ liệu trong máy tính' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G1.6' AS code, 'Trình bày được cấu trúc tổng quát của chương trình hợp ngữ, các thành phần tạo nên chương trình hợp ngữ, thực' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.1' AS code, 'hiện chương trình hợp ngữ trên máy tính PC Dùng Debug để chạy từng bước chương trình hợp ngữ' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.1' AS code, 'Có khả năng sử dụng một số môi trường tích hợp để thực hiện bài toán bằng lập trình hợp ngữ (debug để phân tích, chạy thử từng bước, trình mô phỏng 8086,…)' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CAAL230180' AS cc, 'G4.2' AS code, 'Có khả năng dung hợp ngữ để giải quyết một số bài toán cơ bản khoa học:' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.1' AS code, 'Trình bày được những đặc điểm cơ bản cần lưu ý' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.2' AS code, 'khi xây dựng hệ thống mạng Trình bày được đặc điểm của một số công cụ hỗ' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.3' AS code, 'trợ phổ biến trong xây dựng hệ thống mạng Trình bày được các giai đoạn thiết kế mạng theo PDIOO, Trình bày được vai trò của sơ đồ mạng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.4' AS code, 'trong quản trị mạng Trình bày phương pháp thiết kế mạng theo mô' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.5' AS code, 'hình 3 lớp: Core, Distribution, Access Trình bày được các bước thiết kế mạng LAN, WLAN; trình bày được các bước thiết kế mạng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G1.6' AS code, 'WAN Trình bày được phương pháp thiết kế mạng đảm' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G2.1' AS code, 'bảo tính bảo mật, tính sẵn sàng cho hệ thống Lập hồ sơ lấy thông tin về nhu cầu khách hàng, lập hồ sơ thiết kế hệ thống mạng' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G2.2' AS code, 'Thiết kế mạng LAN, WLAN, WAN theo yêu cầu' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G2.3' AS code, 'cụ thể, module quản trị mạng Thiết kế mạng đảm bảo tính bảo mật, tính sẵn' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'ATTT-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CNDE430780' AS cc, 'G4.1' AS code, 'Đánh giá và lựa chọn mô hình thiết kế phù hợp cho bài toán thực tế' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.1' AS code, 'Trình bày được các khái niệm cơ bản của khai phá dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.2' AS code, 'Trình bày được các bước chính của quá trình khai phá dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.3' AS code, 'Hiểu được ý nghĩa, các ứng dụng, và các thách thức của việc khai phá dữ liệu.' AS d, 'CNTT-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.1' AS code, 'Hiểu các loại thuộc tính của dữ liệu, áp dụng, và thực nghiệm được các thống kê mô tả trên dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.2' AS code, 'Hiểu, áp dụng, và thực nghiệm được các đồ thị trực quan hóa dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.3' AS code, 'Hiểu, vận dụng, và thực nghiệm được các độ đo tương tự giữa các đối tượng dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.4' AS code, 'Hiểu, áp dụng, và thực nghiệm được các bước của quá trình tiền xử lý dữ liệu: làm sạch, tích hợp, thu giảm, biến đổi và rời rạc hóa dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.1' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích luật kết hợp' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.2' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân loại' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.3' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán gom cụm' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.4' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích ngoại biên' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.1' AS code, 'Trình bày được các khái niệm cơ bản của khai phá dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.2' AS code, 'Trình bày được các bước chính của quá trình khai phá dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.3' AS code, 'Hiểu được ý nghĩa, các ứng dụng, và các thách thức của việc khai phá dữ liệu.' AS d, 'KTDL-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.1' AS code, 'Hiểu các loại thuộc tính của dữ liệu, áp dụng, và thực nghiệm được các thống kê mô tả trên dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.2' AS code, 'Hiểu, áp dụng, và thực nghiệm được các đồ thị trực quan hóa dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.3' AS code, 'Hiểu, vận dụng, và thực nghiệm được các độ đo tương tự giữa các đối tượng dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.4' AS code, 'Hiểu, áp dụng, và thực nghiệm được các bước của quá trình tiền xử lý dữ liệu: làm sạch, tích hợp, thu giảm, biến đổi và rời rạc hóa dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.1' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích luật kết hợp' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.2' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân loại' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.3' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán gom cụm' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.4' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích ngoại biên' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.1' AS code, 'Trình bày được các khái niệm cơ bản của khai phá dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.2' AS code, 'Trình bày được các bước chính của quá trình khai phá dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G1.3' AS code, 'Hiểu được ý nghĩa, các ứng dụng, và các thách thức của việc khai phá dữ liệu.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.1' AS code, 'Hiểu các loại thuộc tính của dữ liệu, áp dụng, và thực nghiệm được các thống kê mô tả trên dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.2' AS code, 'Hiểu, áp dụng, và thực nghiệm được các đồ thị trực quan hóa dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.3' AS code, 'Hiểu, vận dụng, và thực nghiệm được các độ đo tương tự giữa các đối tượng dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G2.4' AS code, 'Hiểu, áp dụng, và thực nghiệm được các bước của quá trình tiền xử lý dữ liệu: làm sạch, tích hợp, thu giảm, biến đổi và rời rạc hóa dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.1' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích luật kết hợp' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.2' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân loại' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.3' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán gom cụm' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G3.4' AS code, 'Hiểu và áp dụng, thực nghiệm và đánh giá được các thuật toán phân tích ngoại biên' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DAMI330484' AS cc, 'G4.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.1' AS code, 'Xây dựng được các cấu trúc dữ liệu bao gồm danh sách,' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.2' AS code, 'hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm Xây dựng được các thuật toán xử lý trên các cấu trúc dữ' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.1' AS code, 'liệu Lựa chọn một cấu trúc dữ liệu phù hợp cho một bài toán cụ thể' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.2' AS code, 'Hiện thực các cấu trúc dữ liệu và giải thuật trên máy tính' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G4.1' AS code, 'Xây dựng phần mềm vận dụng các cấu trúc dữ liệu và giải thuật gồm danh sách, hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.1' AS code, 'Xây dựng được các cấu trúc dữ liệu bao gồm danh sách,' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.2' AS code, 'hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm Xây dựng được các thuật toán xử lý trên các cấu trúc dữ' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.1' AS code, 'liệu Lựa chọn một cấu trúc dữ liệu phù hợp cho một bài toán cụ thể' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.2' AS code, 'Hiện thực các cấu trúc dữ liệu và giải thuật trên máy tính' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d, 'KTDL-2026' AS prog, 'PI4.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'KTDL-2026' AS prog, 'PI5.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G4.1' AS code, 'Xây dựng phần mềm vận dụng các cấu trúc dữ liệu và giải thuật gồm danh sách, hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.1' AS code, 'Xây dựng được các cấu trúc dữ liệu bao gồm danh sách,' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.2' AS code, 'hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm Xây dựng được các thuật toán xử lý trên các cấu trúc dữ' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.1' AS code, 'liệu Lựa chọn một cấu trúc dữ liệu phù hợp cho một bài toán cụ thể' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.2' AS code, 'Hiện thực các cấu trúc dữ liệu và giải thuật trên máy tính' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d, 'ATTT-2026' AS prog, 'PI4.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'ATTT-2026' AS prog, 'PI5.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G4.1' AS code, 'Xây dựng phần mềm vận dụng các cấu trúc dữ liệu và giải thuật gồm danh sách, hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.1' AS code, 'Xây dựng được các cấu trúc dữ liệu bao gồm danh sách,' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G1.2' AS code, 'hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm Xây dựng được các thuật toán xử lý trên các cấu trúc dữ' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.1' AS code, 'liệu Lựa chọn một cấu trúc dữ liệu phù hợp cho một bài toán cụ thể' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G2.2' AS code, 'Hiện thực các cấu trúc dữ liệu và giải thuật trên máy tính' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DASA230179' AS cc, 'G4.1' AS code, 'Xây dựng phần mềm vận dụng các cấu trúc dữ liệu và giải thuật gồm danh sách, hàng đợi, ngăn xếp, cây nhị phân tìm kiếm, bảng băm' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.1' AS code, 'Nhận diện và phân tích được các nguy cơ và các kiểu tấn công vào cơ sở dữ liệu.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.2' AS code, 'Nâng cao ý thức về tầm quan trọng của việc bảo mật cơ sở dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.1' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển truy cập dữ liệu và phân quyền người dùng' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được các kỹ thuật chống truy cập trực tiếp vào dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.3' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển dữ liệu đầu vào' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.4' AS code, 'Tóm tắt và so sánh được các phương pháp audit trên cơ sở dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng các tính năng bảo mật trong các hệ quản trị cơ sở dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng các công cụ, phần mềm hỗ trợ để bảo mật cơ sở dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.3' AS code, 'Đọc hiểu được tài liệu tiếng Anh chuyên ngành' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.1' AS code, 'Nhận diện và phân tích được các nguy cơ và các kiểu tấn công vào cơ sở dữ liệu.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.2' AS code, 'Nâng cao ý thức về tầm quan trọng của việc bảo mật cơ sở dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.1' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển truy cập dữ liệu và phân quyền người dùng' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được các kỹ thuật chống truy cập trực tiếp vào dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.3' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển dữ liệu đầu vào' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.4' AS code, 'Tóm tắt và so sánh được các phương pháp audit trên cơ sở dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng các tính năng bảo mật trong các hệ quản trị cơ sở dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng các công cụ, phần mềm hỗ trợ để bảo mật cơ sở dữ liệu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.3' AS code, 'Đọc hiểu được tài liệu tiếng Anh chuyên ngành' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.1' AS code, 'Nhận diện và phân tích được các nguy cơ và các kiểu tấn công vào cơ sở dữ liệu.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G1.2' AS code, 'Nâng cao ý thức về tầm quan trọng của việc bảo mật cơ sở dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.1' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển truy cập dữ liệu và phân quyền người dùng' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được các kỹ thuật chống truy cập trực tiếp vào dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.3' AS code, 'Tóm tắt và so sánh được các phương pháp điều khiển dữ liệu đầu vào' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G2.4' AS code, 'Tóm tắt và so sánh được các phương pháp audit trên cơ sở dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.1' AS code, 'Cài đặt và sử dụng các tính năng bảo mật trong các hệ quản trị cơ sở dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G3.2' AS code, 'Cài đặt và sử dụng các công cụ, phần mềm hỗ trợ để bảo mật cơ sở dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DBSE431284' AS cc, 'G4.3' AS code, 'Đọc hiểu được tài liệu tiếng Anh chuyên ngành' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.1' AS code, 'Trình bày được các mục tiêu của an toàn thông tin, các điểm yếu, mối nguy, rủi ro tác động đến an toàn máy tính ở các khía cạnh như HDH, phần mềm, cơ sở dữ liệu, mạng máy tính…' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.2' AS code, 'Trình bày được các khái niệm, thuật toán cốt lõi và phạm vi ứng dụng của mật mã như mã hoá (encryption), băm (hash), mã xác thực thông điệp (MAC), chữ ký số (Digital signature)' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.3' AS code, 'Giải thích được các tác động lên an toàn máy tính và mạng máy tính do điểm yếu nội tại và mối nguy bên ngoài' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G1.4' AS code, 'Giải thích được khía cạnh tác động, ứng dụng của các kỹ thuật/công cụ mã hoá (Cryptographic primitives) lên các dịch vụ an toàn (security services) thông tin' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.1' AS code, 'Chứng tỏ được kỹ năng code để chống các lỗi khai thác điểm yếu code, điểm yếu cơ sở dữ liệu, hệ điều' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.2' AS code, 'hành Xây dựng các luật lọc và cấu hình Packet-filter firewall sử dụng IPtables' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.3' AS code, 'Chứng tỏ được độ an toàn của các thuật toán mã hoá' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G2.4' AS code, 'Chứng tỏ được kỹ năng vận dụng các kỹ thuật mã' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G3.2' AS code, 'Tăng cường năng lực ngoại ngữ' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G4.1' AS code, 'Khả năng phân tích và sử dụng kiến thức của các môn học trước trong CTDT để giải thích hoặc phân tích giải quyết các vấn đề trong lĩnh vực an toàn máy tính' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIFO432180' AS cc, 'G4.2' AS code, 'và an toàn mạng máy tính Vận dụng được kiến thức an toàn thông tin trong lĩnh vực sử dụng máy tính và sử dụng thông tin trên mạng học:' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.1' AS code, 'Áp dụng được kiến thức cơ bản về logic mệnh đề, logic vị từ, suy diễn logic để kiểm tra một chứng minh đúng hay sai.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.2' AS code, 'Áp dụng được phương pháp biểu đồ Karnaugh tìm công thức đa thức tối tiểu.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.3' AS code, 'Xây dựng được biểu đồ Hasse từ một quan hệ thứ thứ tự. Áp dụng biểu đồ Hasse tìm phần tử lớn nhất , phần tử nhỏ nhất.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.1' AS code, 'Giải thích được các phương pháp biểu diễn đồ thị bằng ma trận trên máy tính.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.2' AS code, 'Cài đặt được các giải thuật (BFS, DFS, Prim, Kruskal, Dijkstra, Ford-Bellman, Floyd...) trong LTĐT.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.1' AS code, 'Phân tích, lập luận để chỉ ra một quan hệ là tương đương, thứ thự, hay không là hai quan hệ đó.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, nghiêm túc.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.1' AS code, 'Áp dụng được kiến thức cơ bản về logic mệnh đề, logic vị từ, suy diễn logic để kiểm tra một chứng minh đúng hay sai.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.2' AS code, 'Áp dụng được phương pháp biểu đồ Karnaugh tìm công thức đa thức tối tiểu.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.3' AS code, 'Xây dựng được biểu đồ Hasse từ một quan hệ thứ thứ tự. Áp dụng biểu đồ Hasse tìm phần tử lớn nhất , phần tử nhỏ nhất.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.1' AS code, 'Giải thích được các phương pháp biểu diễn đồ thị bằng ma trận trên máy tính.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.2' AS code, 'Cài đặt được các giải thuật (BFS, DFS, Prim, Kruskal, Dijkstra, Ford-Bellman, Floyd...) trong LTĐT.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.1' AS code, 'Phân tích, lập luận để chỉ ra một quan hệ là tương đương, thứ thự, hay không là hai quan hệ đó.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, nghiêm túc.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.1' AS code, 'Áp dụng được kiến thức cơ bản về logic mệnh đề, logic vị từ, suy diễn logic để kiểm tra một chứng minh đúng hay sai.' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.2' AS code, 'Áp dụng được phương pháp biểu đồ Karnaugh tìm công thức đa thức tối tiểu.' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.3' AS code, 'Xây dựng được biểu đồ Hasse từ một quan hệ thứ thứ tự. Áp dụng biểu đồ Hasse tìm phần tử lớn nhất , phần tử nhỏ nhất.' AS d, 'ATTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.1' AS code, 'Giải thích được các phương pháp biểu diễn đồ thị bằng ma trận trên máy tính.' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.2' AS code, 'Cài đặt được các giải thuật (BFS, DFS, Prim, Kruskal, Dijkstra, Ford-Bellman, Floyd...) trong LTĐT.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.1' AS code, 'Phân tích, lập luận để chỉ ra một quan hệ là tương đương, thứ thự, hay không là hai quan hệ đó.' AS d, 'ATTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, nghiêm túc.' AS d, 'ATTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.1' AS code, 'Áp dụng được kiến thức cơ bản về logic mệnh đề, logic vị từ, suy diễn logic để kiểm tra một chứng minh đúng hay sai.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.2' AS code, 'Áp dụng được phương pháp biểu đồ Karnaugh tìm công thức đa thức tối tiểu.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G1.3' AS code, 'Xây dựng được biểu đồ Hasse từ một quan hệ thứ thứ tự. Áp dụng biểu đồ Hasse tìm phần tử lớn nhất , phần tử nhỏ nhất.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.1' AS code, 'Giải thích được các phương pháp biểu diễn đồ thị bằng ma trận trên máy tính.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G2.2' AS code, 'Cài đặt được các giải thuật (BFS, DFS, Prim, Kruskal, Dijkstra, Ford-Bellman, Floyd...) trong LTĐT.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.1' AS code, 'Phân tích, lập luận để chỉ ra một quan hệ là tương đương, thứ thự, hay không là hai quan hệ đó.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIGR230485' AS cc, 'G3.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, nghiêm túc.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.1' AS code, 'Sau khi học xong học phần này, người học có thể: Phân loại các vấn đề trong xử lý ảnh số và đề xuất các giải pháp phù hợp.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.2' AS code, 'Cài đặt và đánh giá được các thuật toán cho một số vấn đề cơ bản xử lý ảnh số.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.3' AS code, 'Tư duy một cách hệ thống và toàn diện cho một số vấn đề cơ bản xử lý ảnh số.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G2.4' AS code, 'Hình thành được tinh thần học tập chăm chỉ, trung thực.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G3.2' AS code, 'Cải thiện kỹ năng soạn slide báo cáo và thuyết trình.' AS d, 'KTDL-2026' AS prog, 'PI5.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G3.3' AS code, 'Đọc hiểu, tìm kiếm tài liệu bằng tiếng Anh.' AS d, 'KTDL-2026' AS prog, 'PI5.3' AS pi, 'R' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết lập yêu cầu, xác định chức năng, lập mô hình cho một số vấn đề cơ bản của xử lý ảnh số.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'DIPR430685' AS cc, 'G4.2' AS code, 'Phân tích, thiết kế, cài đặt được phần mềm cho một số vấn đề cơ bản của xử lý ảnh số.' AS d, 'KTDL-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.1' AS code, 'Phân biệt được các khái niệm và một số ứng dụng của hệ thống nhúng trong thực tế.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.2' AS code, 'Phân tích được các thành phần và vai trò của chúng trong hệ nhúng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.3' AS code, 'Phân tích được các bước thiết kế, phát triển, cài đặt hệ thống nhúng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.4' AS code, 'Phân tích được các thành phần trong mô hình lập trình của vi điều khiển ARM' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.5' AS code, 'Khai thác được một số lệnh cơ bản trong tập lệnh của ARM' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G1.6' AS code, 'Tạo một dự án trong Keil C để lập trình một số ứng dụng nhúng cơ bản' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G2.1' AS code, 'Phân tích và viết ứng dụng nhúng cơ bản theo yêu cầu đơn giản cho trước' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G2.2' AS code, 'Xây dựng sơ đồ nguyên lý một số ứng dụng nhúng cơ bản' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong một nhóm' AS d, 'ATTT-2026' AS prog, 'PI4.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết lập yêu cầu, lập mô hình cho hệ thống nhúng đơn giản' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'ESYS431080' AS cc, 'G4.2' AS code, 'Triển khai phần mềm cho một số ứng dụng nhúng cơ bản khoa học:' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.1' AS code, 'đầu ra năng lực CDIO - Trình bày được các kiến thức cơ bản về Nhà nước và pháp luật 1.1.1' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.2' AS code, '- Phân tích được các quy định của pháp luật Việt Nam trong các ngành luật cơ bản như Luật dân sự, Luật 1.1.1 2 hình sự, Luật hôn nhân gia đình' AS d, 'CNTT-2026' AS prog, 'PI2.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.3' AS code, '- Phân tích được quyền và nghĩa vụ pháp lý của chủ 1.1.1 thể trong một quan hệ pháp luật nhất định' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.1' AS code, '- Vận dụng, liên hệ kiến thức đã học để giải quyết các vấn đề pháp lý phát sinh trong thực tế 2.2.4' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.2' AS code, '- Kỹ năng đọc hiểu được các thuật ngữ pháp lý 3.1.1' AS d, 'CNTT-2026' AS prog, 'PI2.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết 3.1.2 3 các vấn đề pháp lý liên quan' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.1' AS code, 'Tuân thủ các quy định pháp luật 2.5.1' AS d, 'CNTT-2026' AS prog, 'PI2.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.2' AS code, '- Thực hiện các nghĩa vụ công dân, tuân thủ nội quy, quy chế 2.5.2' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.1' AS code, 'đầu ra năng lực CDIO - Trình bày được các kiến thức cơ bản về Nhà nước và pháp luật 1.1.1' AS d, 'KTDL-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.2' AS code, '- Phân tích được các quy định của pháp luật Việt Nam trong các ngành luật cơ bản như Luật dân sự, Luật 1.1.1 2 hình sự, Luật hôn nhân gia đình' AS d, 'KTDL-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.3' AS code, '- Phân tích được quyền và nghĩa vụ pháp lý của chủ 1.1.1 thể trong một quan hệ pháp luật nhất định' AS d, 'KTDL-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.1' AS code, '- Vận dụng, liên hệ kiến thức đã học để giải quyết các vấn đề pháp lý phát sinh trong thực tế 2.2.4' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.2' AS code, '- Kỹ năng đọc hiểu được các thuật ngữ pháp lý 3.1.1' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết 3.1.2 3 các vấn đề pháp lý liên quan' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.1' AS code, 'Tuân thủ các quy định pháp luật 2.5.1' AS d, 'KTDL-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.2' AS code, '- Thực hiện các nghĩa vụ công dân, tuân thủ nội quy, quy chế 2.5.2' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.1' AS code, 'đầu ra năng lực CDIO - Trình bày được các kiến thức cơ bản về Nhà nước và pháp luật 1.1.1' AS d, 'ATTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.2' AS code, '- Phân tích được các quy định của pháp luật Việt Nam trong các ngành luật cơ bản như Luật dân sự, Luật 1.1.1 2 hình sự, Luật hôn nhân gia đình' AS d, 'ATTT-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.3' AS code, '- Phân tích được quyền và nghĩa vụ pháp lý của chủ 1.1.1 thể trong một quan hệ pháp luật nhất định' AS d, 'ATTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.1' AS code, '- Vận dụng, liên hệ kiến thức đã học để giải quyết các vấn đề pháp lý phát sinh trong thực tế 2.2.4' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.2' AS code, '- Kỹ năng đọc hiểu được các thuật ngữ pháp lý 3.1.1' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết 3.1.2 3 các vấn đề pháp lý liên quan' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.1' AS code, 'Tuân thủ các quy định pháp luật 2.5.1' AS d, 'ATTT-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.2' AS code, '- Thực hiện các nghĩa vụ công dân, tuân thủ nội quy, quy chế 2.5.2' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.1' AS code, 'đầu ra năng lực CDIO - Trình bày được các kiến thức cơ bản về Nhà nước và pháp luật 1.1.1' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.2' AS code, '- Phân tích được các quy định của pháp luật Việt Nam trong các ngành luật cơ bản như Luật dân sự, Luật 1.1.1 2 hình sự, Luật hôn nhân gia đình' AS d, 'CNTT-VN-2026' AS prog, 'PI2.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G1.3' AS code, '- Phân tích được quyền và nghĩa vụ pháp lý của chủ 1.1.1 thể trong một quan hệ pháp luật nhất định' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.1' AS code, '- Vận dụng, liên hệ kiến thức đã học để giải quyết các vấn đề pháp lý phát sinh trong thực tế 2.2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.2' AS code, '- Kỹ năng đọc hiểu được các thuật ngữ pháp lý 3.1.1' AS d, 'CNTT-VN-2026' AS prog, 'PI2.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết 3.1.2 3 các vấn đề pháp lý liên quan' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.1' AS code, 'Tuân thủ các quy định pháp luật 2.5.1' AS d, 'CNTT-VN-2026' AS prog, 'PI2.2' AS pi, 'I' AS lv UNION ALL
SELECT 'GELA236939' AS cc, 'G3.2' AS code, '- Thực hiện các nghĩa vụ công dân, tuân thủ nội quy, quy chế 2.5.2' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.1' AS code, 'Giải thích được các phương pháp biểu diễn dữ liệu trên máy tính.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.2' AS code, 'Áp dụng được các phép toán số học và logic cơ bản để giải quyết bài toán lập trình C/C++.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.1' AS code, 'Xây dựng được chương trình máy tính với C/C++ trong môi trường MS Visual Studio.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.2' AS code, 'Ứng dụng các kiểu dữ liệu cơ bản, biến, hằng, các phép toán và cấu trúc điều khiển của ngôn ngữ C/C++ trong lập trình giải các bài toán đơn giản.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.3' AS code, 'Sử dụng được kiểu dữ liệu trừu tượng, mảng, chuỗi, hàm, các lệnh nhập/xuất có định dạng trên chương trình viết bằng C/C++.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.1' AS code, 'Vận dụng lưu đồ khối vào tư duy giải thuật cho bài toán lập trình.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.2' AS code, 'Giải bài toán theo hướng tiếp cận có tính hệ thống bằng lưu đồ khối.' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.1' AS code, 'Phát hiện và xử lý vấn đề trong giải bài toán lập trình.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, chú ý đến chi tiết và phong cách lập trình chuyên nghiệp.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.1' AS code, 'Giải thích được các phương pháp biểu diễn dữ liệu trên máy tính.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.2' AS code, 'Áp dụng được các phép toán số học và logic cơ bản để giải quyết bài toán lập trình C/C++.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.1' AS code, 'Xây dựng được chương trình máy tính với C/C++ trong môi trường MS Visual Studio.' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.2' AS code, 'Ứng dụng các kiểu dữ liệu cơ bản, biến, hằng, các phép toán và cấu trúc điều khiển của ngôn ngữ C/C++ trong lập trình giải các bài toán đơn giản.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.3' AS code, 'Sử dụng được kiểu dữ liệu trừu tượng, mảng, chuỗi, hàm, các lệnh nhập/xuất có định dạng trên chương trình viết bằng C/C++.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.1' AS code, 'Vận dụng lưu đồ khối vào tư duy giải thuật cho bài toán lập trình.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.2' AS code, 'Giải bài toán theo hướng tiếp cận có tính hệ thống bằng lưu đồ khối.' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.1' AS code, 'Phát hiện và xử lý vấn đề trong giải bài toán lập trình.' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, chú ý đến chi tiết và phong cách lập trình chuyên nghiệp.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.1' AS code, 'Giải thích được các phương pháp biểu diễn dữ liệu trên máy tính.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.2' AS code, 'Áp dụng được các phép toán số học và logic cơ bản để giải quyết bài toán lập trình C/C++.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.1' AS code, 'Xây dựng được chương trình máy tính với C/C++ trong môi trường MS Visual Studio.' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.2' AS code, 'Ứng dụng các kiểu dữ liệu cơ bản, biến, hằng, các phép toán và cấu trúc điều khiển của ngôn ngữ C/C++ trong lập trình giải các bài toán đơn giản.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.3' AS code, 'Sử dụng được kiểu dữ liệu trừu tượng, mảng, chuỗi, hàm, các lệnh nhập/xuất có định dạng trên chương trình viết bằng C/C++.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.1' AS code, 'Vận dụng lưu đồ khối vào tư duy giải thuật cho bài toán lập trình.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.2' AS code, 'Giải bài toán theo hướng tiếp cận có tính hệ thống bằng lưu đồ khối.' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.1' AS code, 'Phát hiện và xử lý vấn đề trong giải bài toán lập trình.' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, chú ý đến chi tiết và phong cách lập trình chuyên nghiệp.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.1' AS code, 'Giải thích được các phương pháp biểu diễn dữ liệu trên máy tính.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G1.2' AS code, 'Áp dụng được các phép toán số học và logic cơ bản để giải quyết bài toán lập trình C/C++.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.1' AS code, 'Xây dựng được chương trình máy tính với C/C++ trong môi trường MS Visual Studio.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.2' AS code, 'Ứng dụng các kiểu dữ liệu cơ bản, biến, hằng, các phép toán và cấu trúc điều khiển của ngôn ngữ C/C++ trong lập trình giải các bài toán đơn giản.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G2.3' AS code, 'Sử dụng được kiểu dữ liệu trừu tượng, mảng, chuỗi, hàm, các lệnh nhập/xuất có định dạng trên chương trình viết bằng C/C++.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.1' AS code, 'Vận dụng lưu đồ khối vào tư duy giải thuật cho bài toán lập trình.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G3.2' AS code, 'Giải bài toán theo hướng tiếp cận có tính hệ thống bằng lưu đồ khối.' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.1' AS code, 'Phát hiện và xử lý vấn đề trong giải bài toán lập trình.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'INPR130285' AS cc, 'G4.2' AS code, 'Thể hiện thái độ làm việc chăm chỉ, chú ý đến chi tiết và phong cách lập trình chuyên nghiệp.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G1.1' AS code, 'Giải thích các khái niệm cơ bản, giải thích được các thuật ngữ. Giải thích cấu trúc các thành phần của hệ thống thông tin và phân biệt các hệ thống thông tin.' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G1.2' AS code, 'Giải thích được các mô hình phát triển hệ thống, các kỹ thuật thu thập thông tin, phân tích và đặc tả yêu cầu, các mô hình thiết kế' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G2.1' AS code, 'Ứng dụng được UML trong phân tích và thiết kế thành phần chức năng của một HTTT.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G2.2' AS code, 'Ứng dụng được UML trong phân tích và thiết kế thành phần dữ liệu của một HTTT.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G4.1' AS code, 'Vận dụng kiến thức của môn học để phân tích và thiết kế một hệ thống thông tin' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G1.1' AS code, 'Giải thích các khái niệm cơ bản, giải thích được các thuật ngữ. Giải thích cấu trúc các thành phần của hệ thống thông tin và phân biệt các hệ thống thông tin.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G1.2' AS code, 'Giải thích được các mô hình phát triển hệ thống, các kỹ thuật thu thập thông tin, phân tích và đặc tả yêu cầu, các mô hình thiết kế' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G2.1' AS code, 'Ứng dụng được UML trong phân tích và thiết kế thành phần chức năng của một HTTT.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G2.2' AS code, 'Ứng dụng được UML trong phân tích và thiết kế thành phần dữ liệu của một HTTT.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G3.1' AS code, 'Giải quyết theo nhóm các vấn đề liên quan đến phân tích và thiết kế HTTT' AS d, 'CNTT-VN-2026' AS prog, 'PI4.1' AS pi, 'R' AS lv UNION ALL
SELECT 'ISAD330384' AS cc, 'G4.1' AS code, 'Vận dụng kiến thức của môn học để phân tích và thiết kế một hệ thống thông tin' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.1' AS code, '- Trình bày được khái niệm về tư tưởng Hồ Chí Minh 1.1.1' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.2' AS code, '- Nêu được những cơ sở hình thành tư tưởng Hồ Chí 1.1.1' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.3' AS code, 'Minh.. - Kể tên được hệ thống quan điểm tư tưởng Hồ Chí Minh 1.1.1' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.4' AS code, '- Trình bày được vai trò của tư tưởng Hồ Chí Minh đối 1.1.1 2 với sự thắng lợi của cách mạng Việt Nam và cách mạng' AS d, 'CNTT-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.1' AS code, 'thế giới. - Trình bày được cơ sở lý luận của Chủ ngĩa Mác Lênin và 1.1.1 2 tư tưởng Hồ Chí Minh trong đường lối của Đảng và Nhà' AS d, 'CNTT-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.2' AS code, 'nước. - Kỹ năng tự tìm kiếm tài liệu liên quan đến môn học và 2.2.3 3 trình bày được nội dung của các tài liệu này.' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết các 3.1.2 3 vấn đề liên quan đến nội dung môn học.' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G3.1' AS code, '- Thực hiện trách nhiệm công dân, ý thức kỷ luật và thái 2.5.1 2 độ nghề nghiệp đúng đắn.' AS d, 'CNTT-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.1' AS code, '- Trình bày được khái niệm về tư tưởng Hồ Chí Minh 1.1.1' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.2' AS code, '- Nêu được những cơ sở hình thành tư tưởng Hồ Chí 1.1.1' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.3' AS code, 'Minh.. - Kể tên được hệ thống quan điểm tư tưởng Hồ Chí Minh 1.1.1' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.4' AS code, '- Trình bày được vai trò của tư tưởng Hồ Chí Minh đối 1.1.1 2 với sự thắng lợi của cách mạng Việt Nam và cách mạng' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.1' AS code, 'thế giới. - Trình bày được cơ sở lý luận của Chủ ngĩa Mác Lênin và 1.1.1 2 tư tưởng Hồ Chí Minh trong đường lối của Đảng và Nhà' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.2' AS code, 'nước. - Kỹ năng tự tìm kiếm tài liệu liên quan đến môn học và 2.2.3 3 trình bày được nội dung của các tài liệu này.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết các 3.1.2 3 vấn đề liên quan đến nội dung môn học.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G3.1' AS code, '- Thực hiện trách nhiệm công dân, ý thức kỷ luật và thái 2.5.1 2 độ nghề nghiệp đúng đắn.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.1' AS code, '- Trình bày được khái niệm về tư tưởng Hồ Chí Minh 1.1.1' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.2' AS code, '- Nêu được những cơ sở hình thành tư tưởng Hồ Chí 1.1.1' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.3' AS code, 'Minh.. - Kể tên được hệ thống quan điểm tư tưởng Hồ Chí Minh 1.1.1' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.4' AS code, '- Trình bày được vai trò của tư tưởng Hồ Chí Minh đối 1.1.1 2 với sự thắng lợi của cách mạng Việt Nam và cách mạng' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.1' AS code, 'thế giới. - Trình bày được cơ sở lý luận của Chủ ngĩa Mác Lênin và 1.1.1 2 tư tưởng Hồ Chí Minh trong đường lối của Đảng và Nhà' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.2' AS code, 'nước. - Kỹ năng tự tìm kiếm tài liệu liên quan đến môn học và 2.2.3 3 trình bày được nội dung của các tài liệu này.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết các 3.1.2 3 vấn đề liên quan đến nội dung môn học.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G3.1' AS code, '- Thực hiện trách nhiệm công dân, ý thức kỷ luật và thái 2.5.1 2 độ nghề nghiệp đúng đắn.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.1' AS code, '- Trình bày được khái niệm về tư tưởng Hồ Chí Minh 1.1.1' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.2' AS code, '- Nêu được những cơ sở hình thành tư tưởng Hồ Chí 1.1.1' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.3' AS code, 'Minh.. - Kể tên được hệ thống quan điểm tư tưởng Hồ Chí Minh 1.1.1' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G1.4' AS code, '- Trình bày được vai trò của tư tưởng Hồ Chí Minh đối 1.1.1 2 với sự thắng lợi của cách mạng Việt Nam và cách mạng' AS d, 'CNTT-VN-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.1' AS code, 'thế giới. - Trình bày được cơ sở lý luận của Chủ ngĩa Mác Lênin và 1.1.1 2 tư tưởng Hồ Chí Minh trong đường lối của Đảng và Nhà' AS d, 'CNTT-VN-2026' AS prog, 'PI2.2' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.2' AS code, 'nước. - Kỹ năng tự tìm kiếm tài liệu liên quan đến môn học và 2.2.3 3 trình bày được nội dung của các tài liệu này.' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G2.3' AS code, '- Kỹ năng làm việc nhóm để thảo luận và giải quyết các 3.1.2 3 vấn đề liên quan đến nội dung môn học.' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT120314' AS cc, 'G3.1' AS code, '- Thực hiện trách nhiệm công dân, ý thức kỷ luật và thái 2.5.1 2 độ nghề nghiệp đúng đắn.' AS d, 'CNTT-VN-2026' AS prog, 'PI2.1' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G1.1' AS code, '+ Những nội dung cơ bản của chủ nghĩa duy vật biện chứng gồm vấn đề vật chất và ý thức, phép 2 biện chứng duy vật và lý luận nhận thức duy vật 1.1.1 biện chứng. + Những nội dung cơ bản của chủ nghĩa duy vật lịch sử, gồm vấn dề hình thái kinh tế - xã hội, giai' AS d, 'CNTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.2' AS code, 'cấp và dân tộc, nhà nước và cách mạng xã hội, ý thức xã hội, triết học về con người. - Hình thành kỹ năng tự tìm kiếm và xử lý tài liệu 2.2.2 3 liên quan đến môn học và trình bày được nội dung' AS d, 'CNTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G1.1' AS code, '+ Những nội dung cơ bản của chủ nghĩa duy vật biện chứng gồm vấn đề vật chất và ý thức, phép 2 biện chứng duy vật và lý luận nhận thức duy vật 1.1.1 biện chứng. + Những nội dung cơ bản của chủ nghĩa duy vật lịch sử, gồm vấn dề hình thái kinh tế - xã hội, giai' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.2' AS code, 'cấp và dân tộc, nhà nước và cách mạng xã hội, ý thức xã hội, triết học về con người. - Hình thành kỹ năng tự tìm kiếm và xử lý tài liệu 2.2.2 3 liên quan đến môn học và trình bày được nội dung' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.4' AS code, 'của các tài liệu này. - Xác định các kỹ năng tư duy và học tập suốt đời. 2.4.6 3 2.5.1' AS d, 'KTDL-2026' AS prog, 'PI3.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G3.2' AS code, '- Có khả năng giao tiếp, thuyết trình bằng lời nói, 3.2.3 2 hình vẽ 3.2.5' AS d, 'KTDL-2026' AS prog, 'PI5.2' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G1.1' AS code, '+ Những nội dung cơ bản của chủ nghĩa duy vật biện chứng gồm vấn đề vật chất và ý thức, phép 2 biện chứng duy vật và lý luận nhận thức duy vật 1.1.1 biện chứng. + Những nội dung cơ bản của chủ nghĩa duy vật lịch sử, gồm vấn dề hình thái kinh tế - xã hội, giai' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.2' AS code, 'cấp và dân tộc, nhà nước và cách mạng xã hội, ý thức xã hội, triết học về con người. - Hình thành kỹ năng tự tìm kiếm và xử lý tài liệu 2.2.2 3 liên quan đến môn học và trình bày được nội dung' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.4' AS code, 'của các tài liệu này. - Xác định các kỹ năng tư duy và học tập suốt đời. 2.4.6 3 2.5.1' AS d, 'ATTT-2026' AS prog, 'PI3.2' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G3.2' AS code, '- Có khả năng giao tiếp, thuyết trình bằng lời nói, 3.2.3 2 hình vẽ 3.2.5' AS d, 'ATTT-2026' AS prog, 'PI5.2' AS pi, 'R' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G1.1' AS code, '+ Những nội dung cơ bản của chủ nghĩa duy vật biện chứng gồm vấn đề vật chất và ý thức, phép 2 biện chứng duy vật và lý luận nhận thức duy vật 1.1.1 biện chứng. + Những nội dung cơ bản của chủ nghĩa duy vật lịch sử, gồm vấn dề hình thái kinh tế - xã hội, giai' AS d, 'CNTT-VN-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'LLCT130105' AS cc, 'G2.2' AS code, 'cấp và dân tộc, nhà nước và cách mạng xã hội, ý thức xã hội, triết học về con người. - Hình thành kỹ năng tự tìm kiếm và xử lý tài liệu 2.2.2 3 liên quan đến môn học và trình bày được nội dung' AS d, 'CNTT-VN-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'MALE431984' AS cc, 'G1.1' AS code, 'Thực hiện, kiểm tra & phân tích kết quả cho các giải thuật học máy phổ biến' AS d, 'ATTT-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'MALE431984' AS cc, 'G2.1' AS code, 'Phân tích, lựa chọn, đánh giá các mô hình cho hệ thống học máy' AS d, 'ATTT-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'MALE431984' AS cc, 'G4.1' AS code, 'Hình thành ý tưởng, thiết kế, hiện thực hóa một hệ thống máy học đơn giản.' AS d, 'ATTT-2026' AS prog, 'PI6.3' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.2' AS code, 'trong Android. Xác định cấu trúc và các thành phần trong ứng dụng' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.3' AS code, 'Android Mô tả cơ chế bảo mật, cách lưu trữ và xử lí dữ liệu' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.4' AS code, 'trong Android. Thiết kế và tối ưu hoá giao diện Android bằng XML và' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.5' AS code, 'mã nguồn. Sử dụng thành thạo thư viện Google Maps cho những ứng dụng định vị, thư viện SQLite và Content Provider cho những ứng dụng lưu trữ, thư viện Animation cho' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.1' AS code, 'những ứng có hoạt ảnh chẳng hạn game, thư viện Networking cho những ứng dụng theo mô hình client - server, phone, sms. Hiểu và giải thích nguyên lí hoạt động cũa những thành phần trong ứng dụng Android' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.2' AS code, 'Phân tích yêu cầu, thiết kế kiến trúc và các thành phần trong ứng dụng Android' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.3' AS code, 'Lập trình các lớp, chức năng trong mỗi thành phần.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.4' AS code, 'Tìm và xử lí lỗi, deploy ứng dụng lên thiết bị thực.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G3.1' AS code, 'Tìm và chọn những tài liệu hỗ trợ phân tích, thiết kế và giải quyết vấn đề.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.1' AS code, 'Có khả năng đọc tài liệu, chuẩn bị báo cáo bằng tiếng anh.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.2' AS code, 'Có khả năng thuyết trình bằng tiếng anh' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.2' AS code, 'trong Android. Xác định cấu trúc và các thành phần trong ứng dụng' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.3' AS code, 'Android Mô tả cơ chế bảo mật, cách lưu trữ và xử lí dữ liệu' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.4' AS code, 'trong Android. Thiết kế và tối ưu hoá giao diện Android bằng XML và' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.5' AS code, 'mã nguồn. Sử dụng thành thạo thư viện Google Maps cho những ứng dụng định vị, thư viện SQLite và Content Provider cho những ứng dụng lưu trữ, thư viện Animation cho' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.1' AS code, 'những ứng có hoạt ảnh chẳng hạn game, thư viện Networking cho những ứng dụng theo mô hình client - server, phone, sms. Hiểu và giải thích nguyên lí hoạt động cũa những thành phần trong ứng dụng Android' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.2' AS code, 'Phân tích yêu cầu, thiết kế kiến trúc và các thành phần trong ứng dụng Android' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.3' AS code, 'Lập trình các lớp, chức năng trong mỗi thành phần.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.4' AS code, 'Tìm và xử lí lỗi, deploy ứng dụng lên thiết bị thực.' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G3.1' AS code, 'Tìm và chọn những tài liệu hỗ trợ phân tích, thiết kế và giải quyết vấn đề.' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G3.2' AS code, 'Tương tác với các thành viên trong nhóm trong quá trình phát triển ứng dụng.' AS d, 'ATTT-2026' AS prog, 'PI4.3' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.1' AS code, 'Có khả năng đọc tài liệu, chuẩn bị báo cáo bằng tiếng anh.' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.2' AS code, 'Có khả năng thuyết trình bằng tiếng anh' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.2' AS code, 'trong Android. Xác định cấu trúc và các thành phần trong ứng dụng' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.3' AS code, 'Android Mô tả cơ chế bảo mật, cách lưu trữ và xử lí dữ liệu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.4' AS code, 'trong Android. Thiết kế và tối ưu hoá giao diện Android bằng XML và' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G1.5' AS code, 'mã nguồn. Sử dụng thành thạo thư viện Google Maps cho những ứng dụng định vị, thư viện SQLite và Content Provider cho những ứng dụng lưu trữ, thư viện Animation cho' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.1' AS code, 'những ứng có hoạt ảnh chẳng hạn game, thư viện Networking cho những ứng dụng theo mô hình client - server, phone, sms. Hiểu và giải thích nguyên lí hoạt động cũa những thành phần trong ứng dụng Android' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.2' AS code, 'Phân tích yêu cầu, thiết kế kiến trúc và các thành phần trong ứng dụng Android' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.3' AS code, 'Lập trình các lớp, chức năng trong mỗi thành phần.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G2.4' AS code, 'Tìm và xử lí lỗi, deploy ứng dụng lên thiết bị thực.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G3.1' AS code, 'Tìm và chọn những tài liệu hỗ trợ phân tích, thiết kế và giải quyết vấn đề.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.1' AS code, 'Có khả năng đọc tài liệu, chuẩn bị báo cáo bằng tiếng anh.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MOPR331279' AS cc, 'G4.2' AS code, 'Có khả năng thuyết trình bằng tiếng anh' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.1' AS code, 'Áp dụng Struts MVC Framework 1.x,2.x và vận dụng tốt công nghệ này với Hibernate Framework..' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.2' AS code, 'Trình bày được cách thức kết hợp sử dụng của các loại thẻ trong lập trình ứng dụng trên' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.3' AS code, 'web. Phân biệt và so sánh được ưu điểm và nhược điểm của các phương pháp triển khai ứng dụng theo các mô hình' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G2.1' AS code, 'đã học (page centric, three layers, MVC). Phân tích và Thiết kế một ứng dụng web cho một ứng' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G2.2' AS code, 'dụng thông tin quản lý cụ thể Xây dựng website ứng dụng thông tin quản lý trên web. Biết các bước tiến hành để đóng gói và triển khai ứng' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G4.1' AS code, 'chiếu Thiết kế, đánh giá và lựa chọn các mô hình trong lập' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G4.2' AS code, 'trình web để phù hợp cho bài toán thực tế Triển khai, Vận dụng kỹ thuật lập trình ứng dụng trên web để giải quyết một vấn đề trong thực tế.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.1' AS code, 'Áp dụng Struts MVC Framework 1.x,2.x và vận dụng tốt công nghệ này với Hibernate Framework..' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.2' AS code, 'Trình bày được cách thức kết hợp sử dụng của các loại thẻ trong lập trình ứng dụng trên' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G1.3' AS code, 'web. Phân biệt và so sánh được ưu điểm và nhược điểm của các phương pháp triển khai ứng dụng theo các mô hình' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G2.1' AS code, 'đã học (page centric, three layers, MVC). Phân tích và Thiết kế một ứng dụng web cho một ứng' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G2.2' AS code, 'dụng thông tin quản lý cụ thể Xây dựng website ứng dụng thông tin quản lý trên web. Biết các bước tiến hành để đóng gói và triển khai ứng' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G4.1' AS code, 'chiếu Thiết kế, đánh giá và lựa chọn các mô hình trong lập' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'MTSE431179' AS cc, 'G4.2' AS code, 'trình web để phù hợp cho bài toán thực tế Triển khai, Vận dụng kỹ thuật lập trình ứng dụng trên web để giải quyết một vấn đề trong thực tế.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G1.1' AS code, 'Giải thích được các tiêu chuẩn, kiến trúc của an ninh mạng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G1.2' AS code, 'Phân tích vai trò của mã hóa dữ liệu trong truyền thông và mạng Internet đảm bảo an ninh mạng; thuật toán mã hóa dữ liệu cơ bản. Giải thích đặc điểm, hoạt động và phân loại của các lỗ' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G1.3' AS code, 'hổng, cuộc tấn công mạng máy tính Giải thích các bước đánh giá an toàn một hệ thống' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G2.1' AS code, 'mạng, các giải pháp an ninh mạng Phân tích và thực hiện một số thuật toán mã hóa dữ' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G2.2' AS code, 'liệu Phân tích và cấu hình các công cụ phân tích lỗ hổng' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G2.3' AS code, 'mạng. Triển khai một số dạng tấn công mạng cơ bản. Triển khai dịch vụ dùng giao thức an toàn mạng SSH,' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G3.1' AS code, 'VPN, HTTPS và triển khai các giải pháp an toàn mạng: ACL, Firewall, IDS/IPS, Honeypot Kỹ năng làm việc nhóm, trình bày kết quả làm LAB,' AS d, 'ATTT-2026' AS prog, 'PI4.3' AS pi, 'R' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G4.1' AS code, 'đọc tài liệu tiếng anh về an ninh mạng Cập nhật các kỹ thuật mới về an ninh mạng và lựa chọn các giải pháp an ninh mạng thích hợp cho các hệ' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'NSEC430880' AS cc, 'G4.2' AS code, 'thống thực Phân tích và khắc phục sự cố trong quá trình triển khai và cấu hình đức khoa học:' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.1' AS code, 'Áp dụng được những nguyên lý, cách tiếp cận và phương pháp lập trình hướng đối tượng để xây dựng' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.2' AS code, 'chương trình máy tính. Sử dụng được các cấu trúc dữ liệu và các giải thuật thích hợp với những dữ liệu có trong ngôn ngữ lập trình' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.3' AS code, 'hướng đối tượng C#. Áp dụng được cấu trúc .NET Framework, các thành' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.1' AS code, 'phần trên nền .NET 3.5 vào chương trình. Sử dụng nhuần nhuyễn phần mềm Microsoft Visual Studio 2013/2015/2017 trong việc thực hiện các bài tập' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.2' AS code, 'và các đồ án, tiểu luận chuyên ngành. Xây dựng được các chương trình thể hiện tính chất căn bản nhất của hướng đối tượng.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.1' AS code, 'chiếu Đánh giá và lựa chọn các mô hình trong lập trình hướng đối tượng để phù hợp cho bài toán thực tế' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.2' AS code, 'Vận dụng kỹ thuật lập trình hướng đối tượng để giải quyết một vấn đề trong thực tế.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.1' AS code, 'Áp dụng được những nguyên lý, cách tiếp cận và phương pháp lập trình hướng đối tượng để xây dựng' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.2' AS code, 'chương trình máy tính. Sử dụng được các cấu trúc dữ liệu và các giải thuật thích hợp với những dữ liệu có trong ngôn ngữ lập trình' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.3' AS code, 'hướng đối tượng C#. Áp dụng được cấu trúc .NET Framework, các thành' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.1' AS code, 'phần trên nền .NET 3.5 vào chương trình. Sử dụng nhuần nhuyễn phần mềm Microsoft Visual Studio 2013/2015/2017 trong việc thực hiện các bài tập' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.2' AS code, 'và các đồ án, tiểu luận chuyên ngành. Xây dựng được các chương trình thể hiện tính chất căn bản nhất của hướng đối tượng.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G3.2' AS code, 'quyết vấn đề trên cơ sở lập trình hướng đối tượng. Trình bày trước đám đông sử dụng phương tiện trình' AS d, 'KTDL-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.1' AS code, 'chiếu Đánh giá và lựa chọn các mô hình trong lập trình hướng đối tượng để phù hợp cho bài toán thực tế' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.2' AS code, 'Vận dụng kỹ thuật lập trình hướng đối tượng để giải quyết một vấn đề trong thực tế.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.1' AS code, 'Áp dụng được những nguyên lý, cách tiếp cận và phương pháp lập trình hướng đối tượng để xây dựng' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.2' AS code, 'chương trình máy tính. Sử dụng được các cấu trúc dữ liệu và các giải thuật thích hợp với những dữ liệu có trong ngôn ngữ lập trình' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.3' AS code, 'hướng đối tượng C#. Áp dụng được cấu trúc .NET Framework, các thành' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.1' AS code, 'phần trên nền .NET 3.5 vào chương trình. Sử dụng nhuần nhuyễn phần mềm Microsoft Visual Studio 2013/2015/2017 trong việc thực hiện các bài tập' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.2' AS code, 'và các đồ án, tiểu luận chuyên ngành. Xây dựng được các chương trình thể hiện tính chất căn bản nhất của hướng đối tượng.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G3.2' AS code, 'quyết vấn đề trên cơ sở lập trình hướng đối tượng. Trình bày trước đám đông sử dụng phương tiện trình' AS d, 'ATTT-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.1' AS code, 'chiếu Đánh giá và lựa chọn các mô hình trong lập trình hướng đối tượng để phù hợp cho bài toán thực tế' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.2' AS code, 'Vận dụng kỹ thuật lập trình hướng đối tượng để giải quyết một vấn đề trong thực tế.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.1' AS code, 'Áp dụng được những nguyên lý, cách tiếp cận và phương pháp lập trình hướng đối tượng để xây dựng' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.2' AS code, 'chương trình máy tính. Sử dụng được các cấu trúc dữ liệu và các giải thuật thích hợp với những dữ liệu có trong ngôn ngữ lập trình' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G1.3' AS code, 'hướng đối tượng C#. Áp dụng được cấu trúc .NET Framework, các thành' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.1' AS code, 'phần trên nền .NET 3.5 vào chương trình. Sử dụng nhuần nhuyễn phần mềm Microsoft Visual Studio 2013/2015/2017 trong việc thực hiện các bài tập' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G2.2' AS code, 'và các đồ án, tiểu luận chuyên ngành. Xây dựng được các chương trình thể hiện tính chất căn bản nhất của hướng đối tượng.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.1' AS code, 'chiếu Đánh giá và lựa chọn các mô hình trong lập trình hướng đối tượng để phù hợp cho bài toán thực tế' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'OOPR230279' AS cc, 'G4.2' AS code, 'Vận dụng kỹ thuật lập trình hướng đối tượng để giải quyết một vấn đề trong thực tế.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.1' AS code, 'Vận dụng ngôn ngữ UML trong phân tích và thiết kế phần mềm' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.2' AS code, 'Thiết kế được sơ đồ lớp đối tượng cho một' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.3' AS code, 'phần mềm Áp dụng mẫu thiết kế cơ bản cho một vấn đề' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G2.1' AS code, 'trong phát triển phần mềm Làm việc hiệu quả trong một nhóm' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G2.2' AS code, 'Trình bày trước đám đông sử dụng phương' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.2' AS code, 'bản thiết kế phần mềm Thiết kế một phần mềm theo tư duy hướng đối tượng' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.3' AS code, 'Vận dụng mẫu thiết kế để giải quyết cho một bài toán thực tế' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.1' AS code, 'Vận dụng ngôn ngữ UML trong phân tích và thiết kế phần mềm' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.2' AS code, 'Thiết kế được sơ đồ lớp đối tượng cho một' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G1.3' AS code, 'phần mềm Áp dụng mẫu thiết kế cơ bản cho một vấn đề' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G2.1' AS code, 'trong phát triển phần mềm Làm việc hiệu quả trong một nhóm' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G2.2' AS code, 'Trình bày trước đám đông sử dụng phương' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.2' AS code, 'bản thiết kế phần mềm Thiết kế một phần mềm theo tư duy hướng đối tượng' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'OOSD330879' AS cc, 'G3.3' AS code, 'Vận dụng mẫu thiết kế để giải quyết cho một bài toán thực tế' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.1' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 1 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.2' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 2 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.3' AS code, 'Thiết kế các thí nghiệm để khảo sát 3 định luật Newton 1.1 2 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.4' AS code, 'Thiết kế thí nghiệm để xác định công dịch chuyển các 1.1 2 vật, động năng và thế năng của các vật. 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.5' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn động 1.1 2 lượng, và định lý về xung lượng. 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.6' AS code, 'Thiết kế thí nghiệm khảo sát chuyển động quay của một 1.1 2 vật rắn và xác định mômen quán tính của vật rắn đó 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.7' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn mô men 1.1 2 động lượng 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.8' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn năng 1.1 2 lượng khi chuyển hóa cơ năng thành nhiệt năng 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.9' AS code, 'Thiết kế thí nghiệm khảo sát các định luật về chất khí. 1.1 2 2.2 2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.10' AS code, 'Lắp ráp được dụng cụ và thiết bị điện theo sơ đồ mạch 1.1 2 điện đối với một bài thí nghiệm. 2 2.2 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.11' AS code, 'Phân loại các phép đo; các loại sai số. 1.1 2 2.2 2' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.12' AS code, '2.4 Vận dụng các công thức tính sai số để tính được sai số 1.1 2' AS d, 'CNTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.1' AS code, 'đối với các loại phép đo khác nhau. 2 2.2 2 2.4 Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.3' AS code, 'Có khả năng làm việc theo nhóm để thảo luận và giải 3.2 2 quyết các vấn đề liên quan đến vật lý.' AS d, 'CNTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.1' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 1 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.2' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 2 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.3' AS code, 'Thiết kế các thí nghiệm để khảo sát 3 định luật Newton 1.1 2 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.4' AS code, 'Thiết kế thí nghiệm để xác định công dịch chuyển các 1.1 2 vật, động năng và thế năng của các vật. 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.5' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn động 1.1 2 lượng, và định lý về xung lượng. 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.6' AS code, 'Thiết kế thí nghiệm khảo sát chuyển động quay của một 1.1 2 vật rắn và xác định mômen quán tính của vật rắn đó 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.7' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn mô men 1.1 2 động lượng 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.8' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn năng 1.1 2 lượng khi chuyển hóa cơ năng thành nhiệt năng 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.9' AS code, 'Thiết kế thí nghiệm khảo sát các định luật về chất khí. 1.1 2 2.2 2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.10' AS code, 'Lắp ráp được dụng cụ và thiết bị điện theo sơ đồ mạch 1.1 2 điện đối với một bài thí nghiệm. 2 2.2 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.11' AS code, 'Phân loại các phép đo; các loại sai số. 1.1 2 2.2 2' AS d, 'ATTT-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.12' AS code, '2.4 Vận dụng các công thức tính sai số để tính được sai số 1.1 2' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.1' AS code, 'đối với các loại phép đo khác nhau. 2 2.2 2 2.4 Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.3' AS code, 'Có khả năng làm việc theo nhóm để thảo luận và giải 3.2 2 quyết các vấn đề liên quan đến vật lý.' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.1' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 1 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.2' AS code, 'Thiết kế thí nghiệm để khảo sát chuyển động 2 chiều của 1.1 2 các vật 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.3' AS code, 'Thiết kế các thí nghiệm để khảo sát 3 định luật Newton 1.1 2 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.4' AS code, 'Thiết kế thí nghiệm để xác định công dịch chuyển các 1.1 2 vật, động năng và thế năng của các vật. 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.5' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn động 1.1 2 lượng, và định lý về xung lượng. 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.6' AS code, 'Thiết kế thí nghiệm khảo sát chuyển động quay của một 1.1 2 vật rắn và xác định mômen quán tính của vật rắn đó 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.7' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn mô men 1.1 2 động lượng 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.8' AS code, 'Thiết kế thí nghiệm khảo sát định luật bảo toàn năng 1.1 2 lượng khi chuyển hóa cơ năng thành nhiệt năng 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.9' AS code, 'Thiết kế thí nghiệm khảo sát các định luật về chất khí. 1.1 2 2.2 2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.10' AS code, 'Lắp ráp được dụng cụ và thiết bị điện theo sơ đồ mạch 1.1 2 điện đối với một bài thí nghiệm. 2 2.2 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.11' AS code, 'Phân loại các phép đo; các loại sai số. 1.1 2 2.2 2' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G1.12' AS code, '2.4 Vận dụng các công thức tính sai số để tính được sai số 1.1 2' AS d, 'CNTT-VN-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.1' AS code, 'đối với các loại phép đo khác nhau. 2 2.2 2 2.4 Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS111202' AS cc, 'G2.3' AS code, 'Có khả năng làm việc theo nhóm để thảo luận và giải 3.2 2 quyết các vấn đề liên quan đến vật lý.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.1' AS code, 'CDIO Hiểu rõ các khái niệm, định lý, định luật liên quan đến cơ 1.1 2 học chất điểm, hệ chất điểm, cơ học vật rắn và cơ học chất lỏng.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.2' AS code, 'Hiểu rõ các khái niệm, hiện tượng liên quan đến dao động 1.1 2 và sóng cơ học.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.3' AS code, 'Hiểu rõ các khái niệm, các quá trình biến đổi và các 1.1 2 nguyên lý nhiệt động học của chất khí.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.1' AS code, 'Vận dụng kiến thức về cơ học để giải bài toán có liên 2.1 3 quan. 2.3 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.2' AS code, 'Vận dụng kiến thức về dao động và sóng cơ học để giải 2.1 3 thích các hiện tượng và giải các bài toán liên quan. 2.3 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.3' AS code, 'Vận dụng kiến thức về nhiệt học để giải thích các hiện 2.1 3 tượng liên quan đến nhiệt độ và giải bài toán về nhiệt học 2.3 2 2.4' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.1' AS code, 'CDIO Hiểu rõ các khái niệm, định lý, định luật liên quan đến cơ 1.1 2 học chất điểm, hệ chất điểm, cơ học vật rắn và cơ học chất lỏng.' AS d, 'KTDL-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.2' AS code, 'Hiểu rõ các khái niệm, hiện tượng liên quan đến dao động 1.1 2 và sóng cơ học.' AS d, 'KTDL-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.3' AS code, 'Hiểu rõ các khái niệm, các quá trình biến đổi và các 1.1 2 nguyên lý nhiệt động học của chất khí.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.1' AS code, 'Vận dụng kiến thức về cơ học để giải bài toán có liên 2.1 3 quan. 2.3 2 2.4' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.2' AS code, 'Vận dụng kiến thức về dao động và sóng cơ học để giải 2.1 3 thích các hiện tượng và giải các bài toán liên quan. 2.3 2 2.4' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.3' AS code, 'Vận dụng kiến thức về nhiệt học để giải thích các hiện 2.1 3 tượng liên quan đến nhiệt độ và giải bài toán về nhiệt học 2.3 2 2.4' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.1' AS code, 'Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d, 'KTDL-2026' AS prog, 'PI5.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.3' AS code, 'Có khả năng đọc hiểu các tài liệu vật lý bằng tiếng Anh 3.3' AS d, 'KTDL-2026' AS prog, 'PI5.3' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.1' AS code, 'CDIO Hiểu rõ các khái niệm, định lý, định luật liên quan đến cơ 1.1 2 học chất điểm, hệ chất điểm, cơ học vật rắn và cơ học chất lỏng.' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.2' AS code, 'Hiểu rõ các khái niệm, hiện tượng liên quan đến dao động 1.1 2 và sóng cơ học.' AS d, 'ATTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.3' AS code, 'Hiểu rõ các khái niệm, các quá trình biến đổi và các 1.1 2 nguyên lý nhiệt động học của chất khí.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.1' AS code, 'Vận dụng kiến thức về cơ học để giải bài toán có liên 2.1 3 quan. 2.3 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.2' AS code, 'Vận dụng kiến thức về dao động và sóng cơ học để giải 2.1 3 thích các hiện tượng và giải các bài toán liên quan. 2.3 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.3' AS code, 'Vận dụng kiến thức về nhiệt học để giải thích các hiện 2.1 3 tượng liên quan đến nhiệt độ và giải bài toán về nhiệt học 2.3 2 2.4' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.1' AS code, 'Trình bày hiểu biết của mình thông qua năng lực giải 3.1 2 quyết vấn đề và trả lời các câu hỏi liên quan đến các khái niệm đã học' AS d, 'ATTT-2026' AS prog, 'PI5.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.3' AS code, 'Có khả năng đọc hiểu các tài liệu vật lý bằng tiếng Anh 3.3' AS d, 'ATTT-2026' AS prog, 'PI5.3' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.1' AS code, 'CDIO Hiểu rõ các khái niệm, định lý, định luật liên quan đến cơ 1.1 2 học chất điểm, hệ chất điểm, cơ học vật rắn và cơ học chất lỏng.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.2' AS code, 'Hiểu rõ các khái niệm, hiện tượng liên quan đến dao động 1.1 2 và sóng cơ học.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G1.3' AS code, 'Hiểu rõ các khái niệm, các quá trình biến đổi và các 1.1 2 nguyên lý nhiệt động học của chất khí.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.1' AS code, 'Vận dụng kiến thức về cơ học để giải bài toán có liên 2.1 3 quan. 2.3 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.2' AS code, 'Vận dụng kiến thức về dao động và sóng cơ học để giải 2.1 3 thích các hiện tượng và giải các bài toán liên quan. 2.3 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G2.3' AS code, 'Vận dụng kiến thức về nhiệt học để giải thích các hiện 2.1 3 tượng liên quan đến nhiệt độ và giải bài toán về nhiệt học 2.3 2 2.4' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PHYS130902' AS cc, 'G3.2' AS code, 'Giải thích một cách rõ ràng về các khái niệm đã học để 3.1 2 một người khác có thể hiểu được.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'I' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.1' AS code, 'Sau khi học xong môn học này, người học có thể: Áp dụng các giải thuật, kỹ thuật lập trình để giải quyết hiệu quả các bài toán thực tế.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.2' AS code, 'Lựa chọn được giải thuật phù hợp cho một số bài toán lập trình thông qua phân tích và đánh giá độ phức tạp của giải thuật.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.1' AS code, 'Tìm ra giải thuật thích hợp hoặc hình thành giải thuật mới cho bài toán từ những phân tích, đánh' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.2' AS code, 'giá các giải pháp/giải thuật đã có. Đề xuất phương án cải tiến giải thuật, chương trình sẵn có thông qua phân tích ưu, khuyết điểm.' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G3.1' AS code, 'Phát hiện vấn đề và xử lý trong giải bài toán bằng máy tính với C/C++.' AS d, 'CNTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.1' AS code, 'Thể hiện thái độ làm việc chăm chỉ và chú ý đến chi tiết' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.2' AS code, 'Nhận thức được tầm ảnh hưởng của tổ chức dữ liệu đến thuật toán.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.1' AS code, 'Sau khi học xong môn học này, người học có thể: Áp dụng các giải thuật, kỹ thuật lập trình để giải quyết hiệu quả các bài toán thực tế.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.2' AS code, 'Lựa chọn được giải thuật phù hợp cho một số bài toán lập trình thông qua phân tích và đánh giá độ phức tạp của giải thuật.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.1' AS code, 'Tìm ra giải thuật thích hợp hoặc hình thành giải thuật mới cho bài toán từ những phân tích, đánh' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.2' AS code, 'giá các giải pháp/giải thuật đã có. Đề xuất phương án cải tiến giải thuật, chương trình sẵn có thông qua phân tích ưu, khuyết điểm.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G3.1' AS code, 'Phát hiện vấn đề và xử lý trong giải bài toán bằng máy tính với C/C++.' AS d, 'KTDL-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.1' AS code, 'Thể hiện thái độ làm việc chăm chỉ và chú ý đến chi tiết' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.2' AS code, 'Nhận thức được tầm ảnh hưởng của tổ chức dữ liệu đến thuật toán.' AS d, 'KTDL-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.1' AS code, 'Sau khi học xong môn học này, người học có thể: Áp dụng các giải thuật, kỹ thuật lập trình để giải quyết hiệu quả các bài toán thực tế.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.2' AS code, 'Lựa chọn được giải thuật phù hợp cho một số bài toán lập trình thông qua phân tích và đánh giá độ phức tạp của giải thuật.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.1' AS code, 'Tìm ra giải thuật thích hợp hoặc hình thành giải thuật mới cho bài toán từ những phân tích, đánh' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.2' AS code, 'giá các giải pháp/giải thuật đã có. Đề xuất phương án cải tiến giải thuật, chương trình sẵn có thông qua phân tích ưu, khuyết điểm.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G3.1' AS code, 'Phát hiện vấn đề và xử lý trong giải bài toán bằng máy tính với C/C++.' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.1' AS code, 'Thể hiện thái độ làm việc chăm chỉ và chú ý đến chi tiết' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.2' AS code, 'Nhận thức được tầm ảnh hưởng của tổ chức dữ liệu đến thuật toán.' AS d, 'ATTT-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.1' AS code, 'Sau khi học xong môn học này, người học có thể: Áp dụng các giải thuật, kỹ thuật lập trình để giải quyết hiệu quả các bài toán thực tế.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G1.2' AS code, 'Lựa chọn được giải thuật phù hợp cho một số bài toán lập trình thông qua phân tích và đánh giá độ phức tạp của giải thuật.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.1' AS code, 'Tìm ra giải thuật thích hợp hoặc hình thành giải thuật mới cho bài toán từ những phân tích, đánh' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G2.2' AS code, 'giá các giải pháp/giải thuật đã có. Đề xuất phương án cải tiến giải thuật, chương trình sẵn có thông qua phân tích ưu, khuyết điểm.' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G3.1' AS code, 'Phát hiện vấn đề và xử lý trong giải bài toán bằng máy tính với C/C++.' AS d, 'CNTT-VN-2026' AS prog, 'PI1.2' AS pi, 'R' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.1' AS code, 'Thể hiện thái độ làm việc chăm chỉ và chú ý đến chi tiết' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'PRTE230385' AS cc, 'G4.2' AS code, 'Nhận thức được tầm ảnh hưởng của tổ chức dữ liệu đến thuật toán.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'I' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.1' AS code, 'Minh họa được tầm quan trọng của ngành CNPM trong CNTT.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.2' AS code, 'Minh họa được những lợi điểm của phương pháp hướng đối tượng trong CNPM.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.1' AS code, 'So sánh quy trình phát triển phần mềm và quy trình phát triển phần mềm HĐT.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.2' AS code, 'Khảo sát, xác định, phân tích và lập mô hình yêu cầu cho một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.3' AS code, 'Thiết kế và cài đặt các thành phần của một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.4' AS code, 'Kiểm thử các yêu cầu chất lượng của một hệ thống phần mềm.' AS d, 'CNTT-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong 1 nhóm.' AS d, 'CNTT-2026' AS prog, 'PI4.2' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.2' AS code, 'Viết báo cáo khoa học, trình bày trước đám đông sử dụng phương pháp trình chiếu.' AS d, 'CNTT-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.1' AS code, 'Minh họa được tầm quan trọng của ngành CNPM trong CNTT.' AS d, 'KTDL-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.2' AS code, 'Minh họa được những lợi điểm của phương pháp hướng đối tượng trong CNPM.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.1' AS code, 'So sánh quy trình phát triển phần mềm và quy trình phát triển phần mềm HĐT.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.2' AS code, 'Khảo sát, xác định, phân tích và lập mô hình yêu cầu cho một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d, 'KTDL-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.3' AS code, 'Thiết kế và cài đặt các thành phần của một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.4' AS code, 'Kiểm thử các yêu cầu chất lượng của một hệ thống phần mềm.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong 1 nhóm.' AS d, 'KTDL-2026' AS prog, 'PI4.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.1' AS code, 'Minh họa được tầm quan trọng của ngành CNPM trong CNTT.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G1.2' AS code, 'Minh họa được những lợi điểm của phương pháp hướng đối tượng trong CNPM.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.1' AS code, 'So sánh quy trình phát triển phần mềm và quy trình phát triển phần mềm HĐT.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.2' AS code, 'Khảo sát, xác định, phân tích và lập mô hình yêu cầu cho một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.3' AS code, 'Thiết kế và cài đặt các thành phần của một hệ thống phần mềm theo mô hình hướng đối tượng.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G2.4' AS code, 'Kiểm thử các yêu cầu chất lượng của một hệ thống phần mềm.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.1' AS code, 'Làm việc hiệu quả trong 1 nhóm.' AS d, 'CNTT-VN-2026' AS prog, 'PI4.2' AS pi, 'R' AS lv UNION ALL
SELECT 'SOEN330679' AS cc, 'G3.2' AS code, 'Viết báo cáo khoa học, trình bày trước đám đông sử dụng phương pháp trình chiếu.' AS d, 'CNTT-VN-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa trong' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.2' AS code, 'kiểm thử phần mềm. Trình bày được test strategies, test type, test level và có' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.3' AS code, 'khả năng ứng dụng vào dự án cụ thể. Áp dụng được kĩ thuật thiết kế test case (test design' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.4' AS code, 'techniques) và ứng dụng vào trong dự án cụ thể. So sánh các loại defects' AS d, 'CNTT-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.5' AS code, 'Viết được test report và có khả năng áp dụng vào một' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.1' AS code, 'dự án cụ thể Thiết kế test case cho mỗi yêu cầu kiểm thử.' AS d, 'CNTT-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.2' AS code, 'Thực thi test case và ghi nhận lỗi.' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.3' AS code, 'Report và phân tích kết quả kiểm thử.' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.4' AS code, 'Sử dụng một trong những công cụ quản lí lỗi sau:' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.5' AS code, 'Bugzilla, JRA. Sử dụng một trong những công cụ kiểm thử tự động:' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G3.1' AS code, 'Selenium, Robotium, AutoIT. Làm việc trong nhóm, cùng nghiên cứu và trao đổi giải' AS d, 'CNTT-2026' AS prog, 'PI4.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.1' AS code, 'Giải thích những thuật ngữ, khái niệm, định nghĩa trong' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.2' AS code, 'kiểm thử phần mềm. Trình bày được test strategies, test type, test level và có' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.3' AS code, 'khả năng ứng dụng vào dự án cụ thể. Áp dụng được kĩ thuật thiết kế test case (test design' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.4' AS code, 'techniques) và ứng dụng vào trong dự án cụ thể. So sánh các loại defects' AS d, 'CNTT-VN-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G1.5' AS code, 'Viết được test report và có khả năng áp dụng vào một' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.1' AS code, 'dự án cụ thể Thiết kế test case cho mỗi yêu cầu kiểm thử.' AS d, 'CNTT-VN-2026' AS prog, 'PI6.3' AS pi, 'M' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.2' AS code, 'Thực thi test case và ghi nhận lỗi.' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.3' AS code, 'Report và phân tích kết quả kiểm thử.' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.4' AS code, 'Sử dụng một trong những công cụ quản lí lỗi sau:' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G2.5' AS code, 'Bugzilla, JRA. Sử dụng một trong những công cụ kiểm thử tự động:' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'R' AS lv UNION ALL
SELECT 'SOTE431079' AS cc, 'G3.1' AS code, 'Selenium, Robotium, AutoIT. Làm việc trong nhóm, cùng nghiên cứu và trao đổi giải' AS d, 'CNTT-VN-2026' AS prog, 'PI4.1' AS pi, 'R' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G1.1' AS code, 'Phân tích và so sánh được các rủi ro hàng đầu đối với ứng dụng Web' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G1.2' AS code, 'Xây dựng được tư duy và ý thức về bảo mật ứng dụng Web' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G2.1' AS code, 'Phân tích được cơ chế hoạt động, xác thực, phân quyền của các ứng dụng Web' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được những giải pháp phòng chống các tấn công vào ứng dụng Web' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G3.1' AS code, 'Hệ thống hóa và phân loại được các thư viện phần mềm được sử dụng để giả lập tấn công, phát hiện và ngăn chặn các tấn công vào ứng dụng Web' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G3.2' AS code, 'Cài đặt các thư viện phần mềm để giả lập tấn công, phát hiện và ngăn chặn các tấn công vào ứng dụng Web' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d, 'CNTT-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G4.3' AS code, 'Đọc hiểu tài liệu tiếng Anh chuyên ngành' AS d, 'CNTT-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G1.1' AS code, 'Phân tích và so sánh được các rủi ro hàng đầu đối với ứng dụng Web' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G1.2' AS code, 'Xây dựng được tư duy và ý thức về bảo mật ứng dụng Web' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G2.1' AS code, 'Phân tích được cơ chế hoạt động, xác thực, phân quyền của các ứng dụng Web' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G2.2' AS code, 'Tóm tắt và so sánh được những giải pháp phòng chống các tấn công vào ứng dụng Web' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G3.1' AS code, 'Hệ thống hóa và phân loại được các thư viện phần mềm được sử dụng để giả lập tấn công, phát hiện và ngăn chặn các tấn công vào ứng dụng Web' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G3.2' AS code, 'Cài đặt các thư viện phần mềm để giả lập tấn công, phát hiện và ngăn chặn các tấn công vào ứng dụng Web' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G4.1' AS code, 'Làm việc theo nhóm' AS d, 'CNTT-VN-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G4.2' AS code, 'Trình bày báo cáo sử dụng máy tính, máy chiếu' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WESE331479' AS cc, 'G4.3' AS code, 'Đọc hiểu tài liệu tiếng Anh chuyên ngành' AS d, 'CNTT-VN-2026' AS prog, 'PI6.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G1.1' AS code, 'Phân tích được tổng quan về mạng không dây và tiềm năng phát triển của mạng không dây. Chọn lựa các công nghệ truyền trên môi trường không dây, các phương pháp điều chế tín hiệu' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G1.2' AS code, 'Phân tích được các rủi ro và các mối đe dọa của mạng không dây, các công nghệ lớp vật lý của mạng không' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G1.3' AS code, 'dây, định dạng các frame quản lý Phân biệt được một số thông tin liên quan tới các chuẩn' AS d, 'ATTT-2026' AS prog, 'PI1.1' AS pi, 'I' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G1.4' AS code, 'mạng WLAN và WPAN, WWAN Phân tích được một số vấn đề liên quan tới an toàn mạng WLAN' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G2.1' AS code, 'Thực hiện được một số kỹ thuật phá vỡ an toàn mạng wireless' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G2.2' AS code, 'Khả năng tư duy có hệ thống và toàn diện trong việc đề ra chính sách an toàn mạng Wireless' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G4.1' AS code, 'Có khả năng kiểm tra kiến trúc an ninh mạng không dây' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'WISE432380' AS cc, 'G4.2' AS code, 'Có khả năng đánh giá một số công cụ tấn công mạng Wireless khoa học:' AS d, 'ATTT-2026' AS prog, 'PI7.2' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G1.1' AS code, 'Giải thích các khái niệm cốt lõi của mô hình điện toán đám mây: cách sử dụng, đặc điểm, ưu điểm và thử thách khi sử dụng mô hình này.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G1.2' AS code, 'Minh họa các khái niệm cơ bản về dịch vụ đám mây và mô tả cách sử dụng chúng trong các hệ thống đám mây' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G1.3' AS code, 'như Amazon S3 và Google App Engine. Xác định các nguyên tắc cơ bản trong việc quản lý tài nguyên trong điện toán đám mây.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G2.1' AS code, 'Áp dụng các khái niệm cơ bản về data center để đánh giá tính được mất khi cân bằng giữa các yếu tố gồm: khả năng vận hành, hiệu quả và chi phí.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G2.2' AS code, 'Sử dụng các dịch vụ đám mây trong thiết kế và thực hiện các giải pháp cho bài toán.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G3.2' AS code, 'Trình bày trước đám đông sử dụng phương tiện trình chiếu' AS d, 'KTDL-2026' AS prog, 'PI5.1' AS pi, 'R' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G4.1' AS code, 'Đánh giá và lựa chọn giải pháp cụ thể về điện toán đám mây cho các bài toán trong thực tế.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv UNION ALL
SELECT 'CLCO332779' AS cc, 'G4.2' AS code, 'Phân tích các mô hình lập trình đám mây khác nhau và áp dụng chúng để giải quyết các vấn đề trên đám mây.' AS d, 'KTDL-2026' AS prog, 'PI7.1' AS pi, 'M' AS lv
) v
JOIN courses c ON c.course_code = v.cc
JOIN clos k ON k.course_id = c.id AND k.clo_code = v.code AND k.description = v.d
JOIN programs p ON p.code = v.prog
JOIN plos pl ON pl.program_id = p.id
JOIN performance_indicators pi ON pi.plo_id = pl.id AND pi.pi_code = v.pi;

INSERT IGNORE INTO clo_plo_mapping (clo_id, plo_id, level)
SELECT m.clo_id, pi.plo_id, ELT(MAX(FIELD(m.level, 'I', 'R', 'M')), 'I', 'R', 'M')
FROM clo_pi_mapping m JOIN performance_indicators pi ON pi.id = m.pi_id
JOIN clos k ON k.id = m.clo_id JOIN courses c ON c.id = k.course_id
WHERE c.course_code IN ('CLAD432480', 'DBSY230184', 'ETHA332080', 'INSE330380', 'ADDB331784', 'ADMP431879', 'ADNT330580', 'ADPL331379', 'BDAN333977', 'BDES333877', 'CAAL230180', 'CNDE430780', 'DAMI330484', 'DASA230179', 'DBSE431284', 'DIFO432180', 'DIGR230485', 'DIPR430685', 'ECOM430984', 'ESYS431080', 'FOIT331380', 'GELA236939', 'INPR130285', 'INRE431084', 'ISAD330384', 'LLCT120314', 'LLCT130105', 'MALE431984', 'MOPR331279', 'MTSE431179', 'NSEC430880', 'OOPR230279', 'OOSD330879', 'PHYS111202', 'PHYS130902', 'PRTE230385', 'SOEN330679', 'SOPM431679', 'SOTE431079', 'TOEN430979', 'WESE331479', 'WISE432380', 'CLCO332779')
GROUP BY m.clo_id, pi.plo_id;
