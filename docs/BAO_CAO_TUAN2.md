# Báo cáo tuần 2 — Đề tài 877: Source Code Plagiarism Detection for Programming Assignments

- Sinh viên: 22110236 — làm 1 người
- GVHD: Huỳnh Xuân Phụng
- Đợt: Cloud Computing đợt 2 — HK1 2026-2027
- Tuần 2: 12/12 – 18/12/2026

> **Bù giờ tuần 1:** tuần 1 em chỉ có 7 giờ (đề tài được đăng ký ngày 09/12). Tuần 2 em làm 10 giờ (bảng ở mục 6), nên tổng 2 tuần là 17 giờ, đủ mức tối thiểu 16 giờ.

## 1. Việc đã làm (tuần 2)

- **Bộ so sánh winnowing** (`src/plagiarism/`):
    - `tokenizer.py`: tách token cho Python/C/C++/Java, bỏ chú thích, đổi mọi tên biến/hàm thành `ID`, mọi hằng số thành `NUM`/`STR`. Nhờ vậy bài chỉ đổi tên biến vẫn bị bắt.
    - `winnowing.py`: băm k-gram (K = 10 token), giữ giá trị nhỏ nhất trong mỗi cửa sổ W = 5. Mọi đoạn trùng dài từ 14 token trở lên đều được bắt.
    - `compare.py`: độ giống = số dấu vân tay chung / số dấu vân tay của bài ngắn hơn; kèm Jaccard để tham khảo. Ngưỡng nghi đạo 25%.
    - `report.py`: xuất báo cáo HTML, tô sáng các dòng trùng giữa hai bài.
    - Chọn K: em thử K = 5, 8, 10, 12 trên bộ mẫu, K = 10 tách rõ nhất giữa cặp chép và cặp tự viết.
- **5 Lambda** (`lambdas/`), đều dùng LabRole:
    - `upload-url`: cấp presigned URL để nộp bài thẳng lên S3; kiểm tra tên bài/sinh viên/file hợp lệ (sai → 400).
    - `fingerprint`: chạy khi có file mới trên S3 (S3 event), lưu dấu vân tay vào DynamoDB `Submissions`.
    - `start-compare`: nhận `POST /compare`, gọi bất đồng bộ hàm `compare`.
    - `compare`: **container image trên ECR** (`plagiarism-compare:tuan2-20261218-0414`, 192 MB, 1024 MB RAM). So mọi cặp, ghi cặp vượt ngưỡng vào `SimilarityPairs`, xuất báo cáo lên `reports/`.
    - `get-report`: nhận `GET /report`, trả danh sách cặp nghi đạo + link báo cáo (presigned, hết hạn sau 1 giờ).
- **API Gateway HTTP API** `plagiarism-api` với 3 đường dẫn: `POST /upload-url`, `POST /compare`, `GET /report`.
- **Script dựng bằng CLI:** `infra_tuan2.sh` (đóng image, push ECR, tạo 5 Lambda, nối S3 event, tạo API) và `chay_thu_aws.sh` (nộp 8 bài mẫu qua API, chờ xử lý, lấy báo cáo).
- **Bộ bài mẫu** `samples/bt01/` (8 bài ẩn danh, tự viết): 3 cặp chép có chủ đích (đổi tên biến, đảo thứ tự hàm, chép một hàm) và các bài tự viết.
- **Chạy thử trên máy** (`tools/chay_thu_local.py`, giả lập S3/DynamoDB) ngày 17/12 trước khi lên AWS: 8 kiểm thử đều qua.
- **Triển khai và chạy thử trên AWS Learner Lab** (us-east-1) ngày **18/12/2026, 11:13–11:22 giờ VN**: nền tuần 1 (S3, 2 bảng DynamoDB, ECR) vẫn còn; dựng thêm 5 Lambda + image + API trong khoảng 3 phút.

## 2. Kết quả chạy thử trên AWS (8 bài mẫu, 28 cặp)

| Cặp | Độ giống | Jaccard | Dấu vân tay chung | Cách tạo bài mẫu | Kết luận |
| --- | --- | --- | --- | --- | --- |
| sv01 – sv02 | 100% | 100% | 46 | sv02 chép sv01, đổi hết tên biến và chú thích | Nghi đạo ✔ |
| sv05 – sv06 | 100% | 100% | 46 | sv06 chép sv05, đổi tên biến và chuỗi in | Nghi đạo ✔ |
| sv01 – sv03 | 80% | 55% | 37 | sv03 chép sv01, đảo thứ tự hàm, thêm dòng in | Nghi đạo ✔ |
| sv02 – sv03 | 80% | 55% | 37 | (cùng nguồn sv01) | Nghi đạo ✔ |
| sv04 – sv08 | 31% | 17% | 11 | sv08 chép nguyên một hàm của sv04 | Nghi đạo ✔ |
| 23 cặp còn lại | ≤ 11% | ≤ 5% | ≤ 4 | bài tự viết | Không nghi ✔ |

- Đúng cả 5 cặp chép có chủ đích, không báo nhầm cặp nào. Kết quả trên AWS trùng với lần chạy trên máy ngày 17/12.
- Thời gian từ lúc nộp bài đến khi có báo cáo: **14 giây** (gồm chờ S3 event). Hàm `compare` chạy 0,76 s cho 28 cặp (CloudWatch: 757 ms, dùng 93 MB RAM).
- Ngân sách Learner Lab: vẫn $0/$50 sau khi chạy. Đã bấm End Lab sau khi lấy bằng chứng.

