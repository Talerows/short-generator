
FROM python:3.11-slim

RUN apt update && apt install -y nano imagemagick ffmpeg

WORKDIR /app

RUN mkdir -p /app/script
COPY ./script/ ./script/

RUN mkdir -p /app/shared_data

RUN pip install --no-cache-dir moviepy==2.2.1 pillow==10.4.0 requests fastapi uvicorn edge_tts

# COPY ./main.py .

EXPOSE 8000

CMD ["uvicorn", "script.main:app", "--host", "0.0.0.0", "--port", "8000"]

# docker run -it --rm -p 8000:8000 --name api -v ./script:/app/script -v ./shared_data:/app/shared_data fastapi uvicorn script.main:app --host 0.0.0.0 --reload