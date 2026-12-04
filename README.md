


# Mediabyte 

<br>

Mediabyte is a succinct online media referencing syntax. Think MIDI for online media.

<br>

### Scope
The mediabyte format is
- an open-source online media playlist format
- an online media referencing format 
  - a succinct alternative to the URL format
  - with optional explicit metadata (title, tags, time-codes)
- a simple Mixtape HTML player
- a Python API for hacking with the format
- friendly with Jupyter Notebook

<br>

### Value Proposition

- tag the content of specific YouTube videos
  - e.g. to help discoverability of favourite content
- remix YouTube videos with 1-second precision 
  - e.g. to create a topical mix of clips from a video series
- play a YouTube search directly
- reference, tag and access any online content
  - native Bitly hash support (incl. custom hashes)
- index and remix podcast episodes
  - native MP3 support

<br>




<br>


### .omm Mixtape file

![OMM syntax highlight example](https://v1d.dk/omm/omm_syntax_highlight.jpg)

[link to](https://v1d.dk/omm/mixtape24.omm) the Mixtape file above (Mixtape links can be parsed by the system, copy the link and [try it](http://skillporn.tv/) yourself)

<br>


### The mediabyte tag syntax

1. tags are separated by dots
2. title-case tags are titles
3. YouTube time code tags are such
4. remaining tags are ordinary tags
5. **y.youtubehash** or **b.bitlyhash** is mandatory
6. all other tags are optional

<br>


### The yota objects: Yota, Cue, Sample, Mixtape

1. a yota with no start code is a **Yota** object (the original YouTube video)
2. a yota with a start time code is a **Cue** object (the YouTube video with a start time)
3. a yota with start and end time codes is a **Sample** object (the YouTube video clip)
4. a **Mixtape** is a collection of **Yota**, **Cue**, **Sample**, and **bit** objects



Check out the mediabyte [documentation](https://github.com/taext/mediabyte/blob/master/user_guide/README.md) for details and examples.

<br>

### The bit objects: Link and Mp3 (beta)

1. a **bit.Link** is a bitly link: `b.bitlyhash` (general link support)
2. a **bit** can have title and tags (just like the yota objects)
3. a **bit** can be a yota tag `y.youtubehash.b.bitlyhash` or stand alone
2. a **bit.Mp3** - a **bit.Link** with the tag `mp3` - is a bitly MP3 link (MP3 support)
3. a **bit.Mp3** has 0-2 time codes, yota-style handling and MPV playback
4. a **Mixtape** of **bit.Mp3** (e.g. podcast clips) can be saved to local harddisk as
    - individual **Sample** MP3 files or
    - one combined **Mixtape** MP3 file



<br>


### Project Status

The mediabyte back-end is feature-complete.

The mediabyte syntax is feature-complete.

General interface `omm()` to parse any mediabyte string, Mixtape file or Mixtape link.

Syntax highlighting and `.omm` file association using the contained Atom [package](https://github.com/taext/mediabyte/tree/master/atomSyntaxHighlighting). (beta)

Search YouTube directly and get results in **Mixtape** with `youtube('copenhagen 10')`.

Keyword search using YouTube auto-generated subtitles with `Yota.srt_search` and `Mixtape.srt_search`.

**Mixtape** files [supports](https://github.com/taext/mediabyte/blob/master/user_guide/Demo:%20Mixtape%20Arbitrary%20White-Space.ipynb) arbitrary white-space. (freestyle formatting)

Bitly links. (general link support)

Custom Bitly link support, e.g. `b.sn-704.Security Now`. (a title tag is needed, to be fixed)

MP3 support.

Pip installation `pip install mediabyte`.

Windows 10 support. (beta)

`mediabyte.hash` referencing: `o.diu5ir4jkk3` (full hash) or `omm('o.diu')` (uniquely match).

[Write](https://github.com/taext/mediabyte/blob/master/user_guide/Demo:%20bit.Mp3%20Mixtape%20Cutting.ipynb)  bit.MP3 **Mixtape** chapters to MP3s or splice chapters to single **Mixtape** MP3. (MP3 remixing) (alpha)

[Load](https://github.com/taext/mediabyte/blob/master/user_guide/Demo:%20Online%20.omm%20support.ipynb) online .omm **Mixtape** files.

Search history with `search('podcast')`. (tag, title or mediabyte hash search)

Convert manually saved YouTube .htm file to **Mixtape**.

Convert YouTube Takeout watch history file to **Mixtape**.

Online mediabyte and Mixtape link [player](http://skillporn.tv/).

Online YouTube search to [player](http://skillporn.tv/search).

Native `a.amazonhash` Amazon link support. (alpha)

Stream .m3u8 link support `b.bitlyhash.m3u8`.

Local history search with regex and save filter option.

<br>

Currently the output options are: 

- basic continuous HTML/JavaScript [player](https://v1d.dk/yno/mix22.htm), HTML [Wall-of-TV](https://v1d.dk/yno/mix22_iframe.htm), HTML [links](https://v1d.dk/yno/mix22_html.htm), MPV playback and open in tabs for **Mixtape**

- MPV playback, HTML Iframe and open in tab for **Sample**, **Cue**
  and **Yota**

- MPV playback and open in tab for **bit.Link**

- MPV playback for **bit.Mp3**

- **Mixtape** MP3 or **Sample** MP3s for **bit.Mp3** **Mixtape**

<br>

\* currently Yota-only Mixtapes


<br>


                                        Updated Nov 4th 2019

Use `.mpv()` for desktop playback with MPV on your PATH. YouTube playback also requires `yt-dlp`. The method returns the player process.

Use `.mpv(sponsorblock=True)` on a YouTube video, clip, or mixtape to skip sponsor segments reported to SponsorBlock. The flag defaults to `False`. The lookup sends the YouTube video ID to SponsorBlock using `curl`. Playback continues if the lookup fails or finds no segments. YouTube-served ads and browser playback are outside the scope of this feature.

Call `.sponsorblock()` on a `Yota`, `Cue`, or `Sample` to get a `Mixtape` with reported sponsor segments removed from the source interval. A cue starts at its timestamp and runs to the end of the video. A sample uses its start and end times. Sponsor cuts round outward to whole seconds for OMM compatibility and stay within the source interval. If no sponsor segments overlap, the mixtape contains the original item.

Use `video.chapters(sponsorblock=True)` to cut sponsor segments while keeping chapter titles and order. The remaining clips keep their chapter title, and fully covered chapters are omitted.

### Playing OMM from the terminal

From the repository root, pass a Yota, Cue, Sample, or Mixtape oneliner to MPV.

```sh
python -m files.mpv_cli 'y.Sx9zG7wa4FA.10s.20s..y.Sx9zG7wa4FA.30s'
rg -I -- 'søgeord' oneliners.txt | head -n 1 | python -m files.mpv_cli
```

Use `--fullscreen` for fullscreen playback or `--sponsorblock` to skip reported sponsor segments.

### Editing OMM in Helix

From the repository root, open a mixtape with the OMM syntax highlighting enabled.

```sh
.helix/omm mixtapes/mixtape_tutorial.omm
```

The launcher needs Helix and a C compiler (`cc`). It builds the bundled Tree-sitter parser on first use and after parser updates. Helix recognizes `.omm` files and uses `#` for line comments. The highlighting covers media and `o.<hash>` references, time codes, titles, tags, and the `..` separator.

The project uses the `dark-synthwave` theme.
