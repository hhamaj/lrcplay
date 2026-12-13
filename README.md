# lrcplay

> **Not:** Bu proje büyük ölçüde **vibecode** ile, yani bir yapay zekâ asistanıyla (Claude) konuşarak yazıldı.
> Kod satır satır elle yazılmadı ve kapsamlı biçimde denetlenmedi. Kendi sorumluluğunuzda kullanın.
> *(This project was largely vibe-coded with an AI assistant and has not been thoroughly reviewed. Use at your own risk.)*

Terminal music player with **karaoke-style synced lyrics**. One Python file, no pip dependencies.
Needs `ffplay`/`ffprobe` (ffmpeg) and `pactl` (PipeWire/PulseAudio, for volume).

    lrcplay [music-dir]        # default: ~/Music

## Features
- Lyrics from [LRCLIB](https://lrclib.net), cached in `~/.cache/lrcplay/`. Word-level timing when LRCLIB has it
  (the `lyricsfile` field), line timing otherwise, character-weighted estimate as a last resort.
- Candidate matching/ranking, the drift check against the entry's own LRC (word-timed lyrics that are more than
  1 s off lose to the LRC) and `[offset:]` support follow [sonora](https://github.com/sonorahq/sonora).
- Position comes from ffplay's own audio clock (its status line), not a wall-clock guess.
- Mouse: click a lyric line to jump there, click the progress/volume bars, click a track, wheel = volume.
- Fullscreen layout (`f`) with a toggleable track list (`Tab`); lyric styles (`v`): normal / big word / big phrase,
  drawn with half-block bitmap glyphs (Geist ExtraBold, Turkish letters included).
- Per-stream volume through PipeWire (`+`/`-`/`m`), remembered. Per-track lyric nudge (`[` / `]`, 0.1 s).

## Keys
`space` pause · `n`/`p` track · `←`/`→` ±5 s · `+`/`-` volume · `m` mute · `f` fullscreen · `v` lyric style ·
`Tab` list · `j`/`k`/`Enter` select/play · `s` shuffle · `[`/`]` lyric sync · `?` help (fullscreen) · `q` quit

## Status bar (mangobar)
`mangobar/` has a `custom/lyrics` module showing the current line. `lrcplay` writes it to
`$XDG_RUNTIME_DIR/lrcplay/bar` and sends `SIGRTMIN+12` on every change. It only signals processes that have
installed a handler for that signal (an unhandled realtime signal would kill the bar).

## Font
`tools/genfont.py` regenerates the embedded glyph table (`FONT_BLOB`) from any TTF using ffmpeg's `drawtext`.
