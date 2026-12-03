"""Find local subtitles or fetch them from YouTube with yt-dlp."""

from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from . import cnf


def find_subtitles(video_id, language):
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Invalid YouTube video ID")
    if not re.fullmatch(r"[A-Za-z0-9-]+", language):
        raise ValueError("Expected a single subtitle language code")

    folders = [Path(cnf.srt_folder_path), Path(__file__).resolve().parents[1] / "srt"]
    for folder in dict.fromkeys(folders):
        for suffix in (f".{language}.srt", f".{language}.vtt"):
            for path in sorted(folder.glob(f"*{video_id}{suffix}")):
                if path.is_file() and (path.name.startswith(video_id + ".")
                                       or path.name.endswith("-" + video_id + suffix)):
                    return path

    cache = next((folder for folder in folders if folder.is_dir()), folders[0])
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=cache) as temp:
        output = Path(temp) / f"{video_id}.{language}.vtt"
        command = [
            "yt-dlp", "--ignore-config", "--no-playlist", "--skip-download",
            "--write-subs", "--write-auto-subs", "--sub-langs", "^" + language + "$",
            "--sub-format", "vtt", "-o", str(Path(temp) / "%(id)s.%(ext)s"),
            "https://www.youtube.com/watch?v=" + video_id,
        ]
        try:
            subprocess.run(command, check=True, capture_output=True, text=True, timeout=90)
        except FileNotFoundError as error:
            raise RuntimeError("Install yt-dlp or provide a local SRT/VTT file") from error
        except subprocess.CalledProcessError as error:
            raise RuntimeError(error.stderr.strip() or "Subtitle download failed") from error
        except subprocess.TimeoutExpired as error:
            raise RuntimeError("Subtitle download timed out") from error

        if not output.is_file():
            raise FileNotFoundError(f"No {language} subtitles found for {video_id}")
        return output.replace(cache / output.name)
