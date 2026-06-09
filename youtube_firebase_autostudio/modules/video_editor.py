"""MoviePy-based vertical YouTube Shorts editor."""

from datetime import datetime

from moviepy import AudioFileClip, ColorClip, CompositeVideoClip, TextClip, VideoFileClip

from config import OUTPUT_DIR, project_path


SHORT_WIDTH = 1080
SHORT_HEIGHT = 1920
MAX_DURATION_SECONDS = 35


def _fit_to_vertical(video_clip):
    """Resize and center-crop any source video to 1080x1920."""
    width, height = video_clip.size
    target_ratio = SHORT_WIDTH / SHORT_HEIGHT
    source_ratio = width / height

    if source_ratio > target_ratio:
        resized = video_clip.resized(height=SHORT_HEIGHT)
        crop_x_center = resized.w / 2
        return resized.cropped(
            x_center=crop_x_center,
            width=SHORT_WIDTH,
            height=SHORT_HEIGHT,
        )

    resized = video_clip.resized(width=SHORT_WIDTH)
    crop_y_center = resized.h / 2
    return resized.cropped(
        y_center=crop_y_center,
        width=SHORT_WIDTH,
        height=SHORT_HEIGHT,
    )


def _make_caption_clip(text, start, duration):
    """Create a readable centered caption for one script line."""
    try:
        text_clip = TextClip(
            text=text,
            font_size=78,
            color="white",
            stroke_color="black",
            stroke_width=4,
            method="caption",
            size=(940, None),
            text_align="center",
        )
    except TypeError:
        text_clip = TextClip(
            text,
            fontsize=78,
            color="white",
            stroke_color="black",
            stroke_width=4,
            method="caption",
            size=(940, None),
            align="center",
        )

    return (
        text_clip.with_start(start)
        .with_duration(duration)
        .with_position(("center", "center"))
    )


def make_short_video(background_path, voice_path, script_lines, topic):
    """Create a 1080x1920 MP4 Short with voiceover and large captions."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(char if char.isalnum() else "_" for char in topic).strip("_")
    output_path = project_path(f"{OUTPUT_DIR}/{safe_topic or 'short'}_{timestamp}.mp4")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    video_clip = VideoFileClip(background_path)
    audio_clip = AudioFileClip(voice_path)

    duration = min(MAX_DURATION_SECONDS, audio_clip.duration, video_clip.duration)
    if duration <= 0:
        video_clip.close()
        audio_clip.close()
        raise ValueError("Background video or audio has invalid duration.")

    background = _fit_to_vertical(video_clip.subclipped(0, duration)).with_duration(duration)
    dim_overlay = ColorClip(
        size=(SHORT_WIDTH, SHORT_HEIGHT),
        color=(0, 0, 0),
    ).with_opacity(0.25).with_duration(duration)

    clean_lines = [str(line).strip() for line in script_lines if str(line).strip()]
    if not clean_lines:
        video_clip.close()
        audio_clip.close()
        raise ValueError("Cannot create captions because the script is empty.")

    line_duration = duration / len(clean_lines)
    captions = [
        _make_caption_clip(line, index * line_duration, line_duration)
        for index, line in enumerate(clean_lines)
    ]

    final_audio = audio_clip.subclipped(0, duration)
    final_clip = CompositeVideoClip([background, dim_overlay, *captions], size=(SHORT_WIDTH, SHORT_HEIGHT))
    final_clip = final_clip.with_audio(final_audio).with_duration(duration)

    try:
        final_clip.write_videofile(
            str(output_path),
            fps=30,
            codec="libx264",
            audio_codec="aac",
            threads=4,
        )
    finally:
        final_clip.close()
        final_audio.close()
        audio_clip.close()
        video_clip.close()

    return str(output_path)
