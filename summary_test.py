import os
from dotenv import load_dotenv
from google import genai
import feedparser

url = "https://rss.itmedia.co.jp/rss/2.0/aiplus.xml"
feed = feedparser.parse(url)
entry= feed.entries[0]

prompt=f"""次の記事を100字程度で要約してください
・要約の文章のみを出力してください
・注意書きや前置きは必要ありません
・タイトルと説明に書かれている内容のみを使用してください

タイトル：{entry.title}
要約文：{entry.summary}"""

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=prompt,
)
print("タイトル：",entry.title)
print("要約：",response.text)
