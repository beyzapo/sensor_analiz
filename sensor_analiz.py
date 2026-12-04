"""
Otonom Araç Sensör Verisi Analizi

Pandas ile CSV okur, NumPy ile hız/mesafe istatistikleri çıkarır,
en yakın engeli bulur ve tehlikeli anları (düşük TTC) raporlar.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

GUVENLI_MESAFE_M = 5.0   # bu mesafenin altı "kritik"
TTC_ESIK_S = 2.0         # çarpışmaya kalan süre (Time To Collision) eşiği


def kmh_to_ms(hiz_kmh):
    """km/s değerini m/s'ye çevirir (NumPy dizisi veya sayı kabul eder)."""
    return np.asarray(hiz_kmh, dtype=float) / 3.6


def carpisma_suresi(mesafe_m, hiz_kmh):
    """
    TTC = mesafe / hız. Araç duruyorsa (hız 0) sonsuz döner.
    Basitleştirme: engelin sabit durduğu varsayılır.
    """
    hiz_ms = kmh_to_ms(hiz_kmh)
    mesafe = np.asarray(mesafe_m, dtype=float)
    with np.errstate(divide="ignore"):
        return np.where(hiz_ms > 0, mesafe / hiz_ms, np.inf)


class SensorAnalizci:
    """Bir CSV dosyasındaki araç sensör kayıtlarını analiz eder."""

    GEREKLI_SUTUNLAR = {"zaman_s", "hiz_kmh", "engel_mesafe_m"}

    def __init__(self, csv_yolu):
        self.csv_yolu = Path(csv_yolu)
        self.df = self._oku()
        self.hiz = self.df["hiz_kmh"].to_numpy()
        self.mesafe = self.df["engel_mesafe_m"].to_numpy()

    def _oku(self):
        if not self.csv_yolu.exists():
            raise FileNotFoundError(f"Dosya bulunamadı: {self.csv_yolu}")
        df = pd.read_csv(self.csv_yolu)
        eksik = self.GEREKLI_SUTUNLAR - set(df.columns)
        if eksik:
            raise ValueError(f"CSV'de eksik sütun(lar): {eksik}")
        # Bozuk/boş satırları at
        return df.dropna(subset=list(self.GEREKLI_SUTUNLAR)).reset_index(drop=True)

    def ortalama_hiz(self):
        return float(np.mean(self.hiz))

    def ortalama_mesafe(self):
        return float(np.mean(self.mesafe))

    def en_yakin_engel(self):
        """En yakın engelin bulunduğu satırı döner."""
        idx = int(np.argmin(self.mesafe))
        return self.df.iloc[idx]

    def kritik_anlar(self):
        """Mesafe güvenli sınırın altında VEYA TTC eşiğin altında olan satırlar."""
        ttc = carpisma_suresi(self.mesafe, self.hiz)
        maske = (self.mesafe < GUVENLI_MESAFE_M) | (ttc < TTC_ESIK_S)
        sonuc = self.df.loc[maske].copy()
        sonuc["ttc_s"] = np.round(ttc[maske], 2)
        return sonuc

    def sensor_ozeti(self):
        """Sensör tipine göre ortalama mesafe (sensor sütunu varsa)."""
        if "sensor" not in self.df.columns:
            return None
        return (self.df.groupby("sensor")["engel_mesafe_m"]
                .agg(["count", "mean", "min"]).round(2))

    def rapor(self):
        print("=" * 50)
        print(" OTONOM ARAÇ SENSÖR ANALİZ RAPORU")
        print("=" * 50)
        print(f"Dosya          : {self.csv_yolu.name}")
        print(f"Kayıt sayısı   : {len(self.df)}")
        print(f"Ortalama hız   : {self.ortalama_hiz():.2f} km/s")
        print(f"Maksimum hız   : {np.max(self.hiz):.2f} km/s")
        print(f"Ort. mesafe    : {self.ortalama_mesafe():.2f} m")
        print(f"Mesafe std     : {np.std(self.mesafe):.2f} m")

        yakin = self.en_yakin_engel()
        print("\n--- En yakın engel ---")
        print(f"Zaman: {yakin['zaman_s']} s | Mesafe: {yakin['engel_mesafe_m']} m"
              f" | Hız: {yakin['hiz_kmh']} km/s")

        kritik = self.kritik_anlar()
        print(f"\n--- Kritik anlar ({len(kritik)} adet) ---")
        if kritik.empty:
            print("Kritik an yok.")
        else:
            print(kritik.to_string(index=False))

        ozet = self.sensor_ozeti()
        if ozet is not None:
            print("\n--- Sensöre göre özet ---")
            print(ozet.to_string())


if __name__ == "__main__":
    yol = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "data" / "sensor_data.csv"
    SensorAnalizci(yol).rapor()