from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from openpyxl import Workbook
import feedparser
now=datetime.now(timezone.utc)
limit=now-timedelta(hours=72)
companies=["NVIDIA", "OpenAI", "Google", "富士通", "ソフトバンク","メルカリ"]

urls=["https://rss.itmedia.co.jp/rss/2.0/aiplus.xml",
    "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml",]
seen =[]

wb=Workbook()
ws=wb.active
ws.append(["企業名","タイトル名","URL","公開日","サイト名"])

for url in urls:
	news = feedparser.parse(url)
	for entry in news.entries:
		published=parsedate_to_datetime(entry.published)
		if published>=limit:
			if entry.link not in seen:
				for company_name in companies:
					if company_name in entry.title:
						print(company_name)
						print(entry.title)
						print(entry.link)
						print(entry.published)
						seen.append(entry.link)
						break
wb.save("ai_news.xlsx")
print("保存しました")
