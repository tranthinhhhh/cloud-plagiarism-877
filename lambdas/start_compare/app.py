"""Lambda start-compare: POST /compare  body {"assignmentId": "bt01", "threshold": 0.25}

Gọi Lambda compare theo kiểu bất đồng bộ (Event) rồi trả 202 ngay,
vì API Gateway chỉ chờ tối đa 29 giây còn việc so cặp có thể lâu hơn.
"""
import json
import os
import re

import boto3

lam = boto3.client("lambda")
COMPARE_FN = os.environ["COMPARE_FN"]


def _resp(code, body):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except ValueError:
        return _resp(400, {"error": "body phải là JSON"})
    a = body.get("assignmentId", "")
    if not re.match(r"^[A-Za-z0-9_.-]{1,64}$", a):
        return _resp(400, {"error": "thiếu assignmentId"})
    payload = {"assignmentId": a, "threshold": float(body.get("threshold", 0.25))}
    lam.invoke(FunctionName=COMPARE_FN, InvocationType="Event", Payload=json.dumps(payload).encode())
    return _resp(202, {"started": True, **payload})
