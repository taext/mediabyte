"""Play a Mediabyte reference or Mixtape oneliner in MPV."""

import argparse
import sys

from .lib import Convert
from .yota import Cue, Mixtape, Sample, Yota


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "omm", nargs="?", help="OMM oneliner, or '-' to read one from stdin"
    )
    parser.add_argument("--fullscreen", action="store_true", help="Start MPV in fullscreen")
    parser.add_argument("--sponsorblock", action="store_true", help="Skip reported sponsor segments")
    args = parser.parse_args(argv)

    reference = args.omm
    if reference in (None, "-"):
        if reference is None and sys.stdin.isatty():
            parser.error("provide an OMM reference or pipe one through stdin")
        reference = sys.stdin.read()
    reference = reference.strip()
    if len(reference.splitlines()) != 1:
        parser.error("provide one OMM reference or Mixtape oneliner")

    try:
        media = Convert.omm(reference, remember=False)
        if not isinstance(media, (Yota, Sample, Cue, Mixtape)):
            parser.error("expected a Yota, Cue, Sample, or YouTube Mixtape")
        process = media.mpv(full_screen=args.fullscreen, sponsorblock=args.sponsorblock)
        return process.wait()
    except (ValueError, RuntimeError, OSError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
