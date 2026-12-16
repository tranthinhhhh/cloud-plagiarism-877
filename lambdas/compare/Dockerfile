# Image cho Lambda compare. Build từ thư mục gốc repo:
#   docker build --platform linux/amd64 --provenance=false -f lambdas/compare/Dockerfile -t plagiarism-compare .
FROM public.ecr.aws/lambda/python:3.12
COPY src/plagiarism ${LAMBDA_TASK_ROOT}/plagiarism
COPY lambdas/compare/app.py ${LAMBDA_TASK_ROOT}/app.py
CMD ["app.handler"]
