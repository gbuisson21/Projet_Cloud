FROM python:3.13-slim
WORKDIR /triage

COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY main.py ./

CMD ["python3", "-u", "main.py"] 