FROM python:3.12-slim
RUN pip install --no-cache-dir gradio==6.32.0 openai==3.50.0
COPY app.py /app/app.py
CMD ["python", "-u", "/app/app.py"]