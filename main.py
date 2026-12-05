from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import feedparser
now=datetime.now(timezone.utc)
limit=now-timedelta(hours=72)

urls=["https://rss.itmedia.co.jp/rss/2.0/aiplus.xml",
    "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml",]

for url in urls:
	news = feedparser.parse(url)
	for entry in news.entries:
		published=parsedate_to_datetime(entry.published)
		if published>=limit:
			print(entry.title)
			print(entry.link)
			print(entry.published)
