"""MCP server for a local copy of the Eyecandy visual technique library.

Reads techniques from a JSON file (EYECANDY_DATA_PATH, or the bundled seed data).
Never contacts eyecannndy.com.
"""

from __future__ import annotations

import difflib
import json
import random
from enum import Enum
from typing import Annotated, Any, Dict, List, Optional

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations
from pydantic import Field

from .store import SLUG_RE, Example, Store, Technique, slugify

CHARACTER_LIMIT = 25_000

mcp = MCPServer("eyecandy_mcp")
store = Store()


class ResponseFormat(str, Enum):
    MARKDOWN = "markdown"
    JSON = "json"


Fmt = Annotated[
    ResponseFormat,
    Field(description="'markdown' for readable text (default), 'json' for structured data"),
]
Limit = Annotated[int, Field(ge=1, le=200, description="Maximum number of techniques to return")]
Offset = Annotated[int, Field(ge=0, description="Number of results to skip, for pagination")]
CategoryFilter = Annotated[
    Optional[str],
    Field(description="Only techniques in this category key, e.g. 'camera-movement'. See eyecandy_list_categories."),
]

READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)


# ---------- helpers ----------

def _check_category(category: Optional[str]) -> None:
    if category is None:
        return
    cats = store.library().categories
    if category not in cats:
        raise ToolError(f"Unknown category '{category}'. Valid categories: {', '.join(sorted(cats))}.")


def _summary(t: Technique) -> Dict[str, Any]:
    return {"slug": t.slug, "name": t.name, "category": t.category, "description": t.description, "tags": t.tags}


def _summary_md(t: Technique, cats: Dict[str, str]) -> str:
    tags = f" — _{', '.join(t.tags)}_" if t.tags else ""
    return f"- **{t.name}** (`{t.slug}`, {cats.get(t.category, t.category)}): {t.description}{tags}"


