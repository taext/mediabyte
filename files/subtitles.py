"""Search timestamped SRT and WebVTT subtitle cues."""

from html import unescape
from pathlib import Path
import re

from .dl2 import find_subtitles


START_TIME = re.compile(r"^(?:(\d+):)?(\d{2}):(\d{2})[.,]\d{3}\s+-->")


def matching_times(video_id, keyword, min_interval, language, subtitle_file):
    pattern = re.compile(keyword, re.IGNORECASE)
    path = Path(subtitle_file) if subtitle_file is not None else find_subtitles(video_id, language)
    matches = set()
    for block in re.split(r"\n[ \t]*\n", path.read_text(encoding="utf-8-sig")):
        lines = block.splitlines()
        for index, line in enumerate(lines[:2]):
            timestamp = START_TIME.match(line)
            if timestamp:
                caption = unescape(re.sub(r"<[^>]*>", "", " ".join(lines[index + 1:])))
                if pattern.search(caption):
                    hours, minutes, seconds = (int(value or 0) for value in timestamp.groups())
                    matches.add(hours * 3600 + minutes * 60 + seconds)
                break

    previous = None
    for start in sorted(matches):
        if previous is None or start - previous >= min_interval:
            yield start
        previous = start
