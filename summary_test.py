import re
import os
from dotenv import load_dotenv
from google import genai
import feedparser
import time

url = "https://rss.itmedia.co.jp/rss/2.0/aiplus.xml"
feed = feedparser.parse(url)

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

for entry in feed.entries[:3]:
    print("タイトル：", entry.title)
    print("要約：", summarize(entry))
    time.sleep(2)

