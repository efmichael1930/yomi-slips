# Slip renderer

Builds Yomi slips for the Telegram channel. Every number on a slip comes from the engine chat's published feed; nothing is estimated here.

Setup (any fresh workspace):

    pip install --break-system-packages cairosvg
    mkdir -p ~/.fonts && cp tools/fonts/*.ttf ~/.fonts/ && fc-cache -f

Render:

    python3 tools/render.py - out.png slip.json

Slip types: `single` (The Call, The Long Shot), `acca` (The Combo), `list` (The Board), `nothing`, `guide`, `record`.
After the game add `result: {won, text}` and per-leg `score`/`won`; add `"sticker": "tools/assets/character-called-it.png"` and `result.lines` on a win to show the character.

Fonts: Bricolage Grotesque and IBM Plex Mono, both under the SIL Open Font License.
