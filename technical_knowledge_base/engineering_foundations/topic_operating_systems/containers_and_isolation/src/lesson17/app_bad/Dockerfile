# SLOW TO REBUILD: the code is copied before the libraries are installed
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt train.py ./
RUN pip install --no-cache-dir -r requirements.txt
CMD ["python3", "train.py"]
