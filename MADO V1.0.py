import requests
from concurrent.futures import ThreadPoolExecutor
import time
import uuid
import random
import urllib3
import re

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# -------------------
# Banner
# -------------------
BANNER = r"""
 __  __ _    _ _____           __________
|  \/  | |  | |  __ \      /\ |___    ___|
|      | |  | | |  | \    /  \    |  | 
| \  / | |  | | |__| |   / /\ \   |  |
| |\/| | |  | |  _  /   / /__\ \  |  |
| |  | | |__| | | \ \  / ______ \ |  | 
|_|  |_|\____/|_|  \_\/_/      \_\|__|

   MURAT BEY ARŞİV MADO TOOL V1.0
"""

# -------------------
# Ayarlar
# -------------------
BASE_URL = "https://mado.apilim.com/api/v1"
LOGIN_ENDPOINT = "/auth/login"
SHAKE_ENDPOINT = "/promotions/shake-to-win"

HEADERS = {
    "User-Agent": "okhttp/5.0.0-alpha.2",
    "Accept-Language": "tr",
    "Content-Type": "application/json; charset=UTF-8",
    "Accept-Encoding": "gzip",
    "Connection": "keep-alive",
}

APP_VERSION = "1.0.1"
DEVICE_MODEL = "GFE4J"
DEVICE_TYPE = "A"
DEVICE_VERSION = "28"

# -------------------
# Giriş / OTP
# -------------------
def send_otp(phone, device_id):
    payload = {
        "app_version": APP_VERSION,
        "code": "",  # boş bırak → OTP gönder
        "device_id": device_id,
        "device_model": DEVICE_MODEL,
        "device_type": DEVICE_TYPE,
        "device_version": DEVICE_VERSION,
        "phone_number": phone
    }
    r = requests.post(BASE_URL+LOGIN_ENDPOINT, headers=HEADERS, json=payload, verify=False)
    print(">>> OTP gönderildi. Status:", r.status_code)
    print("Resp:", r.text)
    return r

def verify_otp(phone, code, device_id):
    payload = {
        "app_version": APP_VERSION,
        "code": code,  # SMS kodu
        "device_id": device_id,
        "device_model": DEVICE_MODEL,
        "device_type": DEVICE_TYPE,
        "device_version": DEVICE_VERSION,
        "phone_number": phone
    }
    r = requests.post(BASE_URL+LOGIN_ENDPOINT, headers=HEADERS, json=payload, verify=False)
    print(">>> OTP doğrulama. Status:", r.status_code)
    print("Resp:", r.text)
    if r.ok:
        try:
            token = r.json()["data"]["access_token"]
            return token
        except Exception as e:
            print("Token alınamadı:", e)
    return None

# -------------------
# Shake-to-win
# -------------------
def shake(token, i):
    headers = {**HEADERS, "Authorization": f"Bearer {token}"}
    try:
        time.sleep(random.uniform(0.5, 1.5))  # Rastgele gecikme
        r = requests.post(BASE_URL+SHAKE_ENDPOINT, headers=headers, verify=False)
        return r.status_code, r.text
    except Exception as e:
        return None, str(e)

# -------------------
# MAIN
# -------------------
if __name__ == "__main__":
    print(BANNER)   # 🔹 Banner burada kesin çıkar

    phone = input("Telefon numarası (5XXXXXXXXX): ").strip()
    device_id = str(uuid.uuid4())

    send_otp(phone, device_id)
    otp = input("Gelen OTP kodu: ").strip()
    token = verify_otp(phone, otp, device_id)

    if token:
        print("\nGiriş başarılı ✅ Bearer token alındı!")
        tekrar = int(input("Kaç shake isteği atılsın? "))
        max_workers = int(input("Kaç paralel thread kullanılsın? "))

        success_count = 0
        fail_count = 0
        total_points = 0

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(shake, token, i) for i in range(tekrar)]
            for i, f in enumerate(futures):
                status, resp = f.result()
                if status == 200:
                    success_count += 1
                    match = re.search(r"(\d+)\s*Puan", resp)
                    if match:
                        points = int(match.group(1))
                        total_points += points
                        print(f"[{i}] ✅ {points} Puan Kazandın")
                    else:
                        print(f"[{i}] ❌ Puan Yok")
                else:
                    fail_count += 1
                    print(f"[{i}] ❌ Hata - Status: {status}")

        print("\n--- Özet ---")
        print(f"Toplam istek: {tekrar}")
        print(f"Başarılı shake: {success_count}")
        print(f"Başarısız shake: {fail_count}")
        print(f"🎉 Toplam Kazanılan Puan: {total_points}")
    else:
        print("OTP doğrulama başarısız ❌")