![eyecandy — every shot has a name](docs/screenshots/banner.png)

eyecandy-mcp gives an AI assistant the vocabulary of the moving image. It is an MCP server over a local library of
136 film and video techniques, from dolly zooms and datamoshing to snorricams, slit-scans and step-printing. Ask
"what makes a shot feel disorienting?" and the model searches the library instead of guessing, then records the
examples you teach it. Everything lives in one JSON file on your machine. Nothing is fetched from the web.

`#model-context-protocol` `#mcp-server` `#filmmaking` `#cinematography` `#visual-effects` `#creative-tools` `#claude` `#local-first`

[![license](https://img.shields.io/badge/license-MIT-000000?style=flat-square&labelColor=ffffff)](LICENSE)
[![python](https://img.shields.io/badge/python-3.10%2B-000000?style=flat-square&labelColor=ffffff)](pyproject.toml)
[![mcp](https://img.shields.io/badge/mcp%20sdk-2.3-000000?style=flat-square&labelColor=ffffff)](https://github.com/modelcontextprotocol/python-sdk)
[![techniques](https://img.shields.io/badge/techniques-136-000000?style=flat-square&labelColor=ffffff)](src/eyecandy_mcp/data/techniques.json)
[![network](https://img.shields.io/badge/network-none-000000?style=flat-square&labelColor=ffffff)](#limitations)

## The Problem

A director says "do the Vertigo thing" and an editor knows what they mean. A language model often doesn't. It mixes
up a dolly and a zoom, invents names, or describes a technique without naming it, which makes the answer impossible
to search. [Eyecandy](https://eyecannndy.com/) solved this for people with a visual index of named techniques.
eyecandy-mcp puts the same index where an agent can reach it: a fixed list of names and slugs, a short definition
for each, categories, tags, links between related techniques, and room for real examples.

## Mechanism

```
                ┌──────────── read ────────────┐
 techniques ──▶ │ list · search · get · random │ ──▶  markdown for the model
   .json        │ categories                   │      json for programs
     ▲          └──────────────────────────────┘
     │          ┌──────────── write ───────────┐
     └───────── │ save technique · add example │  ◀── what you teach it
     atomic     └──────────────────────────────┘
```

The server loads `techniques.json` and reloads it whenever the file changes on disk, so manual edits show up
without a restart. Search ranks results: every query word must appear somewhere in a technique, and matches in the
name or an alias outrank matches in tags, which outrank matches in descriptions and examples. Writes go to a
temporary file that then replaces the original, so a crash mid-save cannot leave half a library. A lookup that finds
nothing returns the closest names, so the model can correct itself.

## In Use

A real call to `eyecandy_search_techniques` with `query="focus"`:

```
# Search: focus

Showing 1–4 of 4.

- **Shallow Focus** (`focal-focus`, Lens & Optics): A narrow depth of field that isolates the subject against a blurred background. — _bokeh, depth of field_
- **Focal shift** (`focal-shift`, Lens & Optics): Focus racks from one subject to another during the shot. — _rack focus, pull focus_
- **Split Diopter** (`split-diopter`, Lens & Optics): A half-lens that keeps a near and a far subject in focus at once. — _deep focus, diopter_
- **Tilt Shift** (`tilt-shift`, Lens & Optics): Selective focus that makes real scenes look like miniatures. — _miniature, selective focus_
```

A typo is answered with suggestions rather than a bare failure:

```
eyecandy_get_technique("dolly zom")
→ No technique matches 'dolly zom'. Did you mean: Dolly Zoom (`dolly-zoom`), Dolly (`dolly-shot`)?
```

## Tools

| tool | what it does | writes |
|---|---|---|
| `eyecandy_list_categories` | the 10 categories and how many techniques each holds | – |
| `eyecandy_list_techniques` | browse, filter by category, sort by name, category or example count, paginate | – |
| `eyecandy_search_techniques` | ranked keyword search over names, aliases, tags, descriptions and examples | – |
| `eyecandy_get_technique` | full record by slug, name or alias, with related techniques and examples | – |
| `eyecandy_random_technique` | one to ten random picks, optionally from one category | – |
| `eyecandy_save_technique` | create a technique, or change the fields you pass | yes |
| `eyecandy_add_example` | add a work that uses the technique: title, creator, year, link, notes | yes |

Read tools take `response_format`: `markdown` (default) or `json`. Results stay under 25,000 characters and say
which offset to ask for next.

**Categories:** Camera Movement · Angle & Framing · Lens & Optics · Editing & Transitions · Time & Speed ·
VFX & Compositing · Light & Color · Animation & Craft · Style & Aesthetic · Format & Subject

## Install

```bash
git clone https://github.com/Sebastianrodaaa/eyecandy-mcp && cd eyecandy-mcp
uv sync
uv run python scripts/smoke.py          # starts the server, calls all seven tools, writes only to a temp copy
```

```bash
claude mcp add eyecandy -- uv run --directory "$PWD" eyecandy-mcp       # Claude Code
```

Claude Desktop, in `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "eyecandy": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/eyecandy-mcp", "eyecandy-mcp"],
      "env": { "EYECANDY_DATA_PATH": "/optional/path/to/your/techniques.json" }
    }
  }
}
```

Leave out `env` to use the bundled library. Point `EYECANDY_DATA_PATH` at your own copy to keep your examples apart
from the repository.

**Rebuild the bundled data and the banner.**

```bash
uv run python scripts/build_seed.py                  # rewrites src/eyecandy_mcp/data/techniques.json
uv run --with pillow python scripts/banner.py        # rewrites docs/screenshots/banner.png
```

`evaluation.xml` holds ten read-only questions, each answer checked against the bundled data, for measuring how
well a model uses the tools.

## Limitations

- **The definitions are mine.** Names and slugs follow the Eyecandy index, and each record links to its page there.
  The definitions, categories, tags and links between techniques are original short summaries. A few names, such as
  Conveyor and Shadow Box, are best guesses at what the site means.
- **No examples ship.** The library starts empty of examples. They are what you add.
- **No live sync.** eyecannndy.com blocks automated clients, and this project does not try to get around that. New
  techniques on the site will not appear here until someone adds them.
- **Search is lexical.** It matches words, not meaning. "Disorienting" finds Camera Roll and Snorricam through
  their tags, but "vertiginous" finds nothing, even though the Dolly Zoom is tagged "vertigo".
- **Rebuilding overwrites.** `scripts/build_seed.py` replaces the bundled file, including edits made through the
  tools. Keep your own library in a separate file.

## The Name

Eyecandy is the library this one follows. The banner pairs two early machines for seeing. On the left is Dürer's
*Draughtsman Drawing a Lute* (1525), a string and a frame used to turn a solid object into a picture. On the right
is Muybridge's *The Horse in Motion* (1878), the photo sequence that settled whether a galloping horse ever lifts all
four feet off the ground, and one of the experiments that led to cinema.

## Inspirations

- [Eyecandy](https://eyecannndy.com/), the visual technique library by Jacobi, which this project follows by name
  and links to throughout. eyecandy-mcp is unofficial and not affiliated with it.
- The [Model Context Protocol](https://modelcontextprotocol.io) and its Python SDK.

## License

MIT, see [LICENSE](LICENSE). The banner art and fonts are credited in [NOTICE.md](NOTICE.md).
