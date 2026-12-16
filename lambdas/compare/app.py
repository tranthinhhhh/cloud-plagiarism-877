"""Lambda compare (container image trên ECR): so từng cặp bài của một bài tập.

Đầu vào: {"assignmentId": "bt01", "threshold": 0.25}
- Đọc danh sách bài từ DynamoDB Submissions, tải dấu vân tay từ S3.
- So mọi cặp trong MỘT lần chạy (Learner Lab chỉ cho 10 Lambda chạy song song nên không tách mỗi cặp một Lambda).
- Ghi cặp vượt ngưỡng vào DynamoDB SimilarityPairs; xuất báo cáo HTML lên s3://BUCKET/reports/<bài>/.
"""
import json
import os
import time
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key

from plagiarism.compare import compare_all
from plagiarism.report import index_page, pair_page, pair_filename

s3 = boto3.client("s3")
ddb = boto3.resource("dynamodb")
subs = ddb.Table(os.environ.get("TABLE_SUBMISSIONS", "Submissions"))
pairs_table = ddb.Table(os.environ.get("TABLE_PAIRS", "SimilarityPairs"))
BUCKET = os.environ["BUCKET"]


def _items(assignment):
    items, kw = [], {"KeyConditionExpression": Key("assignmentId").eq(assignment)}
    while True:
        r = subs.query(**kw)
        items += r["Items"]
        if "LastEvaluatedKey" not in r:
            return items
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]


def _get(key):
    return s3.get_object(Bucket=BUCKET, Key=key)["Body"].read().decode("utf-8", errors="replace")


def _put_html(key, text):
    s3.put_object(Bucket=BUCKET, Key=key, Body=text.encode("utf-8"), ContentType="text/html; charset=utf-8")


def handler(event, context):
    t0 = time.time()
    assignment = event["assignmentId"]
    threshold = float(event.get("threshold", 0.25))
    items = _items(assignment)
    fps = {it["studentId"]: json.loads(_get(it["fingerprintKey"]))["fingerprints"] for it in items}
    src_key = {it["studentId"]: it["sourceKey"] for it in items}
    pairs = compare_all(fps, threshold)

    prefix = "reports/%s/" % assignment
    _put_html(prefix + "index.html", index_page(assignment, pairs, threshold))
    with pairs_table.batch_writer() as bw:
        for p in pairs:
            if not p["suspect"]:
                continue
            page = prefix + pair_filename(p)
            _put_html(page, pair_page(assignment, p, _get(src_key[p["a"]]), _get(src_key[p["b"]])))
            bw.put_item(Item={
                "assignmentId": assignment, "pairId": p["pairId"], "studentA": p["a"], "studentB": p["b"],
                "score": Decimal(str(p["score"])), "jaccard": Decimal(str(p["jaccard"])),
                "commonFingerprints": p["common"], "reportKey": page,
            })
    result = {"assignmentId": assignment, "submissions": len(items), "pairs": len(pairs),
              "suspect": sum(1 for p in pairs if p["suspect"]), "reportKey": prefix + "index.html",
              "seconds": round(time.time() - t0, 2)}
    print(json.dumps(result))
    return result
