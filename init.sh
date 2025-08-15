#!/bin/bash

echo "🚀 DDIP Entegrasyon otomatik kurulumu başlıyor..."
echo "=================================================="

# Klasör zaten Dockerfile'da oluşturuldu, sadece kontrol et
echo "📁 /opt/ddıp-entegrasyon klasörü kontrol ediliyor..."
if [ ! -d "/opt/ddıp-entegrasyon" ]; then
    sudo mkdir -p /opt/ddıp-entegrasyon
fi

# Config dosyası zaten Dockerfile'da kopyalandı, sadece kontrol et
echo "⚙️  Config dosyası kontrol ediliyor..."
if [ ! -f "/opt/ddıp-entegrasyon/config.json" ]; then
    echo "⚠️  Config dosyası bulunamadı, kopyalanıyor..."
    cp /app/config.json /opt/ddıp-entegrasyon/config.json
fi

# Dosya izinlerini ayarla
echo "🔐 Dosya izinleri ayarlanıyor..."
sudo chown -R $USER:$USER /opt/ddıp-entegrasyon
sudo chmod 755 /opt/ddıp-entegrasyon
sudo chmod 644 /opt/ddıp-entegrasyon/config.json

echo ""
echo "✅ Kurulum tamamlandı!"
echo "=================================================="
echo "📁 Config klasörü: /opt/ddıp-entegrasyon/"
echo "⚙️  Config dosyası: /opt/ddıp-entegrasyon/config.json"
echo ""
echo "🔧 Config'i düzenlemek için:"
echo "   sudo nano /opt/ddıp-entegrasyon/config.json"
echo ""
echo "🚀 Uygulamayı çalıştırmak için:"
echo "   docker run -v /opt/ddıp-entegrasyon:/opt/ddıp-entegrasyon -p 5000:5000 dockerpapil/omni-platform:latest"
echo ""
echo "💡 Önemli: URL'leri kendi bilgisayarınıza göre düzenleyin!"
echo "   Örnek: 'localhost' yerine kendi IP adresinizi yazın"
echo ""
