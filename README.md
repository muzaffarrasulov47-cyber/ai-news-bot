# 🤖 AI Yangiliklar Agenti — Telegram Bot

Har kuni **Claude AI** yordamida sun'iy intellekt yangiliklar yozib, Telegram kanalingizga yuboradigan agent.

---

## ⚡ Tezkor boshlash (15 daqiqa)

### 1. API kalitlarini olish

| Kalit | Qayerdan | Narxi |
|---|---|---|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → `/newbot` | Bepul |
| `NEWS_API_KEY` | [newsapi.org](https://newsapi.org) → Register | Bepul (100req/kun) |
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) | $5 kredit |

### 2. Bot → Kanalga qo'shish
1. Kanalingiz → **Sozlamalar** → **Adminlar** → Bot qo'shing
2. **"Xabar yuborish"** huquqini bering

### 3. GitHub Secrets sozlash
Repository → **Settings** → **Secrets and variables** → **Actions** → **New secret**

```
BOT_TOKEN          = 8123456789:AAH...
CHANNEL_ID         = @sizning_kanal
NEWS_API_KEY       = abc123...
ANTHROPIC_API_KEY  = sk-ant-...
```

### 4. GitHub'ga yuklash
```bash
git init
git add .
git commit -m "AI news agent"
git remote add origin https://github.com/sizning_username/ai-news-bot.git
git push -u origin main
```

Shu bilan tamom! Har kuni soat **07:00 Toshkent** vaqtida avtomatik ishlaydi.

---

## 🧪 Qo'lda sinab ko'rish

```bash
pip install -r requirements.txt

export BOT_TOKEN="..."
export CHANNEL_ID="@kanal"
export NEWS_API_KEY="..."
export ANTHROPIC_API_KEY="..."

python bot.py
```

---

## 📁 Fayl tuzilmasi

```
ai_news_bot/
├── bot.py                      # Asosiy agent kodi
├── requirements.txt            # Python kutubxonalar
├── seen_news.json              # Ko'rilgan URLlar (auto yaratiladi)
└── .github/
    └── workflows/
        └── daily_news.yml      # Avtomatik ishlatish jadvali
```

---

## 🎯 Qanday ishlaydi?

1. **GitHub Actions** har kuni soat 07:00 da kodni ishga tushiradi
2. **NewsAPI** dan so'nggi AI yangiliklar olinadi
3. **seen_news.json** orqali takrorlanish oldini olinadi
4. **Claude AI** har bir yangilikni o'zbek tilida chiroyli post qiladi
5. **Telegram Bot** kanalga yuboradi
