# Dựng nền tuần 1 trên AWS Learner Lab — đề tài 877

Làm theo thứ tự. Mỗi bước có ô `[ ]`: làm xong thì đánh dấu, ghi giờ vào worklog.
Căn cứ: README Learner Lab (cập nhật 2025-06-24) + yêu cầu đề tài trên projects-fit.

## 0. Trước khi bắt đầu
- [ ] Ghi giờ bắt đầu.
- [ ] AWS Academy → khóa **AWS Academy Learner Lab [197937]** → Modules → **Launch AWS Academy Learner Lab** → **Start Lab**. Chờ chấm cạnh chữ AWS chuyển xanh.
- [ ] Ghi lại **ngân sách còn lại** hiện ở đầu khung lab (cần cho báo cáo chi phí cuối đợt).
- [ ] Bấm chữ **AWS** để mở Console. Góc trên phải phải là **N. Virginia (us-east-1)**.

## 1. Mở CloudShell và đặt biến
Biểu tượng `>_` trên thanh trên cùng của Console. Dán:

```bash
export AWS_REGION=us-east-1
ACC=$(aws sts get-caller-identity --query Account --output text)
BUCKET=plagiarism-22110236-$ACC
TAGS_S3='TagSet=[{Key=Project,Value=PlagiarismDetect},{Key=Owner,Value=22110236}]'
echo "Account: $ACC  Bucket: $BUCKET"
```
- [ ] Chụp màn hình kết quả (thấy Account ID).

## 2. S3 bucket (chứa bài nộp và báo cáo)
```bash
aws s3api create-bucket --bucket $BUCKET
aws s3api put-public-access-block --bucket $BUCKET \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-tagging --bucket $BUCKET --tagging "$TAGS_S3"
aws s3api put-object --bucket $BUCKET --key submissions/
aws s3api put-object --bucket $BUCKET --key reports/
aws s3 ls s3://$BUCKET/
```
- [ ] Chụp: trang S3 của bucket, tab **Properties** (thấy tag) + góc phải có region.

## 3. DynamoDB (2 bảng, trả tiền theo lượt → gần như 0 đồng khi không dùng)
```bash
aws dynamodb create-table --table-name Submissions \
  --attribute-definitions AttributeName=assignmentId,AttributeType=S AttributeName=studentId,AttributeType=S \
  --key-schema AttributeName=assignmentId,KeyType=HASH AttributeName=studentId,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --tags Key=Project,Value=PlagiarismDetect Key=Owner,Value=22110236

aws dynamodb create-table --table-name SimilarityPairs \
  --attribute-definitions AttributeName=assignmentId,AttributeType=S AttributeName=pairId,AttributeType=S \
  --key-schema AttributeName=assignmentId,KeyType=HASH AttributeName=pairId,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --tags Key=Project,Value=PlagiarismDetect Key=Owner,Value=22110236

aws dynamodb list-tables
```
`pairId` có dạng `svA#svB`.
- [ ] Chụp: DynamoDB → Tables (thấy 2 bảng, trạng thái Active).

## 4. ECR repository (chỗ để image bộ so sánh — tuần 2 mới push)
```bash
aws ecr create-repository --repository-name plagiarism-compare \
  --tags Key=Project,Value=PlagiarismDetect Key=Owner,Value=22110236
```
Lưu ý README: LabRole chỉ **đọc** được ECR; push image phải làm bằng tài khoản console (CloudShell) — đúng như cách này.
- [ ] Chụp: ECR → Repositories.

## 5. Kiểm tra LabRole (không tạo role mới)
```bash
aws iam get-role --role-name LabRole --query 'Role.Arn' --output text
```
- [ ] Chụp kết quả. Ghi ARN vào báo cáo (tuần 2 gắn cho Lambda).

## 6. Kiểm tra tag + dọn
```bash
aws resourcegroupstaggingapi get-resources \
  --tag-filters Key=Project,Values=PlagiarismDetect --query 'ResourceTagMappingList[].ResourceARN'
```
- [ ] Chụp kết quả (bằng chứng tag đủ).
- Tuần này **không** tạo EC2, NAT Gateway hay RDS → không có gì chạy tốn tiền. S3 rỗng và DynamoDB theo lượt có thể để lại giữa các phiên.
- [ ] **End Lab** khi xong. Ghi giờ kết thúc.

## 7. Git
- [ ] Tạo repo GitHub (ví dụ `cloud-plagiarism-877`), đưa vào: `so_do/kien_truc_v3.svg`, file này, báo cáo tuần 1. Đề tài yêu cầu source/template trên Git.

## Ảnh cần có (đề tài yêu cầu thấy Account ID, Region, thời gian)
Chụp cả màn hình Mac để thanh menu hiện giờ. Đặt tên `tuan1_01_cloudshell.png`, `tuan1_02_s3.png`… vào thư mục `bang_chung/`.
