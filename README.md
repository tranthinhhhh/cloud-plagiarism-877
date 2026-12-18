# cloud-plagiarism-877

Đề tài 877 — Source Code Plagiarism Detection for Programming Assignments (Cloud Computing đợt 2, HK1 2026-2027).
Sinh viên: 22110236 · GVHD: Huỳnh Xuân Phụng.
Phase 1 trên AWS Learner Lab (us-east-1): S3, Lambda (container image trên ECR), DynamoDB, API Gateway.

## Tuần 1 (04/12 – 12/12/2026)

| Nội dung | File |
|---|---|
| Báo cáo tuần 1 (bản cuối) | [docs/BAO_CAO_TUAN1.md](docs/BAO_CAO_TUAN1.md) |
| Khai báo sử dụng AI | [docs/KHAI_BAO_AI_TUAN1.md](docs/KHAI_BAO_AI_TUAN1.md) |
| Sơ đồ kiến trúc | [so_do/kien_truc_v3.png](so_do/kien_truc_v3.png) · [SVG](so_do/kien_truc_v3.svg) |
| Script dựng nền (CLI) | [infra_tuan1.sh](infra_tuan1.sh) |
| Hướng dẫn dựng nền | [docs/HUONG_DAN_DUNG_NEN_TUAN1.md](docs/HUONG_DAN_DUNG_NEN_TUAN1.md) |
| Đầu ra lệnh dựng nền (11/12, 11:08–11:12 giờ VN) | [anh_bang_chung/DAU_RA_LENH_11-12-2026.txt](anh_bang_chung/DAU_RA_LENH_11-12-2026.txt) |
| Ảnh CloudShell: Account ID, region, giờ, 4 tài nguyên theo tag | [tuan1_01](anh_bang_chung/tuan1_01_cloudshell_tag_20261211_1112ICT.jpg) |
| Ảnh S3 bucket | [tuan1_02](anh_bang_chung/tuan1_02_s3_danh_sach_bucket.jpg) |
| Ảnh tag Project/Owner của bucket | [tuan1_03](anh_bang_chung/tuan1_03_s3_tag_Project_Owner.jpg) |
| Ảnh 2 bảng DynamoDB Active | [tuan1_04](anh_bang_chung/tuan1_04_dynamodb_2_bang_Active.jpg) |
| Ảnh ECR repository | [tuan1_05](anh_bang_chung/tuan1_05_ecr_repository.jpg) |

`docs/BAO_CAO_TUAN1_v3.md` là bản nháp ngày 11/12, giữ lại để đối chiếu.

## Tuần 2 (12/12 – 18/12/2026)

| Nội dung | File |
|---|---|
| Báo cáo tuần 2 | [docs/BAO_CAO_TUAN2.md](docs/BAO_CAO_TUAN2.md) |
| Khai báo sử dụng AI | [docs/KHAI_BAO_AI_TUAN2.md](docs/KHAI_BAO_AI_TUAN2.md) |
| Bộ so sánh winnowing | [src/plagiarism/](src/plagiarism/) |
| 5 Lambda (compare = container image ECR) | [lambdas/](lambdas/) |
| Script dựng AWS / chạy thử | [infra_tuan2.sh](infra_tuan2.sh) · [chay_thu_aws.sh](chay_thu_aws.sh) |
| 8 bài mẫu | [samples/bt01/](samples/bt01/) |
| Chạy thử trên máy (17/12) | [evidence/tuan2_local/](evidence/tuan2_local/) |
| Chạy trên AWS (18/12) + 10 ảnh | [evidence/tuan2_aws/](evidence/tuan2_aws/) |

## Các tuần sau
Mã Lambda, bộ so sánh winnowing, mẫu IaC (CLI).
