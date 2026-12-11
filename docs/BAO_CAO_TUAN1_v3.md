# Báo cáo tuần 1 — Đề tài 877: Source Code Plagiarism Detection for Programming Assignments

- Sinh viên: 22110236 — làm 1 người (vai trò: toàn bộ thiết kế, triển khai, báo cáo)
- GVHD: Huỳnh Xuân Phụng
- Đợt: Cloud Computing đợt 2 — HK1 2026-2027
- Tuần 1: 04/12 – 11/12/2026

> **Ghi chú:** Em được thầy đăng ký đề tài ngày **09/12/2026**, nên tuần 1 em chỉ làm từ 09/12 và chưa đủ 8 giờ. Em sẽ bù ở tuần 2 để tổng 2 tuần đạt mức tối thiểu.

## 1. Việc đã làm (tuần 1)
- Đọc yêu cầu đề tài và giới hạn AWS Learner Lab: chỉ dùng region us-east-1/us-west-2, chỉ dùng LabRole (không tạo IAM user/role), Lambda tối đa 10 môi trường chạy song song, LabRole chỉ đọc ECR.
- Ôn các module liên quan của AWS Academy Cloud Developing: S3, DynamoDB, API Gateway REST, Lambda, Container.
- Tìm hiểu thuật toán **winnowing** (Schleimer, Wilkerson, Aiken 2003 — nền tảng của MOSS): chuẩn hoá code thành token → băm các k-gram → giữ giá trị băm nhỏ nhất trong mỗi cửa sổ w → tập "dấu vân tay". Hai bài bị nghi đạo nếu chia sẻ nhiều dấu vân tay.
- Thiết kế kiến trúc Phase 1 và vẽ sơ đồ (đính kèm `kien_truc_v3.png`).
- Dựng nền trên Learner Lab (us-east-1) bằng CloudShell **vào ngày 11/12/2026 (11:08–11:12 giờ VN)**, tag `Project=PlagiarismDetect`, `Owner=22110236`. Trước đó (kiểm tra cùng ngày) S3, DynamoDB, ECR đều trống nên toàn bộ phần dưới được dựng hôm nay:
  - S3 bucket `plagiarism-22110236-<account>` (chặn public access, thư mục `submissions/`, `reports/`)
  - DynamoDB: `Submissions` (assignmentId, studentId) và `SimilarityPairs` (assignmentId, pairId), chế độ on-demand
  - ECR repository `plagiarism-compare` (chưa có image)
  - Kiểm tra LabRole: `arn:aws:iam::<account>:role/LabRole`
  - Lọc theo tag `Project=PlagiarismDetect` trả đúng 4 tài nguyên trên
- Ngân sách Learner Lab: đã dùng $0/$50 trước khi dựng.

## 2. Kiến trúc (Phase 1)
1. Giảng viên gọi API Gateway → Lambda `upload-url` cấp presigned URL.
2. Bài nộp upload thẳng lên S3 (`submissions/<bài>/<sv>.zip`), không qua Lambda nên không bị giới hạn payload 6 MB.
3. Sự kiện S3 → Lambda `fingerprint`: tách token, bỏ tên biến/chú thích, tính dấu vân tay winnowing, lưu vào DynamoDB `Submissions`.
4. Giảng viên gọi `/compare` → Lambda `start-compare` chạy Compare job (Lambda dùng container image trên ECR).
5. Compare job so từng cặp dấu vân tay, ghi cặp vượt ngưỡng vào `SimilarityPairs`, xuất báo cáo HTML tô sáng đoạn trùng lên `reports/`.
6. Giảng viên gọi `/report` → Lambda `get-report` trả danh sách cặp nghi đạo (sắp theo % giống) + link báo cáo.

Quyết định thiết kế:
- Phase 1 so sánh bằng **Lambda container image** thay vì AWS Batch: đơn giản, rẻ, vẫn dùng ECR. Giữ Batch (Fargate) làm phương án khi số bài lớn.
- Gom nhiều cặp vào một lần chạy vì Learner Lab giới hạn 10 Lambda song song.
- Dữ liệu thử chỉ dùng bài mẫu/ẩn danh theo yêu cầu đề tài.

