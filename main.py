import feedparser

url="https://rss.itmedia.co.jp/rss/2.0/aiplus.xml"
news=feedparser.parse(url)

first=news.entries[0]
print(first.title)
print(first.link)

for entry in news.entries:
	print(entry.title)
	print(entry.link)

