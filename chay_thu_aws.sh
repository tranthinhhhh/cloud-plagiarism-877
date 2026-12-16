#!/usr/bin/env bash
# Chạy thử luồng thật trên AWS với bộ bài mẫu, ghi mọi đầu ra vào evidence/tuan2_aws/.
# Chạy sau infra_tuan2.sh, trong CloudShell, từ thư mục gốc repo:  bash chay_thu_aws.sh samples/bt01
set -uo pipefail
export AWS_REGION=us-east-1 AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=""
SAMPLES=${1:-samples/bt01}
A=$(basename "$SAMPLES")
API=$(cat .api_url)
ACC=$(aws sts get-caller-identity --query Account --output text)
BUCKET=plagiarism-22110236-$ACC
OUT=evidence/tuan2_aws; mkdir -p "$OUT"
LOG=$OUT/nhat_ky_$(date +%Y%m%d_%H%M).txt
exec > >(tee "$LOG") 2>&1

echo "== Chạy thử đề tài 877 trên AWS · $(TZ=Asia/Ho_Chi_Minh date '+%d/%m/%Y %H:%M:%S') giờ VN · account $ACC · $AWS_REGION"
echo "API: $API"
T0=$(date +%s)
for d in "$SAMPLES"/sv*/; do
  sv=$(basename "$d"); f=$(ls "$d" | head -1)
  R=$(curl -s -X POST "$API/upload-url" -H 'Content-Type: application/json' \
      -d "{\"assignmentId\":\"$A\",\"studentId\":\"$sv\",\"filename\":\"$f\"}")
  URL=$(echo "$R" | python3 -c 'import sys,json;print(json.load(sys.stdin)["url"])')
  CODE=$(curl -s -o /dev/null -w '%{http_code}' -X PUT --upload-file "$d$f" "$URL")
  echo "  $sv/$f: xin URL → $(echo "$R" | python3 -c 'import sys,json;print(json.load(sys.stdin)["key"])') · PUT S3 → HTTP $CODE"
done

echo; echo "-- Chờ Lambda fingerprint xử lý (S3 event)..."
for i in $(seq 1 20); do
  N=$(aws dynamodb query --table-name Submissions --key-condition-expression "assignmentId = :a" \
      --expression-attribute-values "{\":a\":{\"S\":\"$A\"}}" --select COUNT --query Count --output text)
  echo "  sau $((i*3)) s: $N bài đã có dấu vân tay"; [ "$N" -ge "$(ls -d "$SAMPLES"/sv*/ | wc -l)" ] && break; sleep 3
done
aws dynamodb query --table-name Submissions --key-condition-expression "assignmentId = :a" \
  --expression-attribute-values "{\":a\":{\"S\":\"$A\"}}" \
  --query "Items[].[studentId.S,language.S,tokenCount.N,fingerprintCount.N,createdAt.S]" --output table

echo; echo "-- POST /compare"
curl -s -X POST "$API/compare" -H 'Content-Type: application/json' -d "{\"assignmentId\":\"$A\",\"threshold\":0.25}"; echo
for i in $(seq 1 20); do
  aws s3api head-object --bucket "$BUCKET" --key "reports/$A/index.html" >/dev/null 2>&1 && break; sleep 3
done

echo; echo "-- GET /report"
curl -s "$API/report?assignmentId=$A" > "$OUT/report_$A.json"
python3 - "$OUT/report_$A.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
print("  %d cặp nghi đạo:" % d["suspectPairs"])
for p in d["pairs"]:
    print("    %s – %s: %.0f%% (jaccard %.0f%%)" % (p["studentA"], p["studentB"], p["score"] * 100, p["jaccard"] * 100))
print("  Link báo cáo tổng (hết hạn sau 1 giờ):", d["summaryReport"][:90] + "...")
EOF
echo "  Tổng thời gian từ lúc upload: $(( $(date +%s) - T0 )) s"

echo; echo "-- Tải báo cáo HTML về evidence"
aws s3 cp "s3://$BUCKET/reports/$A/" "$OUT/reports_$A/" --recursive --only-show-errors && ls "$OUT/reports_$A/"

echo; echo "-- Kiểm tra lỗi đầu vào"
curl -s -w '  → HTTP %{http_code}\n' -X POST "$API/upload-url" -d '{"assignmentId":"../x","studentId":"a","filename":"b"}'

echo; echo "-- Log CloudWatch 15 phút gần nhất"
for fn in plagiarism-fingerprint plagiarism-compare; do
  echo "[$fn]"; aws logs tail "/aws/lambda/$fn" --since 15m --format short | grep -E "REPORT|assignmentId" | tail -12
done
echo; echo "Nhật ký: $LOG"
