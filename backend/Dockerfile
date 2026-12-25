FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN grep -vi '^pywin32' requirements.txt > linux.txt
RUN pip install --no-cache-dir $(grep '^torch==' linux.txt) --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r linux.txt
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
COPY app ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]