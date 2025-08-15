#!/bin/sh

set -e

# Host'ta /opt/ddıp-entegrasyon klasörünü oluştur
echo "[entrypoint] Host'ta /opt/ddıp-entegrasyon klasörü oluşturuluyor..."
mkdir -p /opt/ddıp-entegrasyon

# Config dosyasını kopyala
echo "[entrypoint] config.json kopyalanıyor..."
cp /app/config.json /opt/ddıp-entegrasyon/config.json

# İzinleri ayarla
echo "[entrypoint] İzinler ayarlanıyor..."
chmod 755 /opt/ddıp-entegrasyon
chmod 644 /opt/ddıp-entegrasyon/config.json

echo "[entrypoint] Kurulum tamamlandı!"
echo "[entrypoint] Başlatılıyor: $@"

exec "$@"