# Python 3.9 base image kullan
FROM python:3.9-slim

# Sistem paketlerini güncelle ve gerekli paketleri kur
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Çalışma dizinini belirle
WORKDIR /app

# Python bağımlılıklarını kopyala ve kur
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Tüm uygulama kodlarını kopyala
COPY . .

# Entrypoint script'i direkt oluştur
RUN echo '#!/bin/sh' > /app/docker-entrypoint.sh && \
    echo 'set -e' >> /app/docker-entrypoint.sh && \
    echo 'echo "[entrypoint] Hostta /opt/ddip-entegrasyon klasoru olusturuluyor..."' >> /app/docker-entrypoint.sh && \
    echo 'mkdir -p /opt/ddip-entegrasyon' >> /app/docker-entrypoint.sh && \
    echo 'echo "[entrypoint] config.json kopyalaniyor..."' >> /app/docker-entrypoint.sh && \
    echo 'cp /app/config.json /opt/ddip-entegrasyon/config.json' >> /app/docker-entrypoint.sh && \
    echo 'echo "[entrypoint] Kurulum tamamlandi!"' >> /app/docker-entrypoint.sh && \
    echo 'exec "$@"' >> /app/docker-entrypoint.sh && \
    chmod +x /app/docker-entrypoint.sh

# Port 5000'i expose et
EXPOSE 5000

# Entrypoint ve varsayılan komut
ENTRYPOINT ["/bin/sh", "/app/docker-entrypoint.sh"]
CMD ["python", "web_app/app.py"]