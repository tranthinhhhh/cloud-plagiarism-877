# Hướng dẫn chạy tuần 2 trên AWS Learner Lab (khoảng 1–1,5 giờ)

Mục tiêu: đưa 5 Lambda + image ECR lên AWS, chạy thử 8 bài mẫu, lưu bằng chứng vào `evidence/tuan2_aws/`.

## 0. Chuẩn bị
1. Vào AWS Academy → Learner Lab → **Start Lab**, chờ chấm xanh → bấm **AWS** để mở Console (region **us-east-1**).
2. Mở **CloudShell** (biểu tượng `>_` trên thanh trên cùng).
3. Đưa code lên CloudShell, chọn một cách:
   - **Cách A (đã push GitHub):** `git clone https://github.com/tranthinhhhh/cloud-plagiarism-877.git && cd cloud-plagiarism-877`
   - **Cách B (chưa push):** CloudShell → **Actions → Upload file** → chọn `tuan2_cloudshell.zip`, rồi:
     ```bash
     unzip -oq tuan2_cloudshell.zip -d cloud-plagiarism-877 && cd cloud-plagiarism-877
     ```

## 1. Kiểm tra nền tuần 1 còn không (Learner Lab có thể đã xoá khi hết phiên)
```bash
aws s3 ls | grep plagiarism; aws dynamodb list-tables; aws ecr describe-repositories --query "repositories[].repositoryName"
```
Thiếu cái nào thì chạy lại `bash infra_tuan1.sh` (báo lỗi "already exists" với cái đã có là bình thường).

## 2. Dựng 5 Lambda + image ECR + API (khoảng 5–8 phút)
```bash
bash infra_tuan2.sh 2>&1 | tee evidence_infra_tuan2.txt
```
Nếu lỗi Docker / hết dung lượng: `NO_DOCKER=1 bash infra_tuan2.sh` (compare sẽ đóng gói zip thay vì image).

## 3. Chạy thử 8 bài mẫu
```bash
bash chay_thu_aws.sh samples/bt01
```
Kết quả mong đợi: 5 cặp nghi đạo (sv01–sv02 100%, sv05–sv06 100%, sv01–sv03 và sv02–sv03 khoảng 80%, sv04–sv08 khoảng 31%).

## 4. Chụp ảnh bằng chứng (lưu tên như dưới, gửi em)
| Tên ảnh | Chụp gì |
|---|---|
| `tuan2_01_cloudshell_chay_thu.png` | Màn CloudShell lúc `chay_thu_aws.sh` chạy xong (thấy giờ, account, 5 cặp) |
| `tuan2_02_ecr_image.png` | ECR → plagiarism-compare → tab Images (thấy tag `tuan2-...`, thời gian push) |
| `tuan2_03_lambda_5_ham.png` | Lambda → Functions, gõ `plagiarism` (thấy 5 hàm, compare là Image) |
| `tuan2_04_s3_trigger.png` | Lambda plagiarism-fingerprint → sơ đồ trên cùng có S3 trigger |
| `tuan2_05_api_routes.png` | API Gateway → plagiarism-api → Routes (3 đường dẫn) |
| `tuan2_06_dynamodb_pairs.png` | DynamoDB → SimilarityPairs → Explore items (5 dòng) |
| `tuan2_07_bao_cao_html.png` | Mở link "báo cáo tổng" in ra ở bước 3 trên trình duyệt |
| `tuan2_08_cloudwatch.png` | CloudWatch → Log groups → /aws/lambda/plagiarism-compare → log mới nhất |

## 5. Tải bằng chứng về máy
```bash
zip -qr evidence_tuan2_aws.zip evidence/tuan2_aws evidence_infra_tuan2.txt
```
CloudShell → **Actions → Download file** → `cloud-plagiarism-877/evidence_tuan2_aws.zip`.

## 6. Tắt lab
Bấm **End Lab** để không tốn credit (Lambda/S3/DynamoDB gần như 0 đồng khi không chạy).
