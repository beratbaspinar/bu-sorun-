#!/bin/bash

echo "🚀 DDIP Entegrasyon Hızlı Kurulum Script'i"
echo "============================================="

# Docker'ın yüklü olup olmadığını kontrol et
if ! command -v docker &> /dev/null; then
    echo "❌ Docker yüklü değil! Lütfen önce Docker'ı yükleyin."
    exit 1
fi

echo "✅ Docker bulundu"

# Image'ı indir
echo "📥 Docker image indiriliyor..."
docker pull dockerpapil/omni-platform:latest

# Image indirildiğinde otomatik olarak hazır!
echo "✅ Image indirildi! Klasör ve config otomatik hazırlandı."

# Kurulum başarılı mı kontrol et
if [ -f "/opt/ddıp-entegrasyon/config.json" ]; then
    echo ""
    echo "🎉 Kurulum başarıyla tamamlandı!"
    echo ""
    echo "📝 Şimdi config dosyasını düzenleyin:"
    echo "   sudo nano /opt/ddıp-entegrasyon/config.json"
    echo ""
    echo "🚀 Sonra uygulamayı çalıştırın:"
    echo "   docker run -d -v /opt/ddıp-entegrasyon:/opt/ddıp-entegrasyon -p 5000:5000 --name omni-app dockerpapil/omni-platform:latest"
    echo ""
    echo "🌐 Erişim: http://localhost:5000"
else
    echo "❌ Kurulum başarısız! Manuel kurulum yapın."
    echo "   KURULUM_TALIMATLARI.md dosyasını okuyun."
fi
