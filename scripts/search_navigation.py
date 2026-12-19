"""Build search-result page labels from each publication's existing owners."""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "assets/search-labels.html"


def render_search_navigation(page_kinds: dict[str, str]) -> str:
    for route, label in page_kinds.items():
        path = PurePosixPath(route)
        if (path.is_absolute() or ".." in path.parts or "\\" in route
                or path.as_posix() != route or path.suffix != ".html"
                or not isinstance(label, str) or not label.strip()):
            raise ValueError(f"invalid search page label: {route!r}")
    # The map is embedded, so labels need no network request. Escape the script
    # delimiter even if a future owner introduces markup in a label.
    data = json.dumps(page_kinds, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c")
    return ('<!-- Generated page-role labels; not claim support or release status. -->\n'
            '<script type="application/json" id="asi-search-page-kinds">'
            + data + '</script>\n' + TEMPLATE.read_text(encoding="utf-8"))


def reference_route(structure: dict) -> dict:
    """Group destinations without changing original numbers or evidence records."""
    rows = [c for part in structure["parts"] for c in part["chapters"]]
    keys = {c["id"]: Path(c["file"]).stem for c in rows}
    if len(set(keys.values())) != len(rows):
        raise ValueError("Duplicate technical chapter ID or destination")
    main = [keys[c["id"]] for c in rows if c["publication"]["visibility"] == "main_book"]
    collections = {"deployment_profile": "Deployment profiles",
                   "research_dossier": "Research dossiers",
                   "generated_back_matter": "Research agenda"}
    groups = {name: [] for name in collections.values()}
    children = {key: [] for key in main}
    for c in rows:
        pub, key = c["publication"], keys[c["id"]]
        role = pub["visibility"]
        if role == "technical_detail":
            children[keys[pub["parent_id"]]].append(key)
        elif role != "main_book":
            groups[collections[role]].append(key)
    titles = {}
    ids = list(keys)
    for pair in structure.get("reference_pairs", []):
        i = ids.index(pair["lead"])
        a, b = keys[pair["lead"]], keys[pair["followup"]]
        if (a not in children or b not in children or a in titles or children[b]
                or ids[i + 1:i + 2] != [pair["followup"]]
                or rows[i]["human_reader_unit_id"] != rows[i+1]["human_reader_unit_id"]):
            raise ValueError(f"Invalid reference pair {a} / {b}")
        del children[b]
        titles[a] = pair["title"]
        children[a].insert(0, b)
    return dict(main=children, titles=titles, groups=groups)


def render_reference_route(structure: dict) -> str:
    if not structure.get("reference_pairs"):
        return ""
    data = json.dumps(reference_route(structure), ensure_ascii=False).replace("<", "\\u003c")
    return '<script type="application/json" id="asi-reference-route">' + data + '</script>\n'
