# 🚕 Qishloq Taksi Bot

Qishloqdagi taksichilar uchun Telegram bot.

---

## 🚀 O'rnatish (Railway.app — BEPUL)

### 1. Bot token olish
1. Telegram'da [@BotFather](https://t.me/BotFather) ga kiring
2. `/newbot` yozing
3. Bot nomi va username bering
4. Token oling (shunday ko'rinadi: `7123456789:AAFxxxxxxx`)

### 2. Admin ID olish
1. [@userinfobot](https://t.me/userinfobot) ga `/start` yuboring
2. Ko'rsatilgan `Id` raqamni yozib oling

### 3. Railway.app ga deploy qilish

1. [railway.app](https://railway.app) da ro'yxatdan o'ting (GitHub bilan)
2. **New Project** → **Deploy from GitHub repo** bosing
3. Bu papkani GitHub ga yuklang
4. **Variables** bo'limiga quyidagilarni qo'shing:

```
BOT_TOKEN = 7123456789:AAFxxxxxxx   ← BotFather dan olgan token
ADMIN_ID  = 123456789               ← Sizning Telegram ID
```

5. **Deploy** bosing — tayyor! 🎉

---

## 📱 Bot ishlash tartibi

### Mijoz uchun:
1. `/start` → "Mijoz sifatida" tugmasini bosadi
2. "🚕 Taksi chaqirish" → Geolokatsiya yoki manzil yuboradi
3. Barcha bo'sh taksilarga avtomatik yuboriladi
4. Taksichi qabul qilsa, mijozga uning raqami yuboriladi

### Taksichi uchun:
1. `/start` → "Taksichi sifatida" → Telefon raqami yuboradi
2. Admin obunani tasdiqlaydi (50,000 so'm/oy)
3. "🟢 Bo'sh" bosgach so'rovlar keladi
4. Mijoz geolokatsiyasini ko'radi va "✅ Qabul qilish" bosadi

### Admin uchun:
- 👥 Barcha taksichilarni ko'rish
- 💰 Obuna to'lovlarini tasdiqlash
- 📊 Statistika
- 📢 Barcha foydalanuvchilarga xabar yuborish

---

## 💰 Pullik tizim (1% konsept)

Hozirgi tizimda:
- Oylik obuna: **50,000 so'm/oy**
- Admin to'lovni qo'lda tasdiqlaydi
- To'lamagan taksichi so'rovlardan chiqariladi

Keyingi bosqich (Click/Payme integratsiya):
- Avtomatik to'lov tizimi
- Daromaddan 1% avtomatik ushlab qolish

---

## 📁 Fayl tuzilmasi

```
taksi_bot/
├── bot.py          ← Asosiy bot kodi
├── database.py     ← SQLite bazasi
├── requirements.txt
└── README.md
```

---

## ❓ Yordam

Muammo bo'lsa, README ni qayta o'qing yoki bot kodini tekshiring.
