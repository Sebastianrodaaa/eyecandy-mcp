"""Self-check: starts the server over stdio, calls every tool, exits non-zero on failure.

Write tools run against a temporary copy of the data, so the real file is untouched.
Run: uv run python scripts/smoke.py
"""

import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src" / "eyecandy_mcp" / "data" / "techniques.json"


def text(res) -> str:
    return "".join(c.text for c in res.content if getattr(c, "type", "") == "text")


async def main() -> None:
    tmp = Path(tempfile.mkdtemp()) / "techniques.json"
    shutil.copy(SEED, tmp)
    params = StdioServerParameters(command=sys.executable, args=["-m", "eyecandy_mcp"],
                                   env={"EYECANDY_DATA_PATH": str(tmp)}, cwd=str(ROOT))
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        names = sorted(t.name for t in (await s.list_tools()).tools)
        assert names == sorted([
            "eyecandy_list_categories", "eyecandy_list_techniques", "eyecandy_search_techniques",
            "eyecandy_get_technique", "eyecandy_random_technique", "eyecandy_save_technique",
            "eyecandy_add_example"]), names

        async def call(tool, **args):
            return await s.call_tool(tool, args)

        cats = json.loads(text(await call("eyecandy_list_categories", response_format="json")))
        assert cats["total_techniques"] == 136 and len(cats["categories"]) == 10, cats

        page = json.loads(text(await call("eyecandy_list_techniques", category="lens-optics", limit=5,
                                          response_format="json")))
        assert page["count"] == 5 and page["has_more"] and page["next_offset"] == 5, page

        hits = json.loads(text(await call("eyecandy_search_techniques", query="focus", response_format="json")))
        slugs = [t["slug"] for t in hits["techniques"]]
        assert {"focal-shift", "focal-focus", "split-diopter", "tilt-shift"} <= set(slugs), slugs

        md = text(await call("eyecandy_get_technique", technique="Dolly Zoom"))
        assert "Dolly Zoom" in md and "Related:" in md, md

        bad = await call("eyecandy_get_technique", technique="dolly zom")
        assert bad.is_error and "Did you mean" in text(bad), text(bad)

        bad = await call("eyecandy_list_techniques", category="nope")
        assert bad.is_error and "Valid categories" in text(bad)

        bad = await call("eyecandy_search_techniques", query="x")
        assert bad.is_error, "1-char query should be rejected"

        rnd = json.loads(text(await call("eyecandy_random_technique", count=3, response_format="json")))
        assert rnd["count"] == 3

        # writes
        res = await call("eyecandy_add_example", technique="dolly-zoom", title="Vertigo",
                         creator="Alfred Hitchcock", year=1958)
        assert not res.is_error and "1 example" in text(res), text(res)
        res = await call("eyecandy_add_example", technique="dolly-zoom", title="Vertigo", creator="Alfred Hitchcock")
        assert "Nothing changed" in text(res)
        res = await call("eyecandy_save_technique", slug="dolly-zoom", aliases=["vertigo effect", "zolly"])
        assert not res.is_error
        got = json.loads(text(await call("eyecandy_get_technique", technique="zolly", response_format="json")))
        assert got["slug"] == "dolly-zoom" and got["examples"][0]["year"] == 1958, got
        hits = json.loads(text(await call("eyecandy_search_techniques", query="hitchcock", response_format="json")))
        assert hits["techniques"][0]["slug"] == "dolly-zoom"

        res = await call("eyecandy_save_technique", slug="crash-zoom", name="Crash Zoom",
                         category="lens-optics", description="A very fast zoom in.", related=["zoom-in"])
        assert not res.is_error and "Created" in text(res), text(res)
        bad = await call("eyecandy_save_technique", slug="Bad Slug")
        assert bad.is_error
        bad = await call("eyecandy_save_technique", slug="new-thing")
        assert bad.is_error and "name and category" in text(bad)

        on_disk = json.loads(tmp.read_text())
        assert len(on_disk["techniques"]) == 137

    print("Smoke test passed", file=sys.stderr)


asyncio.run(main())
