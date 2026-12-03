"""Search YouTube subtitles and print the matching clip URLs."""

import argparse

from .lib import Convert


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("youtube_url")
    parser.add_argument("keyword")
    parser.add_argument("clip_length", type=int, nargs="?", default=10)
    parser.add_argument("--language", default="en")
    parser.add_argument("--subtitle-file")
    args = parser.parse_args()
    video = Convert.omm(args.youtube_url, remember=False)
    for clip in video.srt_search(
        args.keyword, clip_length=args.clip_length,
        language=args.language, subtitle_file=args.subtitle_file,
    ):
        print(clip.url)


if __name__ == "__main__":
    main()
