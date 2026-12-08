import os
import re
import time
from dotenv import load_dotenv
from google import genai
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from openpyxl import Workbook
import feedparser

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def summarize(entry):
    prompt=f"""次の記事を100字程度で要約してください

ルール：
・要約の文章のみを出力してください
・注意書きや前置きは必要ありません
・タイトルと説明に書かれている内容のみを使用してください
・文字数やカッコ書きの補足は書かない

タイトル：{entry.title}
説明：{entry.summary}"""

    response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)
    text=response.text
    return re.sub(r"（\d+文?字）$","",text).strip()

now=datetime.now(timezone.utc)
limit=now-timedelta(hours=72)
companies=["NVIDIA", "OpenAI", "Google", "富士通", "ソフトバンク","メルカリ"]

urls=["https://rss.itmedia.co.jp/rss/2.0/aiplus.xml",
    "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml",]
seen =[]
count=0
MAX_SUMMARY=10

wb=Workbook()
ws=wb.active
ws.append(["企業名","タイトル名","URL","公開日","サイト名","要約"])

for url in urls:
	news = feedparser.parse(url)
	for entry in news.entries:
		published=parsedate_to_datetime(entry.published)
		if published>=limit:
			if entry.link not in seen:
				for company_name in companies:
					if company_name in entry.title:
						if count < MAX_SUMMARY:
							try:
								summary =summarize(entry)
							except Exception as e:
								print("要約失敗:",entry.title,e)
								summary = "（要約失敗）"	
							count+=1
							time.sleep(2)
						else:
							summary="上限のため中断"
						ws.append([company_name, entry.title, entry.link, entry.published, news.feed.title,summary])
						seen.append(entry.link)
						break
wb.save("ai_news.xlsx")
print("保存しました")
