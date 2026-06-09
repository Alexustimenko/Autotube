"""End-to-end Shorts creation pipeline."""

from modules.media_finder import find_background_video
from modules.voice_maker import make_voice
from modules.video_editor import make_short_video
from modules.youtube_uploader import upload_video


def run_pipeline(data):
    """
    Build and upload a YouTube Short from frontend-generated Firebase AI content.

    Text generation is intentionally done in the browser with Firebase AI Logic.
    Python only handles media download, voice creation, editing, and YouTube upload.
    """
    try:
        topic_data = data["topic"]
        ai_result = data["ai"]
    except KeyError as exc:
        raise ValueError(f"Missing required payload key: {exc}") from exc

    script_lines = ai_result.get("script")
    title = ai_result.get("title")
    description = ai_result.get("description")
    tags = ai_result.get("tags", [])

    if not isinstance(script_lines, list) or not script_lines:
        raise ValueError("AI result must include a non-empty 'script' array.")
    if not title:
        raise ValueError("AI result must include a 'title'.")
    if not description:
        raise ValueError("AI result must include a 'description'.")
    if not isinstance(tags, list):
        raise ValueError("AI result 'tags' must be an array.")

    query = topic_data.get("query")
    topic = topic_data.get("topic", "YouTube Short")
    if not query:
        raise ValueError("Topic data must include a Pexels search 'query'.")

    background_path = find_background_video(query)
    voice_path = make_voice(script_lines)
    video_path = make_short_video(background_path, voice_path, script_lines, topic)
    youtube_upload = upload_video(
        video_path,
        title,
        description,
        tags,
        privacy_status="private",
    )

    return {
        "topic": topic_data,
        "script": script_lines,
        "background_path": background_path,
        "voice_path": voice_path,
        "video_path": video_path,
        "title": title,
        "description": description,
        "tags": tags,
        "youtube_upload": youtube_upload,
    }
