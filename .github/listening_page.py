"""Write the listening page of GitHub Pages into a folder that holds the Opus
file of every arrangement in audio/: one player a piece, in the order of
their names, titled as in the gallery of README.md. pages.yml downloads the
files from a release and runs it from the root of the repository:

    python3 .github/listening_page.py site v0.1.0
"""
import html
import re
import sys
from pathlib import Path

REPOSITORY = "https://github.com/aljazmc/fluidsynth-scripts"
COMPOSERS = {"beethoven": "Ludwig van Beethoven", "holst": "Gustav Holst"}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>fluidsynth-scripts: listen</title>
<style>
  body {{ margin: 0 auto; max-width: 44rem; padding: 1rem; background: #0d0b1a; color: #e8e6f3;
         font-family: system-ui, sans-serif; line-height: 1.5; }}
  a {{ color: #00e5ff; }}
  h1 {{ color: #ff2bd6; }}
  section {{ margin: 1.5rem 0; }}
  h2 {{ font-size: 1.1rem; margin: 0; }}
  p.by {{ margin: 0 0 0.4rem; color: #a9a4c9; }}
  audio {{ width: 100%; }}
</style>
</head>
<body>
<h1>fluidsynth-scripts</h1>
<p>Classical music in the public domain, written as text, played by
FluidSynth with the FluidR3_GM soundfont and mastered to -16 LUFS, by the
scripts of <a href="{repository}">fluidsynth-scripts</a>
<a href="{repository}/releases/tag/{tag}">{tag}</a>. Each piece is the
<code>opus</code> export of its project.</p>
{pieces}
</body>
</html>
"""

PIECE = """<section>
<h2>{title}</h2>
<p class="by">{composer} · <a href="audio/{file}">{file}</a></p>
<audio controls preload="none" src="audio/{file}"></audio>
</section>"""


def titles(readme):
    """The titles of the gallery of the README by file name, e.g.
    holst-the-planets-01-mars-the-bringer-of-war: Mars, the Bringer of War."""
    return {stem: title for title, stem in
            re.findall(r"\[([^\]\[]+)\]\(gallery/([^)/]+)\.mp4\)", readme)}


def main(folder, tag):
    site = Path(folder)
    files = sorted((site / "audio").glob("*.opus"))
    if not files:
        sys.exit(f"no Opus files in {site / 'audio'}")
    names = titles(Path("README.md").read_text(encoding="utf-8"))
    pieces = []
    for path in files:
        composer = COMPOSERS.get(path.stem.split("-", 1)[0], "")
        pieces.append(PIECE.format(title=html.escape(names.get(path.stem, path.stem)),
                                   composer=html.escape(composer),
                                   file=html.escape(path.name)))
    (site / "index.html").write_text(
        PAGE.format(repository=REPOSITORY, tag=html.escape(tag), pieces="\n".join(pieces)),
        encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: listening_page.py <folder> <tag>")
    main(sys.argv[1], sys.argv[2])