## 3. Kế hoạch tuần 2 (đến 18/12)
- Viết Lambda `upload-url`, `fingerprint` (Python), gắn LabRole, nối sự kiện S3.
- Viết bộ so sánh winnowing, đóng Docker image, push lên ECR, chạy thử trên 5–10 bài mẫu.
- Dựng API Gateway với 3 endpoint, test từng thành phần.

## 4. Khó khăn / rủi ro
- Giới hạn 10 Lambda song song → cần gom cặp; nếu chậm sẽ thử AWS Batch.
- Phiên Learner Lab có thời hạn 4 giờ → dùng CLI/IaC để dựng lại nhanh.
- Tuần 1 bắt đầu muộn (đăng ký đề tài 09/12) nên cần bù giờ ở tuần 2.
- Dựng nền được làm vào cuối tuần 1 (11/12), chưa có code chạy; code là việc của tuần 2.

## 5. Bằng chứng
- `so_do/kien_truc_v3.png` (sơ đồ kiến trúc).
- `anh_bang_chung/tuan1_01_cloudshell_tag_20261211_1112ICT.jpg`: CloudShell, thấy Account ID, region us-east-1, giờ máy chủ 04:12 UTC 11/12/2026 và danh sách 4 tài nguyên theo tag.
- `anh_bang_chung/DAU_RA_LENH_11-12-2026.txt`: đầu ra các lệnh dựng nền.
- `anh_bang_chung/tuan1_02_s3_danh_sach_bucket.jpg`: S3, bucket tạo lúc 11/12/2026 11:11:49 (+07), us-east-1.
- `anh_bang_chung/tuan1_03_s3_tag_Project_Owner.jpg`: tab Properties của bucket, thấy tag Owner=22110236 và Project=PlagiarismDetect.
- `anh_bang_chung/tuan1_04_dynamodb_2_bang_Active.jpg`: 2 bảng Submissions và SimilarityPairs trạng thái Active (cập nhật lúc 11:20 +07 ngày 11/12/2026).
- `anh_bang_chung/tuan1_05_ecr_repository.jpg`: repository plagiarism-compare, tạo lúc 11:11:56 (+07) ngày 11/12/2026.
- Link Git: https://github.com/tranthinhhhh/cloud-plagiarism-877 (repo private; mời thầy xem nếu cần)

## 6. Worklog tuần 1
Số giờ chỉ ghi giờ làm thật. Các ô **[ANH ĐIỀN]** do em tự điền.

| Ngày | Công việc | Số giờ | AI hỗ trợ |
|---|---|---|---|
| 09–10/12 | Đọc yêu cầu đề tài + README Learner Lab | [ANH ĐIỀN] | Có — Claude tóm tắt giới hạn Learner Lab |
| 09–10/12 | Tìm hiểu winnowing / MOSS, ôn module AWS Academy | [ANH ĐIỀN] | Có — Claude hỗ trợ giải thích |
| 10/12 | Thiết kế kiến trúc, vẽ sơ đồ (v1 → v3) | [ANH ĐIỀN] | Có — Claude phác thảo sơ đồ, em kiểm tra và chỉnh |
| 11/12 | Khởi động Learner Lab, dựng S3 + DynamoDB + ECR, gắn tag, chụp bằng chứng, viết báo cáo | [ANH ĐIỀN] | Có — Claude chạy lệnh CLI trong CloudShell theo yêu cầu của em và soạn khung báo cáo |
| | **Tổng** | **[ANH ĐIỀN]** | |

## 7. Sử dụng AI (ghi rõ theo yêu cầu đề tài)
Có dùng LLM/AI trong tuần này (chọn "Có" trên form). Phần do AI hỗ trợ:
- Claude (Anthropic): tóm tắt giới hạn Learner Lab; phác thảo sơ đồ kiến trúc (em kiểm tra và chỉnh); soạn khung báo cáo; soạn và chạy các lệnh CLI dựng nền (S3, DynamoDB, ECR, tag, kiểm tra LabRole) trong CloudShell của em ngày 11/12 theo yêu cầu của em; kiểm tra Console để xác nhận tài nguyên.
- Phần em tự làm: đọc yêu cầu, chọn hướng thiết kế, khởi động và dùng Learner Lab, tìm hiểu thuật toán winnowing.

Em hiểu và sẽ giải thích được từng thành phần khi vấn đáp. Toàn bộ tài nguyên nằm trong tài khoản Learner Lab của em và em sẽ tự triển khai phần code ở tuần 2.
