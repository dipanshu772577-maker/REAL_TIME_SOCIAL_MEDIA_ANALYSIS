from textblob import TextBlob
import mysql.connector
import pandas as pd

def analyze_sentiment(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0:
        return "Positive"
    elif polarity < 0:
        return "Negative"
    else:
        return "Neutral"

connection = mysql.connector.connect(
    host="localhost",
    port=3307,
    user="root",
    password="lucky@772577",
    database="social_media"
)

query = """
SELECT
    video_id,
    title
FROM youtube_data
WHERE video_id IS NOT NULL
"""

df = pd.read_sql(query, connection)
df["sentiment"] = df["title"].apply(analyze_sentiment)
cursor = connection.cursor()
update_query = """
UPDATE youtube_data
SET sentiment = %s
WHERE video_id = %s
"""
for index, row in df.iterrows():
    cursor.execute(
        update_query,
        (row["sentiment"], row["video_id"])
    )
connection.commit()
print("\n===== SENTIMENT SAVED TO MYSQL =====")
for index, row in df.iterrows():
    print(row["sentiment"], "|", row["title"])
cursor.close()
connection.close()
print("\nSentiment successfully saved in MySQL!")