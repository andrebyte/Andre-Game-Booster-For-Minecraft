import os
import sys
import shutil
import psutil
import json
import ctypes
import time
import subprocess
from pathlib import Path

# --- DİL SÖZLÜĞÜ (TR/EN) ---
SOZLUK = {
    "tr": {
        "welcome": "AndreBooster Optimizasyon Scriptine Hos Geldiniz",
        "select_lang": "Lutfen Dil Secin / Please Select Language:",
        "ram_detect": "Sisteminizde {ram:.1f} GB RAM tespit edildi.",
        "ram_plan": "Minecraft icin {ayrilan}GB RAM tahsis edilmesi planlanıyor.",
        "cleanup_start": "Gereksiz sistem dosyalari ve onbellek temizleniyor...",
        "java_cache": "Java uygulama onbellegi temizlendi.",
        "service_stop": "{id} ({isim}) servisi basariyla DURDURULDU.",
        "service_start": "{id} ({isim}) servisi basariyla BASLATILDI.",
        "service_status": "{id} durumu: {status}",
        "tlauncher_fix": "TLauncher RAM yapilandirmasi guncellendi.",
        "launcher_found": "Launcher tespit edildi: {name}",
        "launcher_not_found": "Launcher otomatik olarak bulunamadi. Lutfen oyunu manuel baslatin.",
        "bat_created": "'minecraft_hizli_baslat.bat' dosyasi basariyla olusturuldu.",
        "opti_done": "Sistem optimizasyonu basariyla tamamlandi, iyi oyunlar!",
        "keep_open": "Optimizasyonun devami icin bu pencereyi acik birakin.",
        "close_revert": "(Pencereyi kapattiginizda servisler otomatik olarak geri acilacaktir.)",
        "monitoring": "Surecler izleniyor. Minecraft basladiginda yuksek oncelik atanacaktir.",
        "priority_set": "{name} tespit edildi: Yuksek Oncelik Moduna alindi.",
        "admin_err": "Bu islem icin yonetici haklari gereklidir.",
        "admin_hint": "Lutfen uygulamayi 'Yonetici Olarak Calistir' secenegi ile baslatin.",
        "revert_done": "Sistem servisleri varsayilan ayarlara geri donduruldu."
    },
    "en": {
        "welcome": "Welcome to AndreBooster Optimization Script",
        "select_lang": "Please Select Language (1: TR / 2: EN):",
        "ram_detect": "Detected {ram:.1f} GB RAM in your system.",
        "ram_plan": "Planning to allocate {ayrilan}GB RAM for Minecraft.",
        "cleanup_start": "Cleaning unnecessary system files and cache...",
        "java_cache": "Java application cache cleared.",
        "service_stop": "Service {id} ({isim}) successfully STOPPED.",
        "service_start": "Service {id} ({isim}) successfully STARTED.",
        "service_status": "{id} status: {status}",
        "tlauncher_fix": "TLauncher RAM configuration updated.",
        "launcher_found": "Launcher detected: {name}",
        "launcher_not_found": "Launcher not found automatically. Please start the game manually.",
        "bat_created": "'minecraft_hizli_baslat.bat' file created successfully.",
        "opti_done": "System optimization completed successfully, have fun!",
        "keep_open": "Keep this window open for continuous optimization.",
        "close_revert": "(Services will be restored automatically when you close this window.)",
        "monitoring": "Monitoring processes. High priority will be set when Minecraft starts.",
        "priority_set": "{name} detected: Set to High Priority Mode.",
        "admin_err": "Administrator rights are required for this action.",
        "admin_hint": "Please run the application with 'Run as Administrator' option.",
        "revert_done": "System services restored to default settings."
    }
}

SECILI_DIL = "tr"

def L(key, **kwargs):
    """Sözlükten çeviriyi çeker."""
    text = SOZLUK[SECILI_DIL].get(key, key)
    return text.format(**kwargs)

# --- GÖRSEL ARAYÜZ ---
ASCII_ART = r"""
    ___                __              ____                      __               
   /   |  ____  ____ _/ /____  ____   / __ )____  ____  ________/ /____  _____    
  / /| | / __ \/ __ `/ ___/ / / / /  / __  / __ \/ __ \/ ___/ __  / _ \/ ___/    
 / ___ |/ / / / /_/ / /  / /_/ / /  / /_/ / /_/ / /_/ (__  ) /_/ /  __/ /        
/_/  |_/_/ /_/\__,_/_/   \__,_/_/  /____/\____/\____/____/\__,_/\___/_/         
                                                                                  
    >> Minecraft Gaming Mode & Optimization Script v1.2 <<
"""

def bilgi_yazdir(mesaj, tip="info"):
    prefix = "[+]" if tip == "info" else "[!]"
    if tip == "error": prefix = "[x]"
    print(f"{prefix} {mesaj}")

def admin_miyim():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def ram_yapilandir():
    toplam_ram = psutil.virtual_memory().total / (1024**3)
    bilgi_yazdir(L("ram_detect", ram=toplam_ram))
    
    if toplam_ram <= 8:
        ayrilan = 4
    elif toplam_ram <= 16:
        ayrilan = 8
    else:
        ayrilan = 12
        
    bilgi_yazdir(L("ram_plan", ayrilan=ayrilan))
    jvm_args = f"-Xmx{ayrilan}G -Xms{ayrilan}G -XX:+UnlockExperimentalVMOptions -XX:+UseG1GC -XX:G1NewSizePercent=20 -XX:G1ReservePercent=20 -XX:MaxGCPauseMillis=50 -XX:G1HeapRegionSize=32M"
    return ayrilan, jvm_args

