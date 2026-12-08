
from kafka import KafkaProducer
import json

from youtube_api import search_youtube, get_video_details


def send_topic_to_kafka(keyword):

    producer = None

    try:
        producer = KafkaProducer(
            bootstrap_servers="localhost:9092",
            value_serializer=lambda x: json.dumps(x).encode("utf-8")
        )

        search_data = search_youtube(keyword)

        video_ids = []

        for item in search_data.get("items", []):
            video_id = item.get("id", {}).get("videoId")

            if video_id:
                video_ids.append(video_id)

        if not video_ids:
            return 0

        details = get_video_details(video_ids)
        videos = details.get("items", [])

        for video in videos:

            data = {
                "video_id": video["id"],
                "title": video["snippet"]["title"],
                "channel": video["snippet"]["channelTitle"],
                "views": int(video["statistics"].get("viewCount", 0)),
                "likes": int(video["statistics"].get("likeCount", 0)),
                "comments": int(video["statistics"].get("commentCount", 0)),
                "search_keyword": keyword
            }

            producer.send("social_media", value=data)

        producer.flush()

        return len(videos)

    finally:
        if producer is not None:
            producer.close()