def _page(items: List[Technique], total: int, offset: int, fmt: ResponseFormat, heading: str,
          extra: Optional[Dict[str, Any]] = None) -> str:
    """Render a page of summaries, shrinking it until it fits CHARACTER_LIMIT."""
    cats = store.library().categories
    while True:
        nxt = offset + len(items)
        more = total > nxt
        if fmt == ResponseFormat.JSON:
            body: Dict[str, Any] = {**(extra or {}), "total": total, "count": len(items), "offset": offset,
                                    "has_more": more, "techniques": [_summary(t) for t in items]}
            if more:
                body["next_offset"] = nxt
            text = json.dumps(body, indent=2, ensure_ascii=False)
        else:
            lines = [f"# {heading}", "",
                     f"Showing {offset + 1 if items else 0}–{nxt} of {total}.", ""]
            lines += [_summary_md(t, cats) for t in items]
            if more:
                lines += ["", f"More results: call again with offset={nxt}."]
            text = "\n".join(lines)
        if len(text) <= CHARACTER_LIMIT or len(items) <= 1:
            return text
        items = items[: max(1, len(items) // 2)]


def _detail(t: Technique, fmt: ResponseFormat) -> str:
    lib = store.library()
    idx = store.by_slug()
    related = [idx[s] for s in t.related if s in idx]
    if fmt == ResponseFormat.JSON:
        d = t.model_dump(exclude_none=True)
        d["category_name"] = lib.categories.get(t.category, t.category)
        d["related"] = [{"slug": r.slug, "name": r.name} for r in related]
        return json.dumps(d, indent=2, ensure_ascii=False)
    lines = [f"# {t.name} (`{t.slug}`)", "",
             f"**Category:** {lib.categories.get(t.category, t.category)}", "", t.description or "_No description._"]
    if t.aliases:
        lines += ["", f"**Also known as:** {', '.join(t.aliases)}"]
    if t.tags:
        lines += ["", f"**Tags:** {', '.join(t.tags)}"]
    if related:
        lines += ["", "**Related:** " + ", ".join(f"{r.name} (`{r.slug}`)" for r in related)]
    lines += ["", f"## Examples ({len(t.examples)})"]
    if t.examples:
        for e in t.examples:
            meta = ", ".join(x for x in [e.creator, str(e.year) if e.year else None] if x)
            line = f"- **{e.title}**" + (f" ({meta})" if meta else "")
            if e.url:
                line += f" — {e.url}"
            if e.notes:
                line += f"\n  {e.notes}"
            lines.append(line)
    else:
        lines.append("_None recorded yet. Add one with eyecandy_add_example._")
    if t.url:
        lines += ["", f"Eyecandy page: {t.url}"]
    return "\n".join(lines)


def _not_found(ref: str) -> str:
    techs = store.library().techniques
    names = {t.name.lower(): t for t in techs} | {t.slug: t for t in techs}
    close = difflib.get_close_matches(ref.strip().lower(), list(names), n=5, cutoff=0.5)
    hint = ""
    if close:
        seen = {names[c].slug: names[c].name for c in close}
        hint = " Did you mean: " + ", ".join(f"{n} (`{s}`)" for s, n in seen.items()) + "?"
    return f"No technique matches '{ref}'.{hint} Use eyecandy_search_techniques to search descriptions and tags."


def _score(t: Technique, terms: List[str], phrase: str) -> int:
    name, slug = t.name.lower(), t.slug
    aliases = [a.lower() for a in t.aliases]
    tags = [x.lower() for x in t.tags]
    desc = t.description.lower()
    ex = " ".join(f"{e.title} {e.creator or ''} {e.notes or ''}" for e in t.examples).lower()
    score = 0
    if phrase in (name, slug) or phrase in aliases:
        score += 100
    elif phrase in name:
        score += 40
    for term in terms:
        hit = 0
        if term in name or term in slug:
            hit = max(hit, 30)
        if any(term in a for a in aliases):
            hit = max(hit, 25)
        if any(term in x for x in tags):
            hit = max(hit, 20)
        if term in desc:
            hit = max(hit, 10)
        if term in ex:
            hit = max(hit, 8)
        if hit == 0:
            return 0  # every term must match somewhere
        score += hit
    return score


# ---------- read tools ----------

@mcp.tool(name="eyecandy_list_categories", title="List Categories", annotations=READ_ONLY, structured_output=False)
def eyecandy_list_categories(response_format: Fmt = ResponseFormat.MARKDOWN) -> str:
    """List the technique categories in the library with how many techniques each has.

    Use the category keys (e.g. 'camera-movement') as the `category` filter in
    eyecandy_list_techniques, eyecandy_search_techniques and eyecandy_random_technique.
    """
    lib = store.library()
    counts: Dict[str, int] = {k: 0 for k in lib.categories}
    for t in lib.techniques:
        counts[t.category] = counts.get(t.category, 0) + 1
    rows = [{"key": k, "name": lib.categories.get(k, k), "count": c} for k, c in counts.items()]
    if response_format == ResponseFormat.JSON:
        return json.dumps({"total_techniques": len(lib.techniques), "categories": rows}, indent=2)
    lines = [f"# Categories ({len(lib.techniques)} techniques)", ""]
    lines += [f"- **{r['name']}** (`{r['key']}`): {r['count']}" for r in rows]
    return "\n".join(lines)


@mcp.tool(name="eyecandy_list_techniques", title="List Techniques", annotations=READ_ONLY, structured_output=False)
def eyecandy_list_techniques(
    category: CategoryFilter = None,
    sort: Annotated[str, Field(pattern="^(name|category|examples)$",
                               description="'name' (A–Z, default), 'category', or 'examples' (most examples first)")] = "name",
    limit: Limit = 50,
    offset: Offset = 0,
    response_format: Fmt = ResponseFormat.MARKDOWN,
) -> str:
    """Browse techniques in the local Eyecandy library, optionally filtered by category.

    Returns slug, name, category, one-line description and tags for each technique, paginated.
    For keyword lookup use eyecandy_search_techniques; for full detail and examples use eyecandy_get_technique.
    Example: list every lens & optics technique -> category='lens-optics'.
    """
    _check_category(category)
    techs = [t for t in store.library().techniques if category is None or t.category == category]
    if sort == "category":
        techs.sort(key=lambda t: (t.category, t.name.lower()))
    elif sort == "examples":
        techs.sort(key=lambda t: (-len(t.examples), t.name.lower()))
    else:
        techs.sort(key=lambda t: t.name.lower())
    heading = f"Techniques in {category}" if category else "Techniques"
    return _page(techs[offset: offset + limit], len(techs), offset, response_format, heading)


@mcp.tool(name="eyecandy_search_techniques", title="Search Techniques", annotations=READ_ONLY, structured_output=False)
def eyecandy_search_techniques(
    query: Annotated[str, Field(min_length=2, max_length=200,
                                description="Words to match in names, aliases, tags, descriptions and examples, e.g. 'drone', 'slow motion', 'wes anderson'")],
    category: CategoryFilter = None,
    limit: Limit = 20,
    offset: Offset = 0,
    response_format: Fmt = ResponseFormat.MARKDOWN,
) -> str:
    """Search the technique library by keyword, best matches first.

    Every word in the query must appear somewhere in a technique (name, slug, alias, tag,
    description or example). Name and alias matches rank above description matches.
    Example: 'focus' finds Focal shift, Shallow Focus, Split Diopter, Tilt Shift.
    """
    _check_category(category)
    phrase = query.strip().lower()
    terms = [w for w in phrase.replace(",", " ").split() if w]
    scored = [(s, t) for t in store.library().techniques
              if (category is None or t.category == category) and (s := _score(t, terms, phrase)) > 0]
    scored.sort(key=lambda st: (-st[0], st[1].name.lower()))
    hits = [t for _, t in scored]
    if not hits:
        return f"No techniques match '{query}'. Try fewer or broader words, or eyecandy_list_categories to browse."
    return _page(hits[offset: offset + limit], len(hits), offset, response_format,
                 f"Search: {query}", extra={"query": query})


@mcp.tool(name="eyecandy_get_technique", title="Get Technique", annotations=READ_ONLY, structured_output=False)
def eyecandy_get_technique(
    technique: Annotated[str, Field(min_length=1, max_length=100,
                                    description="Slug, display name or alias, e.g. 'dolly-zoom', 'Dolly Zoom' or 'vertigo effect'")],
    response_format: Fmt = ResponseFormat.MARKDOWN,
) -> str:
    """Get everything recorded about one technique: description, category, tags, aliases,
    related techniques and examples (title, creator, year, url, notes).

    If nothing matches, the error suggests close names.
    """
    t = store.resolve(technique)
    if t is None:
        raise ToolError(_not_found(technique))
    return _detail(t, response_format)


@mcp.tool(name="eyecandy_random_technique", title="Random Technique",
          annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=False, openWorldHint=False), structured_output=False)
def eyecandy_random_technique(
    category: CategoryFilter = None,
    count: Annotated[int, Field(ge=1, le=10, description="How many distinct techniques to pick")] = 1,
    response_format: Fmt = ResponseFormat.MARKDOWN,
) -> str:
    """Pick random techniques for creative inspiration, optionally within one category."""
    _check_category(category)
    pool = [t for t in store.library().techniques if category is None or t.category == category]
    picks = random.sample(pool, min(count, len(pool)))
    return _page(picks, len(picks), 0, response_format, "Random pick")


# ---------- write tools ----------

@mcp.tool(name="eyecandy_save_technique", title="Create or Update Technique",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=True, openWorldHint=False), structured_output=False)
def eyecandy_save_technique(
    slug: Annotated[str, Field(min_length=1, max_length=80,
                               description="Lowercase hyphenated id, e.g. 'crash-zoom'. An existing slug is updated; a new one is created.")],
    name: Annotated[Optional[str], Field(max_length=100, description="Display name. Required when creating.")] = None,
    category: Annotated[Optional[str], Field(description="Category key. Required when creating.")] = None,
    description: Annotated[Optional[str], Field(max_length=2000, description="One- or two-sentence explanation")] = None,
    tags: Annotated[Optional[List[str]], Field(max_length=30, description="Replaces the tag list")] = None,
    aliases: Annotated[Optional[List[str]], Field(max_length=20, description="Replaces the alias list")] = None,
    related: Annotated[Optional[List[str]], Field(max_length=20, description="Replaces related technique slugs; each must exist")] = None,
) -> str:
    """Create a technique, or update fields of an existing one, in the local data file.

    Only fields you pass are changed; list fields are replaced, not merged. Examples are
    managed with eyecandy_add_example and are kept unchanged here.
    """
    if not SLUG_RE.match(slug):
        raise ToolError(f"Invalid slug '{slug}'. Use lowercase words joined by hyphens, e.g. '{slugify(slug) or 'crash-zoom'}'.")
    _check_category(category)
    lib = store.library().model_copy(deep=True)
    idx = {t.slug: t for t in lib.techniques}
    if related is not None:
        missing = [r for r in related if r not in idx and r != slug]
        if missing:
            raise ToolError(f"Unknown related slugs: {', '.join(missing)}. Look them up with eyecandy_search_techniques.")
    existing = idx.get(slug)
    if existing is None:
        if not name or not category:
            raise ToolError(f"'{slug}' does not exist yet. Pass both name and category to create it.")
        existing = Technique(slug=slug, name=name, category=category)
        lib.techniques.append(existing)
        action = "Created"
    else:
        action = "Updated"
    for field, value in {"name": name, "category": category, "description": description, "tags": tags,
                         "aliases": aliases, "related": related}.items():
        if value is not None:
            setattr(existing, field, value)
    store.save(lib)
    return f"{action} `{slug}`.\n\n" + _detail(existing, ResponseFormat.MARKDOWN)


