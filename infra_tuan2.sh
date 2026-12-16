#!/usr/bin/env bash
# Dựng phần xử lý tuần 2 (chạy trong CloudShell của AWS Learner Lab, us-east-1, từ thư mục gốc repo).
# Cần nền tuần 1 đã có: bucket, 2 bảng DynamoDB, ECR repo plagiarism-compare (infra_tuan1.sh).
# Chạy lại nhiều lần được: hàm đã có thì cập nhật code, không tạo trùng.
# Không có Docker (hoặc hết dung lượng) thì chạy: NO_DOCKER=1 bash infra_tuan2.sh  → compare đóng gói zip.
set -euo pipefail
export AWS_REGION=us-east-1 AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=""
ACC=$(aws sts get-caller-identity --query Account --output text)
BUCKET=plagiarism-22110236-$ACC
ROLE=$(aws iam get-role --role-name LabRole --query Role.Arn --output text)
REPO=$ACC.dkr.ecr.$AWS_REGION.amazonaws.com/plagiarism-compare
TAGS="Project=PlagiarismDetect,Owner=22110236"
ENV="Variables={BUCKET=$BUCKET,TABLE_SUBMISSIONS=Submissions,TABLE_PAIRS=SimilarityPairs,COMPARE_FN=plagiarism-compare}"
BUILD=$(mktemp -d)
echo "Account $ACC · bucket $BUCKET · role $ROLE"

wait_fn() { aws lambda wait function-updated-v2 --function-name "$1" 2>/dev/null || aws lambda wait function-updated --function-name "$1"; }

# ---- 1. Lambda dạng zip: upload-url, fingerprint, start-compare, get-report (+ compare nếu NO_DOCKER) ----
deploy_zip() {  # $1 tên hàm, $2 thư mục trong lambdas/, $3 timeout, $4 memory
  local z=$BUILD/$2.zip
  rm -rf "$BUILD/$2" && mkdir -p "$BUILD/$2"
  cp "lambdas/$2/app.py" "$BUILD/$2/" && cp -r src/plagiarism "$BUILD/$2/"
  (cd "$BUILD/$2" && zip -qr "$z" .)
  if aws lambda get-function --function-name "$1" >/dev/null 2>&1; then
    aws lambda update-function-code --function-name "$1" --zip-file "fileb://$z" --query LastModified --output text
    wait_fn "$1"
    aws lambda update-function-configuration --function-name "$1" --environment "$ENV" --timeout "$3" --memory-size "$4" --query LastModified --output text
  else
    aws lambda create-function --function-name "$1" --runtime python3.12 --handler app.handler --role "$ROLE" \
      --zip-file "fileb://$z" --timeout "$3" --memory-size "$4" --environment "$ENV" --tags "$TAGS" --query FunctionArn --output text
  fi
  wait_fn "$1"
}
deploy_zip plagiarism-upload-url    upload_url    10  128
deploy_zip plagiarism-fingerprint   fingerprint   60  256
deploy_zip plagiarism-start-compare start_compare 10  128
deploy_zip plagiarism-get-report    get_report    15  128

# ---- 2. Lambda compare: container image trên ECR ----
if [ "${NO_DOCKER:-0}" = "1" ]; then
  deploy_zip plagiarism-compare compare 300 1024
else
  aws ecr get-login-password | docker login --username AWS --password-stdin "${REPO%%/*}"
  TAG=tuan2-$(date +%Y%m%d-%H%M)
  docker build --platform linux/amd64 --provenance=false -f lambdas/compare/Dockerfile -t "$REPO:$TAG" -t "$REPO:latest" .
  docker push "$REPO:$TAG" && docker push "$REPO:latest"
  if aws lambda get-function --function-name plagiarism-compare >/dev/null 2>&1; then
    aws lambda update-function-code --function-name plagiarism-compare --image-uri "$REPO:$TAG" --query LastModified --output text
    wait_fn plagiarism-compare
    aws lambda update-function-configuration --function-name plagiarism-compare --environment "$ENV" --query LastModified --output text
  else
    aws lambda create-function --function-name plagiarism-compare --package-type Image --code ImageUri="$REPO:$TAG" \
      --role "$ROLE" --timeout 300 --memory-size 1024 --environment "$ENV" --tags "$TAGS" --query FunctionArn --output text
  fi
  wait_fn plagiarism-compare