## 3. Kế hoạch tuần 3 (đến 25/12)

- Thử với bộ bài lớn hơn (30–50 bài, nhiều ngôn ngữ) để đo thời gian và xem giới hạn 10 Lambda song song.
- Thêm bỏ qua "code mẫu của giảng viên" (bài khung thầy phát sẵn không tính là đạo).
- Làm trang web đơn giản cho giảng viên (S3 static site) gọi 3 API.
- Viết test cho từng Lambda, ghi log có cấu trúc để đo trên CloudWatch.

## 4. Khó khăn / cách xử lý

- Learner Lab không cho tạo IAM role → mọi Lambda dùng LabRole có sẵn.
- LabRole chỉ đọc ECR nhưng CloudShell vẫn push được image bằng quyền của phiên lab → hàm `compare` kéo image bình thường.
- Gọi `compare` bất đồng bộ nên `POST /compare` trả ngay (202), client gọi `/report` sau vài giây.
- Lần đầu chạy, lệnh đọc log CloudWatch trong `chay_thu_aws.sh` báo "log group does not exist" vì log group của `compare` tạo sau lần gọi đầu; xem lại sau đó thì đã có log (ảnh 08). Sẽ sửa script chờ log group.

## 5. Bằng chứng

Repo GitHub (công khai): https://github.com/tranthinhhhh/cloud-plagiarism-877

- Commit trong khung tuần 2:
    - `ec1b9fc` (17/12/2026): bộ so sánh winnowing, 5 Lambda, script dựng AWS, 8 bài mẫu, chạy thử trên máy
    - commit ngày 18/12/2026: bằng chứng chạy trên AWS (`evidence/tuan2_aws/`) và báo cáo tuần 2 (`docs/`)
- Chạy thử trên máy: `evidence/tuan2_local/` (nhật ký, kết quả JSON, ảnh báo cáo HTML)
- Chạy trên AWS: `evidence/tuan2_aws/`
    - `evidence_infra_tuan2.txt`: đầu ra dựng 5 Lambda + image + API
    - `evidence_chay_thu_tuan2.txt`, `nhat_ky_20261218_0417.txt`: đầu ra chạy thử 8 bài
    - `report_bt01.json`, `reports_bt01/`: kết quả và báo cáo HTML tải về từ S3 (đã che chữ ký trong link)
    - Ảnh (`evidence/tuan2_aws/anh/`):
        - `tuan2_01_cloudshell_chay_thu.jpg`: CloudShell, giờ máy chủ, account, 8 bài nộp HTTP 200, 5 cặp nghi đạo
        - `tuan2_02_ecr_image.jpg`: ECR plagiarism-compare, image `tuan2-20261218-0414` đẩy lúc 11:15:50 (+07) 18/12
        - `tuan2_03_lambda_5_ham.jpg`: 5 hàm plagiarism-*, `compare` dạng Image
        - `tuan2_04_s3_trigger.jpg`: hàm `fingerprint` có trigger S3
        - `tuan2_05_api_routes_cli.jpg`, `tuan2_05b_api_routes_console.jpg`: 3 đường dẫn của plagiarism-api
        - `tuan2_06_dynamodb_pairs.jpg`, `tuan2_06b_dynamodb_scan_cli.jpg`: bảng SimilarityPairs có 5 dòng
        - `tuan2_07_bao_cao_html.jpg`: báo cáo tổng mở từ S3 (28 cặp, 5 cặp nghi đạo)
        - `tuan2_08_cloudwatch_compare.jpg`: log hàm `compare` (8 bài, 28 cặp, 5 nghi, 0,76 s)

## 6. Worklog tuần 2

| Ngày | Công việc | Số giờ | AI hỗ trợ |
| --- | --- | --- | --- |
| 13/12 | Đọc lại góp ý tuần 1, đọc bài winnowing kỹ hơn, chốt cách tính độ giống | 1,5 | không |
| 15/12 | Viết bộ tách token + winnowing, thử K = 5/8/10/12 trên bộ mẫu | 2 | Có — Claude viết khung code, em chạy thử và chọn K |
| 16/12 | Viết 8 bài mẫu, hàm so sánh + báo cáo HTML | 2 | Có — Claude viết hàm báo cáo HTML |
| 16–17/12 | Viết 5 Lambda, Dockerfile, script `infra_tuan2.sh`, chạy thử trên máy | 2,5 | Có — Claude viết Lambda và script, em đọc lại và chạy kiểm |
| 18/12 | Chạy Learner Lab: dựng, chạy thử 8 bài, chụp bằng chứng, viết báo cáo | 2 | Có — Claude chạy lệnh CloudShell, chụp ảnh, soạn báo cáo |
|  | **Tổng tuần 2** | **10 giờ** |  |
|  | **Tổng 2 tuần (7 + 10)** | **17 giờ** |  |

## 7. Sử dụng AI

Có dùng Claude (Anthropic, Claude Code) để: viết khung code bộ so sánh, 5 Lambda, Dockerfile và script CLI; chạy các lệnh trên CloudShell và chụp ảnh Console; soạn báo cáo này. Em tự chọn thuật toán và tham số, tự viết đề bài mẫu, kiểm tra lại kết quả từng cặp với cách tạo bài mẫu, và giải thích được từng thành phần khi vấn đáp. Chi tiết: `docs/KHAI_BAO_AI_TUAN2.md`.
