"""Download portrait background videos from the Pexels Video Search API."""

from pathlib import Path

import requests

from config import PEXELS_API_KEY, TEMP_DIR, project_path


PEXELS_VIDEO_SEARCH_URL = "https://api.pexels.com/videos/search"


def download_file(url, path):
    """Stream a remote file to disk and return the saved path as a string."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with destination.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)

    return str(destination)


def _choose_best_mp4(video_files):
    """Pick the highest-resolution MP4 file returned by Pexels."""
    mp4_files = [
        video_file
        for video_file in video_files
        if video_file.get("file_type") == "video/mp4" and video_file.get("link")
    ]
    if not mp4_files:
        return None

    return max(
        mp4_files,
        key=lambda item: (item.get("width") or 0) * (item.get("height") or 0),
    )


def find_background_video(query):
    """Find and download one portrait MP4 background video for a query."""
    if not PEXELS_API_KEY:
        raise RuntimeError(
            "PEXELS_API_KEY is missing. Create .env and add PEXELS_API_KEY=your_key."
        )

    params = {
        "query": query,
        "orientation": "portrait",
        "per_page": 1,
    }
    headers = {"Authorization": PEXELS_API_KEY}

    response = requests.get(
        PEXELS_VIDEO_SEARCH_URL,
        params=params,
        headers=headers,
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()

    videos = payload.get("videos", [])
    if not videos:
        raise RuntimeError(f"Pexels did not find any portrait videos for query: {query}")

    best_file = _choose_best_mp4(videos[0].get("video_files", []))
    if not best_file:
        raise RuntimeError("Pexels returned a video, but it did not include an MP4 file.")

    output_path = project_path(f"{TEMP_DIR}/background.mp4")
    return download_file(best_file["link"], output_path)
