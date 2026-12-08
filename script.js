const API_BASE_URL = "http://127.0.0.1:8000";
let sentimentChart = null;
const formatNumber = (number) =>
    Number(number || 0).toLocaleString("en-IN");
function setStatus(message, isError = false) {
    const status = document.getElementById("searchStatus");
    status.textContent = message;
    status.style.color = isError ? "#dc2626" : "#64748b";
}
function resetDashboard() {
    document.getElementById("totalVideos").textContent = "0";
    document.getElementById("totalViews").textContent = "0";
    document.getElementById("totalLikes").textContent = "0";
    document.getElementById("totalComments").textContent = "0";
    document.getElementById("positiveCount").textContent = "0";
    document.getElementById("neutralCount").textContent = "0";
    document.getElementById("negativeCount").textContent = "0";
    document.getElementById("positivePercent").textContent = "0%";
    document.getElementById("neutralPercent").textContent = "0%";
    document.getElementById("negativePercent").textContent = "0%";
    document.getElementById("topVideos").innerHTML =
        `<div class="empty-state">No videos available.</div>`;
    updateChart(0, 0, 0);
}
async function searchTopic() {
    const input = document.getElementById("topicInput");
    const button = document.getElementById("searchBtn");
    const keyword = input.value.trim();
    if (!keyword) {
        setStatus("Please enter a topic first.", true);
        input.focus();
        return;
    }
    button.disabled = true;
    button.textContent = "Searching...";
    setStatus("Collecting YouTube data. Please wait...");
    resetDashboard();
    try {
        const response = await fetch(`${API_BASE_URL}/search`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ keyword })
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || "Search failed.");
        }
        document.getElementById("activeKeyword").textContent =
            `Results for: ${keyword}`;
        await loadDashboard(keyword);
        setStatus(data.message || "Analysis completed successfully.");
    } catch (error) {
        console.error("Search error:", error);
        setStatus(error.message || "Unable to complete search.", true);
    } finally {
        button.disabled = false;
        button.textContent = "Search";
    }
}
async function loadDashboard(keyword) {
    const encodedKeyword = encodeURIComponent(keyword);
    const [summaryResponse, videosResponse] = await Promise.all([
        fetch(`${API_BASE_URL}/summary?keyword=${encodedKeyword}`),
        fetch(`${API_BASE_URL}/top-videos?keyword=${encodedKeyword}`)
    ]);
    if (!summaryResponse.ok || !videosResponse.ok) {
        throw new Error("Unable to load dashboard data.");
    }
    const summary = await summaryResponse.json();
    const videosData = await videosResponse.json();
    document.getElementById("totalVideos").textContent =
        formatNumber(summary.total_videos);
    document.getElementById("totalViews").textContent =
        formatNumber(summary.total_views);
    document.getElementById("totalLikes").textContent =
        formatNumber(summary.total_likes);
    document.getElementById("totalComments").textContent =
        formatNumber(summary.total_comments);
    const positive = Number(summary.positive || 0);
    const neutral = Number(summary.neutral || 0);
    const negative = Number(summary.negative || 0);
    const total = positive + neutral + negative;
    document.getElementById("positiveCount").textContent =
        formatNumber(positive);
    document.getElementById("neutralCount").textContent =
        formatNumber(neutral);
    document.getElementById("negativeCount").textContent =
        formatNumber(negative);
    document.getElementById("positivePercent").textContent =
        total ? `${((positive / total) * 100).toFixed(1)}%` : "0%";
    document.getElementById("neutralPercent").textContent =
        total ? `${((neutral / total) * 100).toFixed(1)}%` : "0%";
    document.getElementById("negativePercent").textContent =
        total ? `${((negative / total) * 100).toFixed(1)}%` : "0%";
    updateChart(positive, neutral, negative);
    displayTopVideos(videosData.top_videos || []);
}
function updateChart(positive, neutral, negative) {
    const canvas = document.getElementById("sentimentChart");
    if (sentimentChart) {
        sentimentChart.destroy();
    }
    sentimentChart = new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: ["Positive", "Neutral", "Negative"],
            datasets: [{
                data: [positive, neutral, negative],
                backgroundColor: ["#16a34a", "#f59e0b", "#ef4444"],
                borderWidth: 0,
                hoverOffset: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "72%",
            plugins: {
                legend: {
                    display: true,
                    position: "bottom"
                }
            }
        }
    });
}
function displayTopVideos(videos) {
    const container = document.getElementById("topVideos");
    if (!videos.length) {
        container.innerHTML =
            `<div class="empty-state">No videos found for this topic.</div>`;
        return;
    }

    container.innerHTML = videos.map(video => {
        const thumbnail = video.video_id
            ? `https://img.youtube.com/vi/${encodeURIComponent(video.video_id)}/hqdefault.jpg`
            : "";
        const sentiment = video.sentiment || "Not Available";
        return `
            <article class="video">
                <img
                    src="${thumbnail}"
                    alt="Video thumbnail"
                    onerror="this.style.display='none'"
                >

                <div class="video-details">
                    <h3>${escapeHTML(video.title || "Untitled Video")}</h3>
                    <p class="channel">
                        ${escapeHTML(video.channel_name || "Unknown Channel")}
                    </p>
                    <div class="video-stats">
                        <span>Views: ${formatNumber(video.views)}</span>
                        <span>Likes: ${formatNumber(video.likes)}</span>
                        <span>Comments: ${formatNumber(video.comments)}</span>
                    </div>

                    <span class="sentiment-tag">
                        ${escapeHTML(sentiment)}
                    </span>
                </div>
            </article>
        `;
    }).join("");
}
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}
document.getElementById("topicInput").addEventListener("keydown", event => {
    if (event.key === "Enter") {
        searchTopic();
    }
});
resetDashboard();