"""Upload generated videos with the official YouTube Data API."""

from googleapiclient.http import MediaFileUpload

from modules.youtube_auth import get_youtube_service


def upload_video(
    video_path,
    title,
    description,
    tags,
    category_id="27",
    privacy_status="private",
):
    """Upload an MP4 to YouTube with resumable upload and private visibility by default."""
    youtube = get_youtube_service()

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"YouTube upload progress: {int(status.progress() * 100)}%")

    print("YouTube upload complete.")
    return response