fi

# ---- 3. S3 → fingerprint: file mới trong submissions/ tự kích hoạt ----
FP_ARN=$(aws lambda get-function --function-name plagiarism-fingerprint --query Configuration.FunctionArn --output text)
aws lambda add-permission --function-name plagiarism-fingerprint --statement-id s3-submissions --action lambda:InvokeFunction \
  --principal s3.amazonaws.com --source-arn "arn:aws:s3:::$BUCKET" --source-account "$ACC" >/dev/null 2>&1 || true
aws s3api put-bucket-notification-configuration --bucket "$BUCKET" --notification-configuration "{
  \"LambdaFunctionConfigurations\": [{\"LambdaFunctionArn\": \"$FP_ARN\", \"Events\": [\"s3:ObjectCreated:*\"],
  \"Filter\": {\"Key\": {\"FilterRules\": [{\"Name\": \"prefix\", \"Value\": \"submissions/\"}]}}}]}"

# ---- 4. API Gateway (HTTP API): 3 đường dẫn ----
API_ID=$(aws apigatewayv2 get-apis --query "Items[?Name=='plagiarism-api'].ApiId | [0]" --output text)
if [ "$API_ID" = "None" ] || [ -z "$API_ID" ]; then
  API_ID=$(aws apigatewayv2 create-api --name plagiarism-api --protocol-type HTTP \
    --cors-configuration '{"AllowOrigins":["*"],"AllowMethods":["GET","POST","PUT"],"AllowHeaders":["*"]}' \
    --tags Project=PlagiarismDetect,Owner=22110236 --query ApiId --output text)
  aws apigatewayv2 create-stage --api-id "$API_ID" --stage-name '$default' --auto-deploy >/dev/null
fi
route() {  # $1 "METHOD /path", $2 tên hàm
  local arn integ
  arn=$(aws lambda get-function --function-name "$2" --query Configuration.FunctionArn --output text)
  if [ "$(aws apigatewayv2 get-routes --api-id "$API_ID" --query "Items[?RouteKey=='$1'] | length(@)")" = "0" ]; then
    integ=$(aws apigatewayv2 create-integration --api-id "$API_ID" --integration-type AWS_PROXY \
      --integration-uri "$arn" --payload-format-version 2.0 --query IntegrationId --output text)
    aws apigatewayv2 create-route --api-id "$API_ID" --route-key "$1" --target "integrations/$integ" >/dev/null
    aws lambda add-permission --function-name "$2" --statement-id "apigw-$API_ID" --action lambda:InvokeFunction \
      --principal apigateway.amazonaws.com --source-arn "arn:aws:execute-api:$AWS_REGION:$ACC:$API_ID/*" >/dev/null 2>&1 || true
  fi
}
route "POST /upload-url" plagiarism-upload-url
route "POST /compare"    plagiarism-start-compare
route "GET /report"      plagiarism-get-report

API_URL=$(aws apigatewayv2 get-api --api-id "$API_ID" --query ApiEndpoint --output text)
echo "$API_URL" > .api_url
echo
echo "== Xong. API: $API_URL"
aws lambda list-functions --query "Functions[?starts_with(FunctionName,'plagiarism-')].[FunctionName,PackageType,Runtime,MemorySize,Timeout]" --output table
aws ecr describe-images --repository-name plagiarism-compare --query "imageDetails[].[imageTags[0],imageSizeInBytes,imagePushedAt]" --output table 2>/dev/null || true
