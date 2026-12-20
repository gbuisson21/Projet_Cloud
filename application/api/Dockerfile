FROM python:3.13-slim
WORKDIR /api

COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY app.py ./
CMD ["python3", "app.py"]
EXPOSE 5001
