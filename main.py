import os
import re
import time
import json
from dotenv import load_dotenv
from google import genai
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from openpyxl import Workbook
import feedparser
import yfinance as yf

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def analyze(entry, company_name):
    prompt = f"""次の記事を読んで、JSON形式で答えてください。

出力する項目:
・"summary":記事の要約（100字程度）
・"plus":{company_name}にとってのプラス材料（なければ「特になし」）
・"minus":{company_name}にとってのマイナス材料（なければ「特になし」）

ルール：
・タイトルと説明に書かれている内容のみを使う
・文字数やカッコ書きの補足は書かない
・投資の推奨はしない

タイトル：{entry.title}
説明：{entry.get("summary", "")}
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    data = json.loads(response.text)
    summary = re.sub(r"（\d+文?字）$", "", data["summary"]).strip()
    return summary, data["plus"], data["minus"]


def get_stock(code):
    if code is None:
        return "非上場", ""
    ticker = yf.Ticker(code)
    hist = ticker.history(period="5d")
    if len(hist) < 2:
        return "取得失敗", ""
    latest = hist["Close"].iloc[-1]
    before = hist["Close"].iloc[-2]
    change = (latest - before) / before * 100
    return round(latest, 2), f"{change:+.2f}%"


now = datetime.now(timezone.utc)
limit = now - timedelta(hours=72)
companies = {"NVIDIA": "NVDA", "OpenAI": None, "Google": "GOOGL","富士通": "6702.T", "ソフトバンク": "9984.T", "メルカリ": "4385.T"}

urls = ["https://rss.itmedia.co.jp/rss/2.0/aiplus.xml",
        "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml"]
seen = []
count = 0
MAX_SUMMARY = 10
stock_cache = {}

wb = Workbook()
ws = wb.active
ws.append(["企業名", "タイトル名", "URL", "公開日", "サイト名", "要約",
           "プラス材料", "マイナス材料", "株価", "前日比"])

for url in urls:
    news = feedparser.parse(url)
    for entry in news.entries:
        published = parsedate_to_datetime(entry.published)
        if published < limit or entry.link in seen:
            continue
        for company_name, code in companies.items():
            if company_name not in entry.title:
                continue
            if count < MAX_SUMMARY:
                try:
                    summary, plus, minus = analyze(entry, company_name)
                except Exception as e:
                    print("要約失敗:", entry.title, e)
                    summary, plus, minus = "（要約失敗）", "", ""
                count += 1
                time.sleep(2)
            else:
                summary, plus, minus = "上限のため中断", "", ""
            if company_name not in stock_cache:
                try:
                    stock_cache[company_name] = get_stock(code)
                except Exception as e:
                    print("株価取得失敗", company_name, e)
                    stock_cache[company_name] = ("取得失敗", "")
            price, change = stock_cache[company_name]

            ws.append([company_name, entry.title, entry.link, entry.published,
                       news.feed.title, summary, plus, minus, price, change])
            seen.append(entry.link)
            break

wb.save("ai_news.xlsx")
print("保存しました")