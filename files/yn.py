"""Search YouTube and return video URLs."""

import re
import subprocess


def return_results(args, count=1):
    """Search YouTube, with an optional result count at the end of the query."""
    query = args.strip()
    count_suffix = re.search(r" (\d{1,2})$", query)
    if count_suffix:
        count = int(count_suffix.group(1))
        query = query[:count_suffix.start()].rstrip()

    if not query:
        raise ValueError("Enter a YouTube search term")
    if not 1 <= count <= 20:
        raise ValueError("YouTube search requires between 1 and 20 results")

    command = [
        "yt-dlp", "--ignore-config", "--flat-playlist", "--skip-download",
        "--socket-timeout", "10", "--print", "%(id)s", "--",
        f"ytsearch{count}:{query}",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=True)
    except FileNotFoundError as error:
        raise RuntimeError("Install yt-dlp and make sure it is on PATH") from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("YouTube search timed out") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(error.stderr.strip() or "YouTube search failed") from error

    video_ids = dict.fromkeys(
        line for line in result.stdout.splitlines()
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", line)
    )
    if not video_ids:
        raise ValueError(f"No YouTube results for {query!r}")

    return [f"https://www.youtube.com/watch?v={video_id}" for video_id in video_ids]