def sistem_temizligi():
    yollar = [
        os.environ.get('TEMP'),
        os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Temp'),
        os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Prefetch'),
    ]
    
    bilgi_yazdir(L("cleanup_start"))
    
    for yol in yollar:
        if yol and os.path.exists(yol):
            for dosya in os.listdir(yol):
                dosya_yolu = os.path.join(yol, dosya)
                try:
                    if os.path.isfile(dosya_yolu) or os.path.islink(dosya_yolu):
                        os.unlink(dosya_yolu)
                    elif os.path.isdir(dosya_yolu):
                        shutil.rmtree(dosya_yolu)
                except:
                    continue
    
    java_cache = Path(os.environ.get('AppData', '')) / "LocalLow" / "Sun" / "Java" / "Deployment" / "cache"
    if java_cache.exists():
        try:
            shutil.rmtree(java_cache)
            bilgi_yazdir(L("java_cache"))
        except:
            pass

def servis_yonetimi(durdur=True):
    servisler = {
        "SysMain": "Superfetch",
        "DiagTrack": "Telemetry",
        "WSearch": "Windows Search"
    }
    
    aksiyon = "stop" if durdur else "start"
    hedef_durum = "stopped" if durdur else "running"
    
    for s_id, s_isim in servisler.items():
        try:
            subprocess.run(["sc", aksiyon, s_id], capture_output=True, check=False)
            if s_id == "WSearch": time.sleep(2)
            
            status = psutil.win_service_get(s_id).status()
            
            if status == hedef_durum:
                key = "service_stop" if durdur else "service_start"
                bilgi_yazdir(L(key, id=s_id, isim=s_isim))
            else:
                if durdur and status != "stopped":
                    subprocess.run(["taskkill", "/F", "/FI", f"SERVICES eq {s_id}"], capture_output=True, check=False)
                    time.sleep(1)
                    status = psutil.win_service_get(s_id).status()
                bilgi_yazdir(L("service_status", id=s_id, status=status.upper()))
        except:
            pass

def tlauncher_ayarlarini_duzelt(ram_miktari):
    t_yolu = Path(os.environ.get('AppData', '')) / ".tlauncher" / "settings.json"
    if t_yolu.exists():
        try:
            with open(t_yolu, 'r', encoding='utf-8') as f:
                data = json.load(f)
            data['minecraft.memory.ram2'] = ram_miktari * 1024
            with open(t_yolu, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            bilgi_yazdir(L("tlauncher_fix"))
        except:
            pass

def oncelik_takip():
    hedef_prosesler = ["javaw.exe", "TLauncher.exe", "Minecraft.exe"]
    bilgi_yazdir(L("monitoring"))
    
    try:
        while True:
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] in hedef_prosesler:
                    try:
                        p = psutil.Process(proc.pid)
                        if p.nice() != psutil.HIGH_PRIORITY_CLASS:
                            p.nice(psutil.HIGH_PRIORITY_CLASS)
                            bilgi_yazdir(L("priority_set", name=proc.info['name']))
                    except:
                        continue
            time.sleep(10)
    except KeyboardInterrupt:
        pass

def main():
    global SECILI_DIL
    os.system('cls' if os.name == 'nt' else 'clear')
    print(ASCII_ART)
    
    print("1: Turkce")
    print("2: English")
    secim = input(">> ").strip()
    SECILI_DIL = "en" if secim == "2" else "tr"
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print(ASCII_ART)
    bilgi_yazdir(L("welcome"))
    print("-" * 40)

    if not admin_miyim():
        bilgi_yazdir(L("admin_err"), "error")
        bilgi_yazdir(L("admin_hint"))
        input("\nPress Enter to exit...")
        return

    ram_gb, jvm_args = ram_yapilandir()
    sistem_temizligi()
    servis_yonetimi(True)
    tlauncher_ayarlarini_duzelt(ram_gb)
    
    appdata = os.environ.get('AppData', '')
    localappdata = os.environ.get('LocalAppData', '')
    progfiles = os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)')
    
    olasi_yollar = [
        os.path.join(appdata, ".tlauncher", "TLauncher.exe"),
        os.path.join(appdata, ".minecraft", "TLauncher.exe"),
        os.path.join(appdata, ".minecraft", "launcher.exe"),
        os.path.join(os.getcwd(), "TLauncher.exe"),
        os.path.join(progfiles, "Minecraft Launcher", "MinecraftLauncher.exe"),
        os.path.join(localappdata, "Minecraft Launcher", "MinecraftLauncher.exe"),
        os.path.join(appdata, ".minecraft", "Minecraft.exe"),
    ]
    
    bulunan_launcher = None
    for yol in olasi_yollar:
        if os.path.exists(yol):
            bulunan_launcher = os.path.abspath(yol)
            break
            
    if bulunan_launcher:
        bilgi_yazdir(L("launcher_found", name=os.path.basename(bulunan_launcher)))
        bat_content = f'@echo off\ntitle Minecraft AndreBooster\ncd /d "{os.path.dirname(bulunan_launcher)}"\nstart "" "{os.path.basename(bulunan_launcher)}"\npause'
    else:
        bilgi_yazdir(L("launcher_not_found"))
        bat_content = f'@echo off\necho Launcher not found. Please start Minecraft manually.\npause'

    with open("minecraft_hizli_baslat.bat", "w") as f:
        f.write(bat_content)
    
    bilgi_yazdir(L("bat_created"))

    print("\n" + "="*60)
    bilgi_yazdir(L("opti_done"))
    print("="*60 + "\n")
    
    bilgi_yazdir(L("keep_open"))
    bilgi_yazdir(L("close_revert"))
    
    try:
        oncelik_takip()
    finally:
        servis_yonetimi(False)
        bilgi_yazdir(L("revert_done"))
        time.sleep(2)

if __name__ == "__main__":
    main()
