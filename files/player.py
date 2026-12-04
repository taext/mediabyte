"""Launch MPV with playback bounds scoped to each playlist entry."""

from itertools import groupby
import json
import os
from pathlib import Path
import re
import subprocess


def play(entries, full_screen=False, *, youtube=False, sponsorblock=False):
    command = ["mpv"]
    if full_screen:
        command.append("--fullscreen")

    if youtube:
        screen = _screen_resolution()
        if screen:
            width, height = screen
            bounds = f"[width<={width}][height<={height}]"
            command.extend((
                f"--ytdl-format=bv*{bounds}+ba/b{bounds}",
                "--script-opts-append=ytdl_hook-all_formats=no",
            ))

    media = []
    use_clip_script = False
    playlist_items = 0
    for (url, bounded), group in groupby(
        entries, key=lambda entry: (entry[0], youtube and _bounded_clip(entry))
    ):
        if not url or url.startswith("-"):
            raise ValueError("MPV requires a media URL")
        clips = list(group)
        if bounded and len(clips) > 1:
            playlist_items += 1
            ranges = ";".join(f"{start}:{end}" for _, start, end in clips)
            media.extend((
                "--{", f"--start={clips[0][1]}",
                f"--script-opts-append=mediabyte-clips={ranges}", url, "--}",
            ))
            use_clip_script = True
        else:
            playlist_items += len(clips)
            for _, start, end in clips:
                media.append("--{")
                if start is not None and start != "":
                    media.append(f"--start={start}")
                if end is not None and end != "":
                    media.append(f"--end={end}")
                media.extend((url, "--}"))

    sponsorblock = youtube and sponsorblock
    if sponsorblock:
        command.append("--script-opts-append=mediabyte-sponsorblock=yes")

    if use_clip_script or sponsorblock:
        script = Path(__file__).with_name("mpv_clips.lua")
        command.append(f"--script={script}")

    if youtube and playlist_items > 1:
        script = Path(__file__).with_name("mpv_preload.lua")
        command.append(f"--script={script}")

    if not media:
        raise ValueError("No media to play")
    try:
        return subprocess.Popen(command + media)
    except FileNotFoundError as error:
        raise RuntimeError("Install MPV and make sure mpv is on PATH") from error


def _screen_resolution():
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "").split(":")
    if "KDE" in desktop:
        try:
            result = subprocess.check_output(
                ["kscreen-doctor", "-j"], stderr=subprocess.DEVNULL, text=True, timeout=1
            )
            outputs = sorted(json.loads(result)["outputs"], key=lambda output: output.get("priority", 1))
            for output in outputs:
                if not output.get("enabled") or not output.get("connected"):
                    continue
                for mode in output["modes"]:
                    if mode["id"] == output["currentModeId"]:
                        width, height = mode["size"]["width"], mode["size"]["height"]
                        if output.get("rotation") in (2, 8):
                            return height, width
                        return width, height
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            pass

    if os.environ.get("XDG_SESSION_TYPE") == "x11":
        try:
            result = subprocess.check_output(
                ["xrandr", "--current"], stderr=subprocess.DEVNULL, text=True, timeout=1
            )
            screens = re.findall(r"^\S+ connected (primary )?(\d+)x(\d+)[+-]", result, re.MULTILINE)
            if screens:
                _, width, height = next((screen for screen in screens if screen[0]), screens[0])
                return int(width), int(height)
        except (OSError, subprocess.SubprocessError):
            pass

    return None


def _bounded_clip(entry):
    _, start, end = entry
    return isinstance(start, (int, float)) and isinstance(end, (int, float)) and 0 <= start < end


def youtube_entry(video):
    url = f"https://www.youtube.com/watch?v={video.youtube_hash}"
    return url, getattr(video, "time_start", None), getattr(video, "time_end", None)


def play_youtube(video, full_screen=False, *, sponsorblock=False):
    """Play a YouTube video or clip in MPV."""
    return play(
        [youtube_entry(video)], full_screen=full_screen, youtube=True, sponsorblock=sponsorblock
    )
