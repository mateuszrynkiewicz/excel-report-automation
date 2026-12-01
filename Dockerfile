FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
ENV PYTHONPATH=/app/src
# Mount your files:  docker run -v "$PWD/data/input:/app/data/input" -v "$PWD/output:/app/output" excel-report
ENTRYPOINT ["python", "-m", "excel_report"]
