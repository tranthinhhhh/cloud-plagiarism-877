Công cụ AI: Claude Code (Anthropic)

Phiên bản / model: Claude Opus 5.5

Prompt đã dùng:
- Viết bộ tách token và thuật toán winnowing cho Python/C/C++/Java; so sánh dấu vân tay và xuất báo cáo HTML tô sáng dòng trùng.
- Viết 5 Lambda (upload-url, fingerprint, start-compare, compare dạng container image, get-report), Dockerfile, script dựng AWS bằng CLI và script chạy thử.
- Viết công cụ chạy thử trên máy (giả lập S3/DynamoDB).
- Chạy script trên CloudShell của Learner Lab, chụp ảnh Console làm bằng chứng.
- Soạn khung báo cáo tuần 2.

Nội dung AI tạo ra:
- Mã nguồn src/plagiarism/, lambdas/, infra_tuan2.sh, chay_thu_aws.sh, tools/chay_thu_local.py.
- Ảnh chụp và đầu ra lệnh trong evidence/tuan2_aws/.
- Khung báo cáo tuần 2.

Phần em đã làm / sửa / kiểm tra:
- Chọn thuật toán winnowing, chọn K = 10, W = 5 và ngưỡng 25% sau khi so kết quả trên bộ mẫu.
- Viết đề và cách tạo 8 bài mẫu (cặp nào chép, chép kiểu gì).
- Đối chiếu kết quả từng cặp với cách tạo bài mẫu; kiểm tra tài nguyên trên Console.
- Chỉnh báo cáo, ghi số giờ làm việc.
