import pandas as pd
import mysql.connector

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
    title,
    channel_name,
    views,
    likes,
    comments,
    collected_at
FROM youtube_data
WHERE video_id IS NOT NULL
"""

df = pd.read_sql(query, connection)
connection.close()
print("\n===== SOCIAL MEDIA DATA =====")
print(df)
print("\n===== BASIC ANALYSIS =====")
print("Total Videos:", len(df))
print("Total Views:", df["views"].sum())
print("Total Likes:", df["likes"].sum())
print("Total Comments:", df["comments"].sum())
print("\n===== AVERAGE =====")
print("Average Views:", round(df["views"].mean(), 2))
print("Average Likes:", round(df["likes"].mean(), 2))
print("Average Comments:", round(df["comments"].mean(), 2))
most_viewed = df.loc[df["views"].idxmax()]
print("\n===== MOST VIEWED VIDEO =====")
print("Title:", most_viewed["title"])
print("Channel:", most_viewed["channel_name"])
print("Views:", most_viewed["views"])
top_5 = df.sort_values(
    by="views",
    ascending=False
).head(5)
print("\n===== TOP 5 MOST VIEWED VIDEOS =====")
for index, row in top_5.iterrows():
    print("\nTitle:", row["title"])
    print("Channel:", row["channel_name"])
    print("Views:", row["views"])
df["engagement_rate"] = (
    (df["likes"] + df["comments"]) / df["views"]
) * 100
print("\n===== TOP 5 ENGAGEMENT VIDEOS =====")
top_engagement = df.sort_values(
    by="engagement_rate",
    ascending=False
).head(5)
for index, row in top_engagement.iterrows():
    print("\nTitle:", row["title"])
    print("Views:", row["views"])
    print("Likes:", row["likes"])
    print("Comments:", row["comments"])
    print("Engagement Rate:",
          round(row["engagement_rate"], 2), "%")
print("\n===== ANALYSIS COMPLETE =====")