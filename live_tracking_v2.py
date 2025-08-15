#!/usr/bin/env python3
"""
OMNI Agent Live Tracking v2
===========================

Basit kişi takip sistemi - OMNI Agent API'sinden veri çeker
ve harita üzerinde gösterir.
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Circle
import requests
import json
import time
import threading
from datetime import datetime
from typing import Dict, Any, Tuple

class SimpleTracker:
    """ Basit takip sistemi """
    
    def __init__(self):
        # OMNI Agent ayarları
        self.omni_url = "http://localhost:8080"
        self.api_endpoint = "/multistream_bodies"
        self.camera_uuid = "e41f6208-180b-4341-87f3-d39d8374b8c6"
        
        # Harita ayarları
        self.map_image_path = "map.png"
        self.map_image = None
        self.load_map()
        
        # Takip verileri
        self.tracked_objects = {}
        self.movement_paths = {}  # Hareket yolları
        self.coordinate_history = {}  # Koordinat geçmişi
        self.last_positions = {}  # Son pozisyonlar (değişim kontrolü için)
        self.is_running = False
        
        # Matplotlib ayarları
        self.fig, self.ax = None, None
        self.animation = None
        
    def load_map(self):
        """ Harita görüntüsünü yükle """
        try:
            self.map_image = cv2.imread(self.map_image_path)
            if self.map_image is None:
                print(f"❌ Harita dosyası bulunamadı: {self.map_image_path}")
                self.create_default_map()
            else:
                self.map_image = cv2.cvtColor(self.map_image, cv2.COLOR_BGR2RGB)
                print(f"✅ Harita yüklendi: {self.map_image_path}")
                print(f"📏 Harita boyutu: {self.map_image.shape}")
        except Exception as e:
            print(f"❌ Harita yükleme hatası: {e}")
            self.create_default_map()
    
    def create_default_map(self):
        """ Varsayılan harita oluştur """
        self.map_image = np.ones((400, 600, 3), dtype=np.uint8) * 200
        print("📝 Varsayılan harita oluşturuldu")
    
    def fetch_omni_data(self) -> Dict[str, Any]:
        """ OMNI Agent'dan veri çek """
        try:
            url = f"{self.omni_url}{self.api_endpoint}"
            print(f"🔍 OMNI Agent'a istek: {url}")
            
            response = requests.get(url, timeout=5)
            print(f"📡 Yanıt kodu: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Veri alındı! Boyut: {len(str(data))} karakter")
                return data
            else:
                print(f"❌ API hatası: {response.status_code}")
                return {}
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Bağlantı hatası: {e}")
            return {}
        except Exception as e:
            print(f"❌ Genel hata: {e}")
            return {}
    
    def process_omni_data(self, data: Dict[str, Any]):
        """ OMNI Agent verisini işle """
        try:
            print("🔍 Veri işleniyor...")
            
            # API yapısını kontrol et
            if 'views' not in data:
                print("⚠️ 'views' anahtarı yok")
                return
            
            views = data['views']
            if 'top_view' not in views:
                print("⚠️ 'top_view' anahtarı yok")
                return
            
            top_view = views['top_view']
            if 'objects' not in top_view:
                print("⚠️ 'objects' anahtarı yok")
                print("💡 Hiç kişi algılanmadı veya Map Tracking kapalı!")
                return
            
            objects = top_view['objects']
            print(f"📊 {len(objects)} kişi algılandı!")
            
            # Debug: İlk objenin yapısını göster
            if objects:
                print(f"🔍 İlk obje yapısı: {objects[0]}")
            
            # Mevcut takip verilerini temizle
            self.tracked_objects.clear()
            
            # Her objeyi işle
            for obj in objects:
                obj_id = obj.get('id', 0)
                bbox = obj.get('bbox', [])
                confidence = obj.get('score', 0.0)
                
                print(f"🔍 Obje {obj_id}: bbox={bbox}, confidence={confidence}")
                
                # Bbox veri yapısını kontrol et
                if bbox:
                    print(f"🔍 Bbox tipi: {type(bbox)}")
                    print(f"🔍 Bbox içeriği: {bbox}")
                    
                    # Farklı bbox formatlarını kontrol et
                    map_x, map_y = None, None
                    
                    if isinstance(bbox, list):
                        if len(bbox) >= 2:
                            if isinstance(bbox[0], list):
                                # Format: [[x, y]]
                                map_x, map_y = bbox[0][0], bbox[0][1]
                            else:
                                # Format: [x, y, x, y] veya [x, y]
                                map_x, map_y = bbox[0], bbox[1]
                    elif isinstance(bbox, dict):
                        # Format: {"x": x, "y": y}
                        map_x = bbox.get('x')
                        map_y = bbox.get('y')
                    
                    if map_x is not None and map_y is not None:
                        print(f"✅ Koordinatlar çıkarıldı: ({map_x}, {map_y})")
                        
                        # Koordinatları normalize et (0-1 arasına)
                        def normalize_coordinate(coord):
                            if abs(coord) > 10:
                                normalized = (coord + 10) / 20
                                return max(0.0, min(1.0, normalized))
                            elif coord < 0:
                                # Negatif koordinatları pozitife çevir ve normalize et
                                return max(0.0, min(1.0, abs(coord) / 10))  # 0-10 arasına normalize et
                            else:
                                return max(0.0, min(1.0, coord))
                        
                        normalized_x = normalize_coordinate(map_x)
                        normalized_y = normalize_coordinate(map_y)
                        
                        print(f"🔄 Normalize edilmiş: ({normalized_x:.3f}, {normalized_y:.3f})")
                        
                        # HARİTA SINIRLARI KONTROLÜ - Sahte kişileri filtrele
                        if normalized_x == 0.0 and normalized_y == 1.0:
                            print(f"❌ ID {obj_id}: Sahte kişi tespit edildi - Harita dışında!")
                            continue
                        
                        if normalized_x < 0.0 or normalized_x > 1.0 or normalized_y < 0.0 or normalized_y > 1.0:
                            print(f"❌ ID {obj_id}: Geçersiz koordinat - Harita dışında!")
                            continue
                        
                        # Pozisyon değişimini kontrol et (normalize edilmiş koordinatlarla)
                        if obj_id not in self.movement_paths:
                            self.movement_paths[obj_id] = []
                        
                        # Son pozisyonu al
                        last_pos = None
                        if self.movement_paths[obj_id]:
                            last_pos = self.movement_paths[obj_id][-1]
                        
                        # Pozisyon değişimi kontrolü (threshold: 0.01)
                        position_changed = True
                        if last_pos:
                            distance = ((normalized_x - last_pos[0])**2 + (normalized_y - last_pos[1])**2)**0.5
                            position_changed = distance > 0.01
                        
                        if position_changed:
                            # Yeni pozisyonu ekle
                            self.movement_paths[obj_id].append((normalized_x, normalized_y))
                            
                            # Hareket geçmişini sınırla (son 100 nokta)
                            if len(self.movement_paths[obj_id]) > 100:
                                self.movement_paths[obj_id] = self.movement_paths[obj_id][-100:]
                            
                            print(f"📍 Yeni pozisyon: ({normalized_x:.3f}, {normalized_y:.3f})")
                        
                        # Son pozisyonu güncelle (normalize edilmiş)
                        self.tracked_objects[obj_id] = {
                            'position': (normalized_x, normalized_y),
                            'confidence': confidence,
                            'raw_position': (map_x, map_y)
                        }
                        
                        # Koordinat geçmişini güncelle
                        if obj_id not in self.coordinate_history:
                            self.coordinate_history[obj_id] = []
                        
                        self.coordinate_history[obj_id].append({
                            'x': normalized_x,
                            'y': normalized_y,
                            'raw_x': map_x,
                            'raw_y': map_y,
                            'timestamp': datetime.now(),
                            'confidence': confidence
                        })
                        
                        # Geçmişi sınırla (son 50 kayıt)
                        if len(self.coordinate_history[obj_id]) > 50:
                            self.coordinate_history[obj_id] = self.coordinate_history[obj_id][-50:]
                        
                        print(f"👤 ID {obj_id}: ({normalized_x:.3f}, {normalized_y:.3f}) - Güven: {confidence:.2f}")
                        
                        # Sadece son koordinatı göster
                        if self.coordinate_history[obj_id]:
                            last_coord = self.coordinate_history[obj_id][-1]
                            print(f"📈 Son koordinat: ({last_coord['x']:.3f}, {last_coord['y']:.3f}) - {last_coord['timestamp'].strftime('%H:%M:%S')}")
                            print(f"📊 Ham koordinat: ({last_coord['raw_x']:.3f}, {last_coord['raw_y']:.3f})")
                else:
                    print(f"❌ Bbox boş veya geçersiz: {bbox}")
            
        except Exception as e:
            print(f"❌ Veri işleme hatası: {e}")
            import traceback
            traceback.print_exc()
    
    def save_coordinates_to_file(self, filename: str = "coordinates.txt"):
        """ Koordinat verilerini dosyaya kaydet """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("OMNI Agent Koordinat Verileri\n")
                f.write("=" * 40 + "\n")
                f.write(f"Kayıt Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                for obj_id, history in self.coordinate_history.items():
                    f.write(f"Kişi ID: {obj_id}\n")
                    f.write("-" * 20 + "\n")
                    for coord in history:
                        f.write(f"X: {coord['x']:.6f}, Y: {coord['y']:.6f}, "
                               f"Güven: {coord['confidence']:.3f}, "
                               f"Zaman: {coord['timestamp'].strftime('%H:%M:%S')}\n")
                    f.write("\n")
            
            print(f"✅ Koordinatlar kaydedildi: {filename}")
            
        except Exception as e:
            print(f"❌ Koordinat kaydetme hatası: {e}")
    
    def get_current_coordinates(self) -> Dict[str, Dict[str, float]]:
        """ Mevcut koordinatları döndür """
        coordinates = {}
        for obj_id, obj_data in self.tracked_objects.items():
            pos = obj_data['position']
            coordinates[obj_id] = {
                'x': pos[0],
                'y': pos[1],
                'confidence': obj_data['confidence'],
                'timestamp': obj_data['last_update'].strftime('%H:%M:%S')
            }
        return coordinates
    
    def start_api_worker(self):
        """ API worker thread'ini başlat """
        def api_worker():
            print("🔄 API worker başlatıldı!")
            while self.is_running:
                data = self.fetch_omni_data()
                if data:
                    self.process_omni_data(data)
                time.sleep(1)  # 1 saniye bekle
        
        api_thread = threading.Thread(target=api_worker, daemon=True)
        api_thread.start()
    
    def draw_map(self):
        """ Haritayı çiz """
        try:
            if self.map_image is None:
                return
            
            # Haritayı göster
            self.ax.clear()
            self.ax.imshow(self.map_image)
            self.ax.set_title("🗺️ OMNI Agent Canlı Takip", fontsize=14, fontweight='bold')
            
            # Hareket geçmişini çiz (yeşil noktalar)
            for obj_id, path in self.movement_paths.items():
                if len(path) > 0:
                    # Önceki noktaları küçük yeşil dairelerle göster
                    for i, (x, y) in enumerate(path[:-1]):  # Son nokta hariç
                        # Harita sınırları kontrolü
                        if 0.0 <= x <= 1.0 and 0.0 <= y <= 1.0:
                            point_circle = Circle((x * self.map_image.shape[1], y * self.map_image.shape[0]), 6, color='green', alpha=0.5)
                            self.ax.add_patch(point_circle)
            
            # Aktif kişileri çiz (mavi daireler) - Sadece harita içindekiler
            valid_objects = {}
            for obj_id, obj_data in self.tracked_objects.items():
                pos = obj_data['position']
                confidence = obj_data['confidence']
                
                # Harita sınırları kontrolü
                if 0.0 <= pos[0] <= 1.0 and 0.0 <= pos[1] <= 1.0:
                    valid_objects[obj_id] = obj_data
                    
                    # Kişi ikonu (mavi daire) - sadece aktif takip edilen kişiler
                    person_circle = Circle(
                        (pos[0] * self.map_image.shape[1], pos[1] * self.map_image.shape[0]), 
                        20, color='blue', alpha=0.8
                    )
                    self.ax.add_patch(person_circle)
                    
                    # Kişi bilgisi
                    self.ax.text(
                        pos[0] * self.map_image.shape[1], 
                        pos[1] * self.map_image.shape[0] - 30, 
                        f"ID: {obj_id}\nGüven: {confidence:.2f}", 
                        ha='center', va='top', fontsize=9, 
                        bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8)
                    )
            
            # Durum bilgisi - Sadece geçerli kişileri say
            status_text = f"📊 Takip edilen: {len(valid_objects)} kişi"
            if len(valid_objects) == 0:
                status_text += " (Bekleniyor...)"
            
            self.ax.text(0.02, 0.98, status_text, transform=self.ax.transAxes, 
                        fontsize=12, verticalalignment='top',
                        bbox=dict(boxstyle="round,pad=0.5", facecolor='yellow', alpha=0.8))
            
            # Renk açıklaması
            legend_text = "🎨 Renk Açıklaması:\n🔵 Mavi: Aktif kişi\n🟢 Yeşil: Geçmiş noktalar"
            
            self.ax.text(0.02, 0.85, legend_text, transform=self.ax.transAxes, 
                        fontsize=10, verticalalignment='top',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgray', alpha=0.8))
            
            # Koordinat bilgisi - Sadece geçerli kişiler
            if valid_objects:
                coord_text = "📍 Koordinatlar:"
                y_offset = 0.70
                for obj_id, obj_data in valid_objects.items():
                    pos = obj_data['position']
                    coord_text += f"\n{obj_id}: ({pos[0]:.3f}, {pos[1]:.3f})"
                    y_offset -= 0.04
                
                self.ax.text(0.02, y_offset, coord_text, transform=self.ax.transAxes, 
                            fontsize=10, verticalalignment='top',
                            bbox=dict(boxstyle="round,pad=0.3", facecolor='lightblue', alpha=0.8))
            
            self.ax.set_xlim(0, self.map_image.shape[1])
            self.ax.set_ylim(self.map_image.shape[0], 0)
            self.ax.axis('off')
            plt.tight_layout()
            
        except Exception as e:
            print(f"❌ Harita çizme hatası: {e}")
    
    def update_animation(self, frame):
        """ Animasyon güncelleme """
        try:
            # Haritayı çiz
            self.draw_map()
            
            # Terminal çıktısı - Sadece geçerli kişileri göster
            valid_objects = {obj_id: obj_data for obj_id, obj_data in self.tracked_objects.items() 
                           if 0.0 <= obj_data['position'][0] <= 1.0 and 0.0 <= obj_data['position'][1] <= 1.0}
            
            if valid_objects:
                print(f"📊 {len(valid_objects)} kişi takip ediliyor")
                for obj_id, obj_data in valid_objects.items():
                    pos = obj_data['position']
                    print(f"   {obj_id}: ({pos[0]:.3f}, {pos[1]:.3f}) - Güven: {obj_data['confidence']:.2f}")
                    
                    # Sadece son koordinat bilgisi
                    if obj_id in self.coordinate_history and self.coordinate_history[obj_id]:
                        last_coord = self.coordinate_history[obj_id][-1]
                        print(f"      📈 Son koordinat: ({last_coord['x']:.3f}, {last_coord['y']:.3f}) - {last_coord['timestamp'].strftime('%H:%M:%S')}")
            else:
                print("📊 Kişi bekleniyor...")
            
        except Exception as e:
            print(f"❌ Animasyon güncelleme hatası: {e}")
        
        return self.ax,
    
    def start_tracking(self):
        """ Takip sistemini başlat """
        print("🚀 OMNI Agent Canlı Takip Başlatılıyor...")
        print(f"🌐 OMNI Agent URL: {self.omni_url}")
        print(f"📡 API Endpoint: {self.api_endpoint}")
        print(f"📹 Kamera UUID: {self.camera_uuid}")
        print(f"🗺️ Harita: {self.map_image_path}")
        
        # Matplotlib figure oluştur
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        
        try:
            # API worker'ı başlat
            self.is_running = True
            self.start_api_worker()
            
            # Animasyonu başlat
            self.animation = animation.FuncAnimation(
                self.fig, self.update_animation, 
                interval=1000,  # 1 saniye
                blit=False,
                cache_frame_data=False
            )
            
            plt.ion()
            plt.show(block=True)
            
        except KeyboardInterrupt:
            print("\n⏹️ Takip sistemi durduruldu.")
        except Exception as e:
            print(f"❌ Takip sistemi hatası: {e}")
        finally:
            self.is_running = False

def main():
    """ Ana fonksiyon """
    print("=" * 50)
    print("OMNI Agent Canlı Takip Sistemi v2")
    print("=" * 50)
    
    tracker = SimpleTracker()
    tracker.start_tracking()

if __name__ == "__main__":
    main()