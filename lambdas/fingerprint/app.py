"""Lambda fingerprint: chạy khi có file mới trong s3://BUCKET/submissions/<bài>/<sv>/<file>.

Đọc file → tách token (bỏ chú thích, đổi tên biến) → tính dấu vân tay winnowing →
lưu dấu vân tay ra S3 (fingerprints/<bài>/<sv>.json) và ghi một dòng vào DynamoDB Submissions.
Dấu vân tay để ở S3 vì một bài dài có thể vượt giới hạn 400 KB của một item DynamoDB.
"""
import json
import os
import time
import urllib.parse

import boto3

from plagiarism.tokenizer import tokenize, language_of
from plagiarism.winnowing import fingerprint

s3 = boto3.client("s3")
table = boto3.resource("dynamodb").Table(os.environ.get("TABLE_SUBMISSIONS", "Submissions"))
BUCKET = os.environ["BUCKET"]


def process(key):
    parts = key.split("/")
    if len(parts) != 4 or parts[0] != "submissions":
        return {"skipped": key}
    _, assignment, student, filename = parts
    code = s3.get_object(Bucket=BUCKET, Key=key)["Body"].read().decode("utf-8", errors="replace")
    lang = language_of(filename)
    tokens = tokenize(code, lang)
    fp = fingerprint(tokens)
    fp_key = "fingerprints/%s/%s.json" % (assignment, student)
    s3.put_object(Bucket=BUCKET, Key=fp_key, ContentType="application/json",
                  Body=json.dumps({"fingerprints": fp}).encode("utf-8"))
    table.put_item(Item={
        "assignmentId": assignment, "studentId": student, "sourceKey": key, "fingerprintKey": fp_key,
        "language": lang, "tokenCount": len(tokens), "fingerprintCount": len(fp),
        "createdAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    })
    return {"assignmentId": assignment, "studentId": student, "tokens": len(tokens), "fingerprints": len(fp)}


def handler(event, context):
    results = []
    for rec in event.get("Records", []):
        key = urllib.parse.unquote_plus(rec["s3"]["object"]["key"])
        results.append(process(key))
    print(json.dumps(results, ensure_ascii=False))
    return results
