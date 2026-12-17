FROM python:3.11-slim
WORKDIR /app
RUN pip install flask
COPY listener.py .
CMD ["python", "listener.py"]
EXPOSE 9001