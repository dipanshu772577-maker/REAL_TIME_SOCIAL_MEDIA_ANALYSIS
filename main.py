from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from datetime import datetime
import mysql.connector
import time
from kafka_producer import send_topic_to_kafka
app = FastAPI(title="Real-Time Social Media Analysis")

app.mount(
    "/static",
    StaticFiles(directory=Path(__file__).parent),
    name="static"
)
class SearchRequest(BaseModel):
    keyword: str
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3307,
        user="root",
        password="lucky@772577",
        database="social_media"
    )


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))
@app.post("/search")
def search_topic(request: SearchRequest):
    keyword = request.keyword.strip()
    if not keyword:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid topic."
        )
    search_started = datetime.now()
    try:
        sent_count = send_topic_to_kafka(keyword)
        if sent_count == 0:
            raise HTTPException(
                status_code=404,
                detail="No YouTube videos found for this topic."
            )
        deadline = time.time() + 25
        saved_count = 0
        while time.time() < deadline:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT COUNT(*)
                FROM youtube_data
                WHERE search_keyword = %s
                AND collected_at >= %s
            """, (keyword, search_started))
            saved_count = cursor.fetchone()[0]
            cursor.close()
            connection.close()
            if saved_count >= sent_count:
                break
            time.sleep(0.5)
        if saved_count == 0:
            raise HTTPException(
                status_code=504,
                detail="Data was sent to Kafka but not saved in MySQL. Check kafka_to_mysql.py."
            )
        return {
            "message": f"Analysis completed for '{keyword}'.",
            "keyword": keyword,
            "videos_found": sent_count,
            "videos_saved": saved_count
        }
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
@app.get("/summary")
def get_summary(keyword: str):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT
                COUNT(*) AS total_videos,
                COALESCE(SUM(views), 0) AS total_views,
                COALESCE(SUM(likes), 0) AS total_likes,
                COALESCE(SUM(comments), 0) AS total_comments,
                COALESCE(SUM(
                    CASE WHEN sentiment = 'Positive'
                    THEN 1 ELSE 0 END
                ), 0) AS positive,
                COALESCE(SUM(
                    CASE WHEN sentiment = 'Neutral'
                    THEN 1 ELSE 0 END
                ), 0) AS neutral,
                COALESCE(SUM(
                    CASE WHEN sentiment = 'Negative'
                    THEN 1 ELSE 0 END
                ), 0) AS negative
            FROM youtube_data
            WHERE video_id IS NOT NULL
            AND search_keyword = %s
        """, (keyword,))
        summary = cursor.fetchone()
        summary["latest_keyword"] = keyword
        return summary
    finally:
        cursor.close()
        connection.close()

@app.get("/top-videos")
def get_top_videos(keyword: str):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT
                video_id,
                title,
                channel_name,
                views,
                likes,
                comments,
                sentiment
            FROM youtube_data
            WHERE video_id IS NOT NULL
            AND search_keyword = %s
            ORDER BY views DESC
            LIMIT 4
        """, (keyword,))

        top_videos = cursor.fetchall()
        return {
            "latest_keyword": keyword,
            "top_videos": top_videos
        }
    finally:
        cursor.close()
        connection.close()

@app.get("/videos")
def get_videos(keyword: str):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT
                id,
                video_id,
                title,
                channel_name,
                views,
                likes,
                comments,
                sentiment,
                search_keyword
            FROM youtube_data
            WHERE video_id IS NOT NULL
            AND search_keyword = %s
            ORDER BY collected_at DESC, id DESC
            LIMIT 4
        """, (keyword,))
        videos = cursor.fetchall()
        return {
            "keyword": keyword,
            "total_videos": len(videos),
            "videos": videos
        }
    finally:
        cursor.close()
        connection.close()