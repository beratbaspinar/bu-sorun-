# Omni Platform - Docker Kurulumu

Bu proje Docker ile containerize edilmiştir.

## Gereksinimler

- Docker
- Docker Compose

## Kurulum ve Çalıştırma

### 1. Docker Kurulumu (Ubuntu)
```bash
# Docker kurulumu
sudo apt update
sudo apt install docker.io docker-compose

# Docker servisini başlat
sudo systemctl start docker
sudo systemctl enable docker

# Kullanıcıyı docker grubuna ekle (sudo kullanmadan çalıştırmak için)
sudo usermod -aG docker $USER
# Bilgisayarı yeniden başlat veya yeni terminal aç
```

### 2. Projeyi Çalıştırma
```bash
# Proje dizinine git
cd /path/to/omni-platform

# Docker image'ını build et ve çalıştır
docker-compose up --build

# Arka planda çalıştırmak için
docker-compose up -d --build
```

### 3. Uygulamaya Erişim
- Web uygulaması: http://localhost:5000
- Tarayıcınızda bu adresi açın

### 4. Durdurma
```bash
# Uygulamayı durdur
docker-compose down

# Image'ları da silmek için
docker-compose down --rmi all
```

## Manuel Docker Komutları

### Sadece Docker ile:
```bash
# Image build et
docker build -t omni-platform .

# Container çalıştır
docker run -p 5000:5000 omni-platform
```

## Sorun Giderme

- Port 5000 kullanımdaysa: `docker-compose.yml` dosyasında port numarasını değiştirin
- Permission hatası: `sudo` ile çalıştırın veya kullanıcıyı docker grubuna ekleyin
- Build hatası: `docker system prune` ile eski image'ları temizleyin

## Geliştirme

Kod değişikliklerini yaparken:
- `docker-compose up` ile çalıştırın
- Kod değişikliklerini yapın
- Tarayıcıda sayfayı yenileyin (Flask debug mode aktif)
