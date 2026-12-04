# Sensör Analiz – Hafta 3 Tekrar Uygulaması

İlk 2 haftanın (Python giriş, NumPy, Pandas) tekrarı olarak yazılmış küçük bir uygulama. Araç sensör verisinden (hız, engel mesafesi) ortalama hızı, en yakın engeli ve tehlikeli anları bulur. Fonksiyon ve class kullanımı içerir.

## Ne yapar?
- `data/sensor_data.csv` dosyasını **Pandas** ile okur (zaman, hız, engel mesafesi, sensör tipi).
- **NumPy** ile ortalama hız/mesafe, standart sapma ve **en yakın engeli** (`np.argmin`) bulur.
- Çarpışmaya kalan süreyi (TTC = mesafe / hız) hesaplayıp tehlikeli anları listeler.
- Sensör tipine göre (lidar / radar / kamera) özet çıkarır.

Kodda fonksiyon (`kmh_to_ms`, `carpisma_suresi`) ve class (`SensorAnalizci`) kullanılmıştır.

## Çalıştırma
```bash
pip install -r requirements.txt
python3 sensor_analiz.py                    # varsayılan CSV
python3 sensor_analiz.py baska_dosya.csv    # kendi CSV'n
```

## CSV formatı
| zaman_s | hiz_kmh | engel_mesafe_m | sensor |
|---|---|---|---|
| 0.0 | 29.5 | 22.0 | kamera |

`sensor` sütunu isteğe bağlıdır.

## Örnek çıktı
```
Ortalama hız   : 28.66 km/s
Ort. mesafe    : 21.83 m
En yakın engel : 18.5. saniye, 3.4 m
Kritik an      : 9 adet
```
