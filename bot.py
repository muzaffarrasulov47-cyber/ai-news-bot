"""
AI Yangiliklar Agenti - Telegram kanal uchun
Har kuni Claude AI yordamida sun'iy intellekt yangiliklar yozadi
"""

import os
import json
import requests
from datetime import datetime
from anthropic import Anthropic

# =============================================
# SOZLAMALAR - GitHub Secrets orqali beriladi
# =============================================
BOT_TOKEN   = os.environ["BOT_TOKEN"]     # Telegram bot tokeni
CHANNEL_ID  = os.environ["CHANNEL_ID"]   # @sizning_kanal
NEWS_API_KEY = os.environ["NEWS_API_KEY"] # newsapi.org dan

# =============================================
# 1. YANGILIKLAR OLISH (NewsAPI)
# =============================================
def fetch_ai_news(count: int = 8) -> list[dict]:
    """NewsAPI dan sun'iy intellekt bo'yicha so'nggi yangiliklar olish"""
    url = "https://newsapi.org/v2/everything"
    params = {
        "apiKey": NEWS_API_KEY,
        "q": "artificial intelligence OR machine learning OR ChatGPT OR OpenAI OR Anthropic OR Claude OR Gemini",
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": count,
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    articles = response.json().get("articles", [])

    # Muhim maydonlarni saqlash
    return [
        {
            "title": a.get("title", ""),
            "description": a.get("description", "") or "",
            "url": a.get("url", ""),
            "source": a.get("source", {}).get("name", "Noma'lum"),
            "published": a.get("publishedAt", "")[:10],
        }
        for a in articles
        if a.get("title") and "[Removed]" not in a.get("title", "")
    ]


# =============================================
# 2. TAKRORLANISHNI OLDINI OLISH
# =============================================
SEEN_FILE = "seen_news.json"

def load_seen() -> set:
    """Avval ko'rilgan yangilik URL larini yuklash"""
    try:
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    except FileNotFoundError:
        return set()

def save_seen(urls: set):
    """Ko'rilgan URL larni saqlash (oxirgi 200 ta)"""
    seen_list = list(urls)[-200:]
    with open(SEEN_FILE, "w") as f:
        json.dump(seen_list, f)

def filter_new(articles: list, seen: set) -> list:
    """Faqat yangi maqolalarni qaytarish"""
    return [a for a in articles if a["url"] not in seen]


# =============================================
# 3. CLAUDE AI BILAN QAYTA ISHLASH
# =============================================
client = Anthropic()

def rewrite_with_claude(article: dict) -> str:
    """
    Claude yordamida maqolani o'zbek tilida chiroyli Telegram post qilish.
    Claude = agent, chunki u o'zi qaror qiladi: qanday yozish, qanday formatlash.
    """
    prompt = f"""
Sen Telegram kanalida AI yangiliklar yozuvchi agentsan.
Quyidagi inglizcha maqolani O'ZBEK TILIDA, Telegram uchun chiroyli post qilib yoz.

Maqola:
Sarlavha: {article['title']}
Tavsif: {article['description']}
Manba: {article['source']}
Sana: {article['published']}
Havola: {article['url']}

FORMAT (aynan shunday):
1-qator: Emoji + Qisqa, diqqat tortuvchi sarlavha (o'zbek tilida)
2-qator: (bo'sh qator)
3-5 qator: 2-3 jumlada asosiy ma'lumot (o'zbek tilida, tushunarli)
Oxirgi qator: 🔗 Manba: {article['source']} | To'liq o'qish: {article['url']}

QOIDALAR:
- Hech qachon "tarjima qilyapman" yoki shunga o'xshash gaplarni yozma
- Faqat tayyor postni yoz
- Emoji ishlatmasdan qolma (1-2 ta yetarli)
- Telegram HTML: <b>qalin</b> ishlatsa bo'ladi
- Maksimum 5 jumlada bo'lsin
"""
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text.strip()


# =============================================
# 4. TELEGRAM GA YUBORISH
# =============================================
def send_message(text: str) -> bool:
    """Telegram kanalga xabar yuborish"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    r = requests.post(url, json=payload, timeout=15)
    return r.status_code == 200


# =============================================
# 5. ASOSIY AGENT SIKLI
# =============================================
def run_agent():
    today = datetime.now().strftime("%d.%m.%Y")
    print(f"🤖 Agent ishga tushdi — {today}")

    # Yangiliklar olish
    articles = fetch_ai_news(count=8)
    print(f"📰 {len(articles)} ta maqola topildi")

    # Yangilarini filtrlash
    seen = load_seen()
    new_articles = filter_new(articles, seen)
    print(f"✨ {len(new_articles)} ta yangi maqola")

    if not new_articles:
        print("⚠️  Yangi yangilik yo'q, chiqilmoqda")
        return

    # Sarlavha xabar yuborish
    header = (
        f"📡 <b>Bugungi AI Yangiliklari — {today}</b>\n"
        f"{'─' * 28}\n"
        f"<i>Sun'iy intellekt dunyosidan eng so'nggi xabarlar</i>"
    )
    send_message(header)

    # Har bir maqolani Claude bilan qayta ishlash va yuborish
    sent_urls = set()
    for i, article in enumerate(new_articles[:5], 1):
        print(f"  [{i}] Claude bilan ishlayapman: {article['title'][:60]}...")
        try:
            post_text = rewrite_with_claude(article)
            ok = send_message(post_text)
            if ok:
                sent_urls.add(article["url"])
                print(f"  ✅ Yuborildi")
            else:
                print(f"  ❌ Yuborishda xato")
        except Exception as e:
            print(f"  ❌ Xato: {e}")

    # Ko'rilgan URLlarni saqlash
    seen.update(sent_urls)
    save_seen(seen)

    # Yakunlovchi xabar
    footer = (
        f"✅ <i>Bugun {len(sent_urls)} ta yangilik ulashildi.</i>\n"
        f"<i>Ertaga yana ko'rishguncha! 🚀</i>"
    )
    send_message(footer)
    print(f"🎉 Agent tugadi. {len(sent_urls)} ta yangilik yuborildi.")


if __name__ == "__main__":
    run_agent()
