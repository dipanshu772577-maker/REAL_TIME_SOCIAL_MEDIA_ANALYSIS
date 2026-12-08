from kafka import KafkaConsumer
import mysql.connector
import json
from datetime import datetime
from textblob import TextBlob

def analyze_sentiment(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0:
        return "Positive"
    elif polarity < 0:
        return "Negative"
    else:
        return "Neutral"

consumer = KafkaConsumer(
    "social_media",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="mysql-group-2",
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

connection = mysql.connector.connect(
    host="localhost",
    port=3307,
    user="root",
    password="lucky@772577",
    database="social_media"
)
cursor = connection.cursor()
print("Reading data from Kafka...\n")
try:
    for message in consumer:
        data = message.value
        sentiment = analyze_sentiment(data["title"])
        sql = """
        INSERT INTO youtube_data
        (video_id, title, channel_name, views, likes, comments,
         search_keyword, sentiment, collected_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        title = VALUES(title),
        channel_name = VALUES(channel_name),
        views = VALUES(views),
        likes = VALUES(likes),
        comments = VALUES(comments),
        search_keyword = VALUES(search_keyword),
        sentiment = VALUES(sentiment),
        collected_at = VALUES(collected_at)
        """
        values = (
            data["video_id"],
            data["title"],
            data["channel"],
            data["views"],
            data["likes"],
            data["comments"],
            data["search_keyword"],
            sentiment,
            datetime.now()
        )
        cursor.execute(sql, values)
        connection.commit()
        print("Saved in MySQL:", data["title"])
        print("Sentiment:", sentiment)
        print("--------------------------------")

except KeyboardInterrupt:
    print("\nConsumer stopped.")
finally:
    cursor.close()
    connection.close()
    consumer.close()
