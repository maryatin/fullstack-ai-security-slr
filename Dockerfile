FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY reference-architecture/02-backend-guardrail-proxy/guardrail_proxy.py .
EXPOSE 8000
CMD ["uvicorn", "guardrail_proxy:app", "--host", "0.0.0.0", "--port", "8000"]
