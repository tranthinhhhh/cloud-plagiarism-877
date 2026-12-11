#!/usr/bin/env bash
# Dựng nền tuần 1 (chạy trong CloudShell của AWS Learner Lab, us-east-1)
set -e
export AWS_REGION=us-east-1 AWS_DEFAULT_REGION=us-east-1
ACC=$(aws sts get-caller-identity --query Account --output text)
BUCKET=plagiarism-22110236-$ACC
aws s3api create-bucket --bucket $BUCKET
aws s3api put-public-access-block --bucket $BUCKET --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-tagging --bucket $BUCKET --tagging 'TagSet=[{Key=Project,Value=PlagiarismDetect},{Key=Owner,Value=22110236}]'
aws s3api put-object --bucket $BUCKET --key submissions/
aws s3api put-object --bucket $BUCKET --key reports/
for T in "Submissions assignmentId studentId" "SimilarityPairs assignmentId pairId"; do set -- $T
  aws dynamodb create-table --table-name $1 --attribute-definitions AttributeName=$2,AttributeType=S AttributeName=$3,AttributeType=S \
    --key-schema AttributeName=$2,KeyType=HASH AttributeName=$3,KeyType=RANGE --billing-mode PAY_PER_REQUEST \
    --tags Key=Project,Value=PlagiarismDetect Key=Owner,Value=22110236
done
aws ecr create-repository --repository-name plagiarism-compare --tags Key=Project,Value=PlagiarismDetect Key=Owner,Value=22110236
aws iam get-role --role-name LabRole --query Role.Arn --output text
