"""Chạy thử toàn bộ luồng trên máy, KHÔNG cần AWS.

Giả lập S3 bằng một thư mục, DynamoDB bằng dict, rồi gọi đúng các hàm handler của Lambda
theo thứ tự thật: upload-url → (PUT file) → fingerprint (sự kiện S3) → start-compare → compare → get-report.

Cách chạy (từ thư mục gốc repo):
    python3 tools/chay_thu_local.py samples/bt01 evidence/tuan2_local
Kết quả: evidence/tuan2_local/{s3/..., ket_qua.json, nhat_ky.txt}
"""
import importlib.util
import json
import os
import shutil
import sys
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

LOG = []


def log(*a):
    line = " ".join(str(x) for x in a)
    print(line)
    LOG.append(line)


# ---------------- giả lập boto3 ----------------
class FakeBody:
    def __init__(self, data):
        self._d = data

    def read(self):
        return self._d


class FakeS3:
    def __init__(self, root):
        self.root = root

    def _p(self, bucket, key):
        return os.path.join(self.root, bucket, key)

    def put_object(self, Bucket, Key, Body=b"", ContentType=None):
        p = self._p(Bucket, Key)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(Body if isinstance(Body, bytes) else Body.encode())

    def get_object(self, Bucket, Key):
        with open(self._p(Bucket, Key), "rb") as f:
            return {"Body": FakeBody(f.read())}

    def generate_presigned_url(self, op, Params, ExpiresIn):
        return "https://%s.s3.amazonaws.com/%s?X-Amz-Expires=%d&op=%s" % (Params["Bucket"], Params["Key"], ExpiresIn, op)


class FakeKeyCond:
    def __init__(self, name):
        self.name = name

    def eq(self, v):
        return (self.name, v)


class FakeTable:
    def __init__(self, name, keys):
        self.name, self.keys, self.items = name, keys, {}

    def put_item(self, Item):
        self.items[tuple(Item[k] for k in self.keys)] = Item

    def query(self, KeyConditionExpression, **kw):
        k, v = KeyConditionExpression
        return {"Items": [it for it in self.items.values() if it[k] == v]}

    def batch_writer(self):
        table = self

        class BW:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def put_item(self, Item):
                table.put_item(Item)

        return BW()


class FakeDynamo:
    tables = {"Submissions": FakeTable("Submissions", ("assignmentId", "studentId")),
              "SimilarityPairs": FakeTable("SimilarityPairs", ("assignmentId", "pairId"))}

    def Table(self, name):
        return self.tables[name]


class FakeLambda:
    handlers = {}

    def invoke(self, FunctionName, InvocationType, Payload):
        log("  [lambda.invoke]", FunctionName, InvocationType, Payload.decode())
        self.handlers[FunctionName](json.loads(Payload), None)  # chạy luôn (giả lập Event)
        return {"StatusCode": 202}


def install_fake_boto3(s3_root):
    s3 = FakeS3(s3_root)
    boto3 = types.ModuleType("boto3")
    boto3.client = lambda name: {"s3": s3, "lambda": FakeLambda()}[name]
    boto3.resource = lambda name: FakeDynamo()
    dyn = types.ModuleType("boto3.dynamodb")
    cond = types.ModuleType("boto3.dynamodb.conditions")
    cond.Key = FakeKeyCond
    sys.modules.update({"boto3": boto3, "boto3.dynamodb": dyn, "boto3.dynamodb.conditions": cond})
    return s3


def load_handler(folder):
    spec = importlib.util.spec_from_file_location("lambda_" + folder, os.path.join(ROOT, "lambdas", folder, "app.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.handler


# ---------------- chạy ----------------
def main(sample_dir, out_dir):
    assignment = os.path.basename(os.path.normpath(sample_dir))
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    bucket = "plagiarism-22110236-LOCAL"
    os.environ.update({"BUCKET": bucket, "COMPARE_FN": "plagiarism-compare"})
    s3 = install_fake_boto3(os.path.join(out_dir, "s3"))

    upload_url = load_handler("upload_url")
    fingerprint = load_handler("fingerprint")
    start_compare = load_handler("start_compare")
    compare = load_handler("compare")
    get_report = load_handler("get_report")
    FakeLambda.handlers["plagiarism-compare"] = compare

    log("== Chạy thử luồng đề tài 877 trên máy,", time.strftime("%d/%m/%Y %H:%M:%S"))
    students = sorted(d for d in os.listdir(sample_dir) if os.path.isdir(os.path.join(sample_dir, d)))
    t0 = time.time()
    for sv in students:
        fname = sorted(os.listdir(os.path.join(sample_dir, sv)))[0]
        r = upload_url({"body": json.dumps({"assignmentId": assignment, "studentId": sv, "filename": fname})}, None)
        key = json.loads(r["body"])["key"]
        with open(os.path.join(sample_dir, sv, fname), "rb") as f:
            s3.put_object(Bucket=bucket, Key=key, Body=f.read())  # client PUT vào presigned URL
        ev = {"Records": [{"s3": {"bucket": {"name": bucket}, "object": {"key": key}}}]}
        res = fingerprint(ev, None)[0]
        log("  upload + fingerprint %s: %d token, %d dấu vân tay" % (sv, res["tokens"], res["fingerprints"]))

    # kiểm tra lỗi đầu vào
    bad = upload_url({"body": json.dumps({"assignmentId": "../x", "studentId": "a", "filename": "b"})}, None)
    log("  upload-url với assignmentId sai →", bad["statusCode"], json.loads(bad["body"])["error"])

    r = start_compare({"body": json.dumps({"assignmentId": assignment, "threshold": 0.25})}, None)
    log("  POST /compare →", r["statusCode"], r["body"])
    rep = get_report({"queryStringParameters": {"assignmentId": assignment}}, None)
    body = json.loads(rep["body"])
    log("  GET /report →", rep["statusCode"], "%d cặp nghi đạo" % body["suspectPairs"])
    for p in body["pairs"]:
        log("    %s – %s: %.0f%%" % (p["studentA"], p["studentB"], p["score"] * 100))
    log("  Tổng thời gian: %.2f s" % (time.time() - t0))

    # bảng đầy đủ mọi cặp, đọc lại từ báo cáo HTML không đủ nên tính lại để in
    from plagiarism.compare import compare_all
    fps = {}
    for sv in students:
        with open(os.path.join(out_dir, "s3", bucket, "fingerprints", assignment, sv + ".json")) as f:
            fps[sv] = json.load(f)["fingerprints"]
    allp = compare_all(fps, 0.25)
    with open(os.path.join(out_dir, "ket_qua.json"), "w") as f:
        json.dump({"assignmentId": assignment, "pairs": [
            {k: p[k] for k in ("a", "b", "score", "jaccard", "common", "suspect", "lines_a", "lines_b")} for p in allp]},
            f, ensure_ascii=False, indent=1)
    log("\nBảng mọi cặp (độ giống = chung / bài ngắn hơn):")
    for p in allp:
        log("  %s – %s  %5.1f%%  jaccard %5.1f%%  %s" % (p["a"], p["b"], p["score"] * 100, p["jaccard"] * 100,
                                                       "NGHI ĐẠO" if p["suspect"] else ""))
    with open(os.path.join(out_dir, "nhat_ky.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "samples/bt01",
         sys.argv[2] if len(sys.argv) > 2 else "evidence/tuan2_local")
