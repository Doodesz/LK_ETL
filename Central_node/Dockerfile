# Ini isi file Dockerfile

# 1. Mulai dari 'template' Python yang ringan
FROM python:3.9-slim

# 2. Bikin folder 'app' di dalem container
WORKDIR /app

# 3. Copy file daftar belanjaan dulu
COPY requirements.txt .

# 4. Install semua yang ada di daftar belanjaan
RUN pip install -r requirements.txt

# 5. Copy file kode server kita ke dalem container
COPY app.py .

# 6. Bilang ke Docker kalau container ini bakal 'buka' port 8080
EXPOSE 8080

# 7. Perintah buat ngejalanin servernya pas container nyala
CMD ["flask", "run", "--host=0.0.0.0", "--port=8080"]

ENV PYTHONUNBUFFERED 1
