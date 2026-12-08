FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY app.py config.py md_loader.py prompt_builder.py llm_client.py /app/

CMD ["python", "-u", "/app/app.py"]