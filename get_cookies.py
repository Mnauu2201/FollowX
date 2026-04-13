# ============================================================
# get_cookies.py — Lấy cookie từ browser, lưu cookies.json
# ============================================================

import json

print("""
=== HƯỚNG DẪN LẤY COOKIE TỪ BROWSER ===

1. Mở Chrome/Edge, vào https://x.com, đăng nhập bình thường
2. Nhấn F12 → tab "Application" → "Cookies" → "https://x.com"
3. Tìm và copy giá trị của các cookie sau:

   - auth_token   (chuỗi dài ~40 ký tự)
   - ct0          (chuỗi dài ~160 ký tự)
   - twid         (bắt đầu bằng u%3D...)

4. Paste vào đây khi được hỏi
""")

auth_token = input("auth_token : ").strip()
ct0        = input("ct0        : ").strip()
twid       = input("twid       : ").strip()

# twikit 2.1.0 dùng format dict đơn giản {name: value}
cookies = {
    "auth_token": auth_token,
    "ct0": ct0,
    "twid": twid,
}

with open("cookies.json", "w") as f:
    json.dump(cookies, f, indent=2)

print("\nĐã lưu cookies.json")
print("Chạy: python main.py")