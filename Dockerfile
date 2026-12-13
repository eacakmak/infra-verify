FROM python:3.12-slim
WORKDIR /app
COPY infra_verify /app/infra_verify
USER 65532:65532
ENTRYPOINT ["python", "-m", "infra_verify"]
