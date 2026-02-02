#!/usr/bin/env python3
"""
Konya Teknik Üniversitesi OBS Ders Kontenjan Takip Scripti
Belirtilen derslerin kontenjanını kontrol eder ve yer açıldığında bildirim verir.
"""

import time
import os
import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime


IZLENECEK_DERSLER = {
    "1220864": "Bilgisayar ve Ağ Güvenliği",
    "1220870": "Bulanık Mantığın Temelleri",
    "1220875": "Bilgi Güvenliği"
}

OBS_URL = "https://obsogrenci.ktun.edu.tr/DersKaydi/Kayit"
LOGIN_URL = "https://obsogrenci.ktun.edu.tr"

KONTROL_ARALIGI = 13



def sesli_uyari():
    """Sistem sesi çalar"""
    if platform.system() == "Darwin":  
        os.system('afplay /System/Library/Sounds/Glass.aiff')
        os.system('say "Ders kontenjani acildi!"')
    elif platform.system() == "Windows":
        import winsound
        winsound.Beep(1000, 1000)
    else:  
        os.system('paplay /usr/share/sounds/freedesktop/stereo/complete.oga 2>/dev/null || echo -e "\a"')

def masaustu_bildirimi(baslik, mesaj):
    """Masaüstü bildirimi gönderir"""
    if platform.system() == "Darwin":  # macOS
        os.system(f'''osascript -e 'display notification "{mesaj}" with title "{baslik}" sound name "Glass"' ''')
    elif platform.system() == "Windows":
        try:
            from win10toast import ToastNotifier
            toaster = ToastNotifier()
            toaster.show_toast(baslik, mesaj, duration=10)
        except ImportError:
            print(f"[BİLDİRİM] {baslik}: {mesaj}")
    else:  # Linux
        os.system(f'notify-send "{baslik}" "{mesaj}"')

def bildirim_gonder(ders_kodu, ders_adi):
    """Yer açıldığında tüm bildirimleri gönderir"""
    print("\n" + "="*60)
    print(f"🎉 KONTENJAN AÇILDI! 🎉")
    print(f"Ders: {ders_adi} ({ders_kodu})")
    print(f"Zaman: {datetime.now().strftime('%H:%M:%S')}")
    print("="*60 + "\n")
    
    sesli_uyari()
    masaustu_bildirimi(
        "🎓 Ders Kontenjanı Açıldı!",
        f"{ders_adi} dersi için yer açıldı!"
    )


def tarayici_baslat():
    """Chrome tarayıcısını başlatır"""
    print("🌐 Chrome tarayıcısı başlatılıyor...")
    
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def giris_yap(driver):
    """Kullanıcının manuel giriş yapmasını bekler"""
    print("\n" + "="*60)
    print("📝 OBS GİRİŞ SAYFASI AÇILIYOR")
    print("="*60)
    
    driver.get(LOGIN_URL)
    
    print("\n⚠️  LÜTFEN TARAYICIDA OBS GİRİŞİ YAPIN!")
    print("   1. Öğrenci numaranızı girin")
    print("   2. Şifrenizi girin")
    print("   3. Captcha'yı çözün (varsa)")
    print("   4. Giriş yapın")
    print("\n📌 Giriş yaptıktan sonra bu pencereye dönün...")
    
    input("\n✅ Giriş yaptıktan sonra ENTER'a basın: ")
    
    print("✓ Giriş tamamlandı, ders kayıt sayfasına gidiliyor...")
    time.sleep(2)

def ders_kaydi_sayfasina_git(driver):
    """Ders kaydı sayfasına gider"""
    print("📚 Ders kaydı sayfasına gidiliyor...")
    driver.get(OBS_URL)
    time.sleep(3)

def dersleri_kontrol_et(driver):
    """Sayfadaki dersleri kontrol eder ve kontenjan durumunu döndürür"""
    acilan_dersler = []
    
    try:
        # Sayfayı yenile
        driver.refresh()
        time.sleep(3)
        
        # Tablo satırlarını bul
        rows = driver.find_elements(By.XPATH, "//table//tr")
        
        for row in rows:
            try:
                # Ders kodunu bul
                cells = row.find_elements(By.TAG_NAME, "td")
                if len(cells) < 3:
                    continue
                
                ders_kodu = cells[1].text.strip() if len(cells) > 1 else ""
                
                # İzlediğimiz derslerden biri mi?
                if ders_kodu in IZLENECEK_DERSLER:
                    # "Kota Doldu" etiketi var mı kontrol et
                    row_html = row.get_attribute('innerHTML')
                    
                    if "Kota Doldu" not in row_html:
                        # Kota dolmadı, yer var! + butonunu bul
                        try:
                            # + butonu genelde ilk hücrede veya span/button içinde
                            add_button = row.find_element(By.XPATH, ".//button[contains(@class, 'btn-success')] | .//span[contains(@class, 'btn-success')] | .//td[1]//button | .//td[1]//span[contains(@class, 'glyphicon-plus')] | .//i[contains(@class, 'fa-plus')]/parent::* | .//*[contains(@onclick, 'Ekle')]")
                        except:
                            add_button = None
                        
                        acilan_dersler.append({
                            "kod": ders_kodu,
                            "ad": IZLENECEK_DERSLER[ders_kodu],
                            "row": row,
                            "button": add_button
                        })
                        print(f"  ✅ {IZLENECEK_DERSLER[ders_kodu]} ({ders_kodu}) - YER VAR!")
                    else:
                        print(f"  ❌ {IZLENECEK_DERSLER[ders_kodu]} ({ders_kodu}) - Kota Doldu")
                        
            except Exception as e:
                continue
                
    except Exception as e:
        print(f"⚠️ Kontrol sırasında hata: {e}")
    
    return acilan_dersler

