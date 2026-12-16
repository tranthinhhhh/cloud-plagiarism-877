"""Lambda upload-url: cấp presigned URL để upload thẳng bài nộp lên S3.

Gọi qua API Gateway: POST /upload-url  body {"assignmentId": "bt01", "studentId": "sv01", "filename": "main.py"}
Trả về {"url": ..., "key": ...}; client PUT file vào url (hết hạn sau 15 phút).
Upload thẳng S3 nên không vướng giới hạn payload 6 MB của Lambda.
"""
import json
import os
import re

import boto3

s3 = boto3.client("s3")
BUCKET = os.environ["BUCKET"]
SAFE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


def _resp(code, body):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except ValueError:
        return _resp(400, {"error": "body phải là JSON"})
    a, s, f = body.get("assignmentId", ""), body.get("studentId", ""), body.get("filename", "")
    if not all(SAFE.match(x or "") for x in (a, s, f)):
        return _resp(400, {"error": "assignmentId, studentId, filename chỉ gồm chữ, số, _ . -"})
    key = "submissions/%s/%s/%s" % (a, s, f)
    url = s3.generate_presigned_url("put_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=900)
    return _resp(200, {"url": url, "key": key})
