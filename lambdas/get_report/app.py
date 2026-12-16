"""Lambda get-report: GET /report?assignmentId=bt01

Trả danh sách cặp nghi đạo (sắp theo độ giống giảm dần) và link báo cáo HTML (presigned, 1 giờ).
"""
import json
import os

import boto3
from boto3.dynamodb.conditions import Key

s3 = boto3.client("s3")
table = boto3.resource("dynamodb").Table(os.environ.get("TABLE_PAIRS", "SimilarityPairs"))
BUCKET = os.environ["BUCKET"]


def _url(key):
    return s3.generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=3600)


def handler(event, context):
    a = (event.get("queryStringParameters") or {}).get("assignmentId", "")
    if not a:
        return {"statusCode": 400, "body": json.dumps({"error": "thiếu assignmentId"})}
    items, kw = [], {"KeyConditionExpression": Key("assignmentId").eq(a)}
    while True:
        r = table.query(**kw)
        items += r["Items"]
        if "LastEvaluatedKey" not in r:
            break
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]
    items.sort(key=lambda it: -float(it["score"]))
    pairs = [{"studentA": it["studentA"], "studentB": it["studentB"], "score": float(it["score"]),
              "jaccard": float(it["jaccard"]), "report": _url(it["reportKey"])} for it in items]
    body = {"assignmentId": a, "suspectPairs": len(pairs), "pairs": pairs,
            "summaryReport": _url("reports/%s/index.html" % a)}
    return {"statusCode": 200, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}
