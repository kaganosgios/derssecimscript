# 🎓 KTÜN OBS Ders Kontenjan Takip Sistemi

Bu script, Konya Teknik Üniversitesi OBS sistemindeki derslerin kontenjanını otomatik olarak takip eder ve yer açıldığında size bildirim gönderir.

## 📋 İzlenen Dersler

| Ders Kodu | Ders Adı |
|-----------|----------|
| 1220864 | Bilgisayar ve Ağ Güvenliği |
| 1220870 | Bulanık Mantığın Temelleri |
| 1220875 | Bilgi Güvenliği |

## 🚀 Kurulum ve Çalıştırma

### 1. Gerekli paketleri kur

```bash
cd /Users/kagankaplan/Desktop/derssecimi
pip3 install -r requirements.txt
```

### 2. Scripti çalıştır

```bash
python3 ders_takip.py
```

### 3. OBS'ye giriş yap

Script Chrome tarayıcısını açacak. Açılan tarayıcıda:
1. Öğrenci numaranızı girin
2. Şifrenizi girin
3. Captcha'yı çözün (varsa)
4. Giriş yapın
5. Terminale dönün ve ENTER'a basın

## ⚙️ Ayarlar

`ders_takip.py` dosyasının başındaki ayarları değiştirebilirsiniz:

```python
# İzlenecek dersler
IZLENECEK_DERSLER = {
    "1220864": "Bilgisayar ve Ağ Güvenliği",
    "1220870": "Bulanık Mantığın Temelleri",
    "1220875": "Bilgi Güvenliği"
}

# Kontrol aralığı (saniye)
KONTROL_ARALIGI = 30
```

## 📱 Bildirimler

Yer açıldığında:
- 🔔 Sesli uyarı (macOS'ta "Ders kontenjanı açıldı!" der)
- 💬 Masaüstü bildirimi

## 🛑 Durdurmak İçin

`Ctrl + C` tuşlarına basın.

## ⚠️ Önemli Notlar

- Chrome tarayıcısı yüklü olmalıdır
- İnternet bağlantınız aktif olmalıdır
- Bilgisayar uyku moduna geçmemelidir
- OBS oturumu düşebilir, bu durumda scripti yeniden başlatın
