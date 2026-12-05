import feedparser

urls=["https://rss.itmedia.co.jp/rss/2.0/aiplus.xml",
    "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml",]

for url in urls:
	news = feedparser.parse(url)
	for entry in news.entries:
		print(entry.title)
		print(entry.link)