@mcp.tool(name="eyecandy_add_example", title="Add Example",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False), structured_output=False)
def eyecandy_add_example(
    technique: Annotated[str, Field(min_length=1, max_length=100, description="Slug, name or alias of the technique")],
    title: Annotated[str, Field(min_length=1, max_length=200, description="Work the example comes from, e.g. 'Vertigo'")],
    creator: Annotated[Optional[str], Field(max_length=200, description="Director, artist or studio")] = None,
    year: Annotated[Optional[int], Field(ge=1850, le=2100, description="Release year")] = None,
    url: Annotated[Optional[str], Field(max_length=500, description="Link to the clip or work")] = None,
    notes: Annotated[Optional[str], Field(max_length=1000, description="What to look for, timestamps, etc.")] = None,
) -> str:
    """Record a real-world example of a technique in the local data file.

    Skips the add if the technique already has an example with the same title and creator.
    """
    found = store.resolve(technique)
    if found is None:
        raise ToolError(_not_found(technique))
    lib = store.library().model_copy(deep=True)
    t = next(x for x in lib.techniques if x.slug == found.slug)
    key = (title.strip().lower(), (creator or "").strip().lower())
    if any((e.title.lower(), (e.creator or "").lower()) == key for e in t.examples):
        return f"`{t.slug}` already has the example '{title}'. Nothing changed."
    t.examples.append(Example(title=title.strip(), creator=creator, year=year, url=url, notes=notes))
    store.save(lib)
    return f"Added '{title}' to {t.name} (`{t.slug}`), which now has {len(t.examples)} example(s)."


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
