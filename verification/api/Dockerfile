FROM cgr.dev/chainguard/python:latest-dev@sha256:79cf63d11b9c9b0858e6b73eeff5a80d258ee590b99407cb4dd4690a90b257fc AS dependencies
WORKDIR /work
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --target=/tmp/site -r requirements.txt

FROM cgr.dev/chainguard/python:latest@sha256:54479ac01996bc9a46d6766cbc7986d7f33f53cd57b1d50fba7b288ee7f06a2d
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app:/opt/site
WORKDIR /app
COPY --from=dependencies /tmp/site /opt/site
COPY app ./app
USER 10001:10001
EXPOSE 8000
ENTRYPOINT ["/usr/bin/python"]
CMD ["-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