def ders_sec(driver, ders):
    """Dersi seçmek için + butonuna tıklar"""
    try:
        if ders.get("button"):
            print(f"   🖱️ '{ders['ad']}' için + butonuna tıklanıyor...")
            ders["button"].click()
            time.sleep(1)
            print(f"   ✓ Butona tıklandı!")
            return True
        else:
            # Buton bulunamadıysa satırın ilk hücresindeki tıklanabilir elemanı dene
            try:
                first_cell = ders["row"].find_element(By.TAG_NAME, "td")
                clickable = first_cell.find_element(By.XPATH, ".//*[self::button or self::span or self::a]")
                clickable.click()
                time.sleep(1)
                print(f"   ✓ İlk hücredeki elemana tıklandı!")
                return True
            except:
                print(f"   ⚠️ + butonu bulunamadı, manuel tıklayın!")
                return False
    except Exception as e:
        print(f"   ⚠️ Tıklama hatası: {e}")
        return False

def ana_dongu(driver):
    """Ana kontrol döngüsü"""
    print("\n" + "="*60)
    print("🔄 DERS KONTENJANI TAKİBİ BAŞLADI")
    print("="*60)
    print(f"\n📌 İzlenen dersler:")
    for kod, ad in IZLENECEK_DERSLER.items():
        print(f"   • {ad} ({kod})")
    print(f"\n⏱️  Kontrol aralığı: {KONTROL_ARALIGI} saniye")
    print("🛑 Durdurmak için Ctrl+C basın\n")
    
    kontrol_sayisi = 0
    
    try:
        while True:
            kontrol_sayisi += 1
            saat = datetime.now().strftime('%H:%M:%S')
            print(f"\n[{saat}] Kontrol #{kontrol_sayisi} yapılıyor...")
            
            acilan_dersler = dersleri_kontrol_et(driver)
            
            if acilan_dersler:
                for ders in acilan_dersler:
                    bildirim_gonder(ders["kod"], ders["ad"])
                    
                    # Otomatik olarak + butonuna tıkla
                    ders_sec(driver, ders)
                
                print("\n" + "🎯"*20)
                print("🎯 YER AÇILDI! BUTONA TIKLANDI! 🎯")
                print("🎯"*20)
                print("\n👆 Tarayıcıyı kontrol edin - ders seçilmiş olmalı!")
                print("   Eğer seçilmediyse manuel olarak seçin.")
                
                # Her ders için e/h sor
                for ders in acilan_dersler:
                    while True:
                        cevap = input(f"\n❓ '{ders['ad']}' dersini aldınız mı? (e/h): ").lower().strip()
                        if cevap in ['e', 'evet', 'y', 'yes']:
                            if ders["kod"] in IZLENECEK_DERSLER:
                                del IZLENECEK_DERSLER[ders["kod"]]
                                print(f"   ✓ {ders['ad']} listeden çıkarıldı.")
                            break
                        elif cevap in ['h', 'hayır', 'n', 'no']:
                            print(f"   ⟳ {ders['ad']} listede kaldı, takibe devam edilecek.")
                            break
                        else:
                            print("   ⚠️ Lütfen 'e' veya 'h' yazın.")
                
                if not IZLENECEK_DERSLER:
                    print("\n🎉 Tüm dersler alındı! Program sonlanıyor...")
                    break
                else:
                    print(f"\n📌 Kalan dersler: {list(IZLENECEK_DERSLER.values())}")
                    print("   Takibe devam ediliyor...")
            
            print(f"⏳ Sonraki kontrol {KONTROL_ARALIGI} saniye sonra...")
            time.sleep(KONTROL_ARALIGI)
            
    except KeyboardInterrupt:
        print("\n\n👋 Program sonlandırılıyor...")

def main():
    """Ana fonksiyon"""
    print("\n" + "="*60)
    print("🎓 KTÜN OBS DERS KONTENJANI TAKİP SİSTEMİ")
    print("="*60)
    print("\nBu script belirtilen derslerin kontenjanını takip eder")
    print("ve yer açıldığında size bildirim gönderir.\n")
    
    driver = None
    
    try:
        # Tarayıcıyı başlat
        driver = tarayici_baslat()
        
        # Kullanıcının giriş yapmasını bekle
        giris_yap(driver)
        
        # Ders kaydı sayfasına git
        ders_kaydi_sayfasina_git(driver)
        
        # Ana döngüyü başlat
        ana_dongu(driver)
        
    except Exception as e:
        print(f"\n❌ Hata oluştu: {e}")
        
    finally:
        if driver:
            print("\n🔒 Tarayıcı kapatılıyor...")
            driver.quit()
        print("✅ Program sonlandı.")

if __name__ == "__main__":
    main()
