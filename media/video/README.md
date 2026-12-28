# Video

`communication/` holds the script, its timing and the data of the video on communication. The
scenes are in `src/ecmedia/manim_*.py`, one module for each section.

## Install

Manim is not a dependency of the project, and `task check` passes without it. It needs:

1. LaTeX with `amsmath` and `babel`, and `dvisvgm`, from your system. On Fedora:
   `sudo dnf install texlive-scheme-basic texlive-babel-english texlive-dvisvgm`.
2. `conda`, then `task video:install`. This puts Manim and Cairo into `build/manim-env`.
3. The font Noto Sans, for the captions.

## Build

| Command | What it does |
|---|---|
| `task video:manim` | Draws every scene that changed, and joins them. Everything below goes to `build/video/` |
| `task video:manim -- --quality preview` | The same at 480p, without the captions, for a quick look (about 5 minutes) |
| `task video:voice` | Puts the recorded voice under both films, as `communication-film-voice.mp4` and `communication-film-captions-voice.mp4` |
| `task video:manim -- --part 2 --name part-2` | One of the six parts alone |
| `task video:manim -- --only Lunch` | Draws one scene |

| File | What it is |
|---|---|
| `communication-film.mp4` | The film, 1920 x 1080 at 60 frames a second |
| `communication-film-captions.mp4` | The same with the spoken words in a strip below the picture |
| `communication-film.srt` | The spoken words as subtitles |
| `communication-film-references.txt` | The numbered sources, for the text under the video |
| `communication-film-thumbnail.png` | The picture for the list, 1280 x 720 |

Two scenes are drawn at the same time (`--jobs`), and each needs up to 1 GB of memory.

## Timing

No scene holds a time. A scene waits for a word of the script, and `script.yaml` gives the times:
a sentence lasts as long as its words at 2.6 words a second, or as long as its `seconds`. To fit a
recorded voice, write the measured length of each sentence into `seconds` and build again.

The animations were timed for the 2.6 words a second. A quicker voice makes them quicker by as much.

## Voice

`communication/voice.opus` is the whole narration, 20 minutes. The voice is synthetic and copies nobody:
Qwen3-TTS designed it from a description, "a deep baritone American man in his late thirties who is
quietly fascinated by what he explains". It was recorded paragraph by paragraph at its natural speed,
because sound that is slowed down is robotic.

The film and the voice only fit together while the script stays the same. To change a sentence, record
its paragraph again, cut it into sentences, write their lengths into `seconds`, and run
`python -m ecmedia.film_voice join <folder of the sentences>`.

## References

`communication/references.yaml` has the sources in the order in which the film cites them, and the
words at which the small number appears in the corner. A source out of order stops the build.

## Checks while it draws

A scene warns when a picture comes late for its word, when nothing moves for more than 7 seconds,
and when text lies on other text or leaves the picture. `STILL`, `LATE` and `EDGE_X` in
`src/ecmedia/manim_kit.py` hold the limits.
