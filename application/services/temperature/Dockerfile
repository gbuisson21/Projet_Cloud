FROM python:3.13-slim
WORKDIR /services/humidity

COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY main.py data.py ./
CMD ["python3", "-u", "main.py"]