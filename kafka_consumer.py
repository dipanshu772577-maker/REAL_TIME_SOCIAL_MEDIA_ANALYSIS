from kafka import KafkaConsumer
import json


consumer = KafkaConsumer(
    "social_media",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="social-media-group",
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)
print("Waiting for messages...\n")
for message in consumer:
    data = message.value
    print("-------------------------")
    print("Title:", data["title"])
    print("Channel:", data["channel"])
    print("Views:", data["views"])
    print("Likes:", data["likes"])
    print("Comments:", data["comments"])