"""Build web/catalog.json (and optionally poster frames) for the Mastering Systems page.

The catalog is the one file a website needs: chapters, and for every video its title, one-line story, closing
takeaway, length, file path, and full narration (from script.json). The AMA agent answers from the same text.

    python3 web/build_catalog.py             # catalog only (lengths need the LFS videos pulled: git lfs pull)
    python3 web/build_catalog.py --posters   # also write web/posters/<id>.webp from each video's closing frame
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"


def table_rows(readme: Path) -> dict[int, dict]:
    """Rows of the README's markdown table, keyed by number: title, mp4 path and the 'Story' column if present."""
    rows = {}
    for line in readme.read_text().splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*\[[^\]]+\]\(([^)]+)\)\s*\|\s*([^|]*?)\s*\|", line)
        if m:
            rows[int(m[1])] = {"title": m[2], "path": m[3], "story": m[4]}
    return rows


def duration(mp4: Path) -> float | None:
    if mp4.stat().st_size < 1024:  # an LFS pointer, not the video
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                         capture_output=True, text=True, check=True).stdout
    return round(float(out), 1)


def closing_text(closing: dict) -> str:
    """The all-caps closing card as a sentence: "ONE REQUEST IN, ONE |PR| OUT." -> "One request in, one PR out." """
    text = " ".join(closing.get("lines", [])).replace("|", "")
    if not text.isupper():
        return text
    text = re.sub(r"(^|[.!?] )(\w)", lambda m: m[1] + m[2].upper(), text.lower())
    return re.sub(r"\b(pr|id|api)\b", lambda m: m[1].upper(), text)


def video_entry(vid: str, folder: Path, row: dict, old: dict) -> dict:
    script = json.loads((folder / "script.json").read_text())
    mp4 = folder / Path(row["path"]).name
    secs = duration(mp4) or old.get(vid, {}).get("seconds")
    return {
        "id": vid,
        "title": row["title"],
        "story": row["story"],
        "takeaway": closing_text(script.get("closing", {})),
        "seconds": secs,
        "file": str(mp4.relative_to(ROOT)),
        "poster": f"posters/{vid}.webp",
        "transcript": [" ".join(p["text"] for p in scene["phrases"]) for scene in script["scenes"]],
    }


def poster(mp4: Path, secs: float, out: Path) -> None:
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(secs - 1.2, 0):.2f}", "-i", str(mp4), "-frames:v", "1",
                    "-vf", "scale=640:-2", "-c:v", "libwebp", "-quality", "72", str(out)], check=True)


def main() -> None:
    cfg = json.loads((WEB / "chapters.json").read_text())
    old_path = WEB / "catalog.json"
    old = {v["id"]: v for v in json.loads(old_path.read_text())["videos"]} if old_path.exists() else {}

    rows = table_rows(ROOT / "README.md")
    folders = {int(p.name[:3]): p for p in ROOT.glob("[0-9][0-9][0-9]-*") if p.is_dir()}
    videos = [video_entry(f"{n:03d}", folders[n], rows[n], old) for n in sorted(rows)]

    bonus = cfg["bonus"]
    brows = table_rows(ROOT / bonus["dir"] / "README.md")
    bfolders = {int(p.name[:3]): p for p in (ROOT / bonus["dir"]).glob("[0-9][0-9][0-9]-*")}
    for n in sorted(brows):
        brows[n]["story"] = ""
        videos.append(video_entry(f"f{n:02d}", bfolders[n], brows[n], old))

    chapters = [{**{k: c[k] for k in ("id", "title", "blurb")}, "videos": [f"{n:03d}" for n in c["videos"]]}
                for c in cfg["chapters"]]
    chapters.append({"id": bonus["id"], "title": bonus["title"], "blurb": bonus["blurb"],
                     "videos": [v["id"] for v in videos if v["id"].startswith("f")]})

    listed = [v for c in chapters for v in c["videos"]]
    assert sorted(listed) == sorted(v["id"] for v in videos), "every video must be in exactly one chapter"

    if "--posters" in sys.argv:
        for v in videos:
            poster(ROOT / v["file"], v["seconds"], WEB / v["poster"])

    catalog = {"title": cfg["title"], "chapters": chapters, "videos": videos}
    old_path.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n")
    total = sum(v["seconds"] or 0 for v in videos)
    print(f"{len(videos)} videos in {len(chapters)} chapters, {total / 60:.0f} min -> {old_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
