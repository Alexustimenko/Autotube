"""Create an English voiceover from the generated script."""

from gtts import gTTS

from config import VOICE_DIR, project_path


def make_voice(script_lines):
    """Generate voice.mp3 with gTTS and return its path."""
    text = " ".join(str(line).strip() for line in script_lines if str(line).strip())
    if not text:
        raise ValueError("Cannot create voiceover because the script is empty.")

    output_path = project_path(f"{VOICE_DIR}/voice.mp3")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    tts = gTTS(text=text, lang="en")
    tts.save(str(output_path))

    return str(output_path)
