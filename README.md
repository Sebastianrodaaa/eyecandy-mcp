<!-- README structure based on https://github.com/othneildrew/Best-README-Template -->
<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![MIT License][license-shield]][license-url]



<!-- PROJECT LOGO -->
<br />
<div align="center">
  <h3 align="center">eyecandy-mcp</h3>

  <p align="center">
    An MCP server that gives Claude and other AI assistants a searchable library of visual techniques: camera moves, edits, lens tricks, VFX and styles.
    <br />
    <a href="#usage"><strong>See the tools »</strong></a>
    <br />
    <br />
    <a href="https://github.com/Sebastianrodaaa/eyecandy-mcp/issues/new?labels=bug">Report Bug</a>
    &middot;
    <a href="https://github.com/Sebastianrodaaa/eyecandy-mcp/issues/new?labels=enhancement">Request Feature</a>
  </p>
</div>



<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#the-data">The Data</a></li>
    <li><a href="#development">Development</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>



<!-- ABOUT THE PROJECT -->
## About The Project

[Eyecandy](https://eyecannndy.com/) is a visual library of film and video techniques, such as dolly zooms, datamoshing, bullet time and snorricams. This project is an [MCP](https://modelcontextprotocol.io) server that brings that vocabulary into your AI assistant, so you can ask things like:

* *"What techniques make a scene feel disorienting?"*
* *"Give me three random lens tricks for a music video."*
* *"What's the difference between a dolly zoom and a crash zoom?"*
* *"Add Vertigo (Hitchcock, 1958) as an example of the dolly zoom."*

The server runs entirely on **local data**: a JSON file on your machine that ships with 136 techniques and grows as you add your own techniques and examples. It never contacts eyecannndy.com.

> **Not affiliated with Eyecandy.** This is an unofficial companion project. Technique names and slugs follow the Eyecandy index, and every technique links back to its page on the site. All descriptions, categories and tags are original summaries written for this project.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



### Built With

* [![Python][Python-shield]][Python-url]
* [![MCP][MCP-shield]][MCP-url]
* [![Pydantic][Pydantic-shield]][Pydantic-url]
* [![uv][uv-shield]][uv-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- GETTING STARTED -->
## Getting Started

### Prerequisites

* [uv](https://docs.astral.sh/uv/), which installs Python 3.10+ and the dependencies for you
  ```sh
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### Installation

1. Clone the repo
   ```sh
   git clone https://github.com/Sebastianrodaaa/eyecandy-mcp.git
   cd eyecandy-mcp
   ```
2. Install dependencies
   ```sh
   uv sync
   ```
3. Register the server with your MCP client.

   **Claude Code**
   ```sh
   claude mcp add eyecandy -- uv run --directory /absolute/path/to/eyecandy-mcp eyecandy-mcp
   ```

   **Claude Desktop** (`claude_desktop_config.json`)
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
   Leave out `env` to use the bundled data.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- USAGE EXAMPLES -->
## Usage

| Tool | What it does |
|---|---|
| `eyecandy_list_categories` | Lists the 10 categories and how many techniques each has |
| `eyecandy_list_techniques` | Browses techniques, with an optional category filter, sorting and pagination |
| `eyecandy_search_techniques` | Searches names, aliases, tags, descriptions and examples by keyword, best matches first |
| `eyecandy_get_technique` | Returns full detail by slug, name or alias, and suggests close matches on a typo |
| `eyecandy_random_technique` | Picks random techniques for inspiration |
| `eyecandy_save_technique` | Creates a technique or updates its fields *(writes the data file)* |
| `eyecandy_add_example` | Records a real-world example: title, creator, year, url and notes *(writes the data file)* |

Read tools accept `response_format`: `markdown` (the default, easy to read) or `json` (structured).

**Categories:** Camera Movement · Angle & Framing · Lens & Optics · Editing & Transitions · Time & Speed · VFX & Compositing · Light & Color · Animation & Craft · Style & Aesthetic · Format & Subject

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- DATA -->
## The Data

* **Default:** the server reads `src/eyecandy_mcp/data/techniques.json`, generated by `scripts/build_seed.py`.
* **Your own file:** set `EYECANDY_DATA_PATH`. The server reloads the file whenever it changes on disk, and the write tools save to it safely.
* **Shape:**
  ```json
  {
    "version": 1,
    "categories": { "lens-optics": "Lens & Optics" },
    "techniques": [{
      "slug": "dolly-zoom",
      "name": "Dolly Zoom",
      "category": "lens-optics",
      "description": "The camera dollies while the lens zooms the opposite way...",
      "tags": ["vertigo", "zoom"],
      "aliases": ["zolly"],
      "related": ["dolly-shot", "zoom-in"],
      "examples": [{ "title": "Vertigo", "creator": "Alfred Hitchcock", "year": 1958 }],
      "url": "https://eyecannndy.com/technique/dolly-zoom"
    }]
  }
  ```

Running `scripts/build_seed.py` again overwrites the bundled file, including any edits made through the tools.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- DEVELOPMENT -->
## Development

```sh
uv run python scripts/smoke.py      # exercises every tool; writes go to a temp copy
npx @modelcontextprotocol/inspector uv run eyecandy-mcp   # interactive UI (needs Node)
```

`evaluation.xml` holds 10 read-only questions, with answers taken from the bundled data, for testing how well a model uses the tools.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- ROADMAP -->
## Roadmap

- [x] Search, browse and detail tools
- [x] Write tools for techniques and examples
- [x] Smoke test and evaluation set
- [ ] Curated examples for every technique
- [ ] Streamable HTTP transport for remote use
- [ ] Import from CSV / spreadsheet
- [ ] Publish to PyPI so it runs with `uvx eyecandy-mcp`

See the [open issues](https://github.com/Sebastianrodaaa/eyecandy-mcp/issues) for a full list of proposed features (and known issues).

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTRIBUTING -->
## Contributing

Contributions are welcome, especially better descriptions and real-world examples.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

To change the bundled data, edit `scripts/build_seed.py` and regenerate, rather than editing the JSON by hand. Run the smoke test before opening a PR.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- LICENSE -->
## License

Distributed under the MIT License. See `LICENSE` for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTACT -->
## Contact

Sebastian Roda: [@Sebastianrodaaa](https://github.com/Sebastianrodaaa)

Project Link: [https://github.com/Sebastianrodaaa/eyecandy-mcp](https://github.com/Sebastianrodaaa/eyecandy-mcp)

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

* [Eyecandy](https://eyecannndy.com/): the visual technique library that inspired this project
* [Model Context Protocol](https://modelcontextprotocol.io)
* [Best-README-Template](https://github.com/othneildrew/Best-README-Template)
* [Img Shields](https://shields.io)

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- MARKDOWN LINKS & IMAGES -->
[contributors-shield]: https://img.shields.io/github/contributors/Sebastianrodaaa/eyecandy-mcp.svg?style=for-the-badge
[contributors-url]: https://github.com/Sebastianrodaaa/eyecandy-mcp/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/Sebastianrodaaa/eyecandy-mcp.svg?style=for-the-badge
[forks-url]: https://github.com/Sebastianrodaaa/eyecandy-mcp/network/members
[stars-shield]: https://img.shields.io/github/stars/Sebastianrodaaa/eyecandy-mcp.svg?style=for-the-badge
[stars-url]: https://github.com/Sebastianrodaaa/eyecandy-mcp/stargazers
[issues-shield]: https://img.shields.io/github/issues/Sebastianrodaaa/eyecandy-mcp.svg?style=for-the-badge
[issues-url]: https://github.com/Sebastianrodaaa/eyecandy-mcp/issues
[license-shield]: https://img.shields.io/github/license/Sebastianrodaaa/eyecandy-mcp.svg?style=for-the-badge
[license-url]: https://github.com/Sebastianrodaaa/eyecandy-mcp/blob/main/LICENSE
[Python-shield]: https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white
[Python-url]: https://www.python.org/
[MCP-shield]: https://img.shields.io/badge/MCP_SDK_v2-000000?style=for-the-badge&logo=anthropic&logoColor=white
[MCP-url]: https://github.com/modelcontextprotocol/python-sdk
[Pydantic-shield]: https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white
[Pydantic-url]: https://docs.pydantic.dev/
[uv-shield]: https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge&logo=uv&logoColor=white
[uv-url]: https://docs.astral.sh/uv/
