"""Copy the notebooks and the small derived results from the working folder into this repository, and check
them before the first push. Nothing in the working folder is changed.

Run it from inside the cloned repository:

    python prepare_repo.py --src /path/to/working/folder --paper1-only     # release v1.0: notebooks 01-10
    python prepare_repo.py --src /path/to/working/folder                   # release v2.0: notebooks 01-15

It copies
  * notebooks NN_*.ipynb (NN = 01..10, or 01..15) to the repository root,
  * small result files (CSV, JSON, TXT, PDF, PNG, SVG, XLSX; at most --max-mb each) from results/<NN_...>/,
    skipping cached probabilities and per-run Boruta files,
  * sample lists, splits, QC flags and gene categories from data/processed/ to supplementary_data/,
  * fonts/*.ttf,
then fills the notebook table in README.md with the real file names and reports anything to check by hand:
large files, absolute paths, possible secrets.
"""
import argparse
import re
import shutil
from pathlib import Path

KEEP_SUFFIX = {".csv", ".json", ".txt", ".tsv", ".pdf", ".png", ".svg", ".xlsx", ".md"}
SKIP_DIRS = {"probas", "runs", "cache", ".ipynb_checkpoints"}
SKIP_DIR_PREFIX = ("runs_",)
PROCESSED_KEEP = ["tumour_samples.csv", "normal_samples.csv", "splits.csv", "genes.csv",
                  "cohort_summary.csv", "early_stage_candidates.csv", "batch_r2.csv"]
SECRET_PATTERNS = {
    "absolute home path": r"/home/[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+|[A-Z]:\\\\Users\\\\",
    "GitHub token": r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}",
    "AWS key": r"AKIA[0-9A-Z]{16}",
    "password or token assignment": r"(?i)(password|passwd|api[_-]?key|secret|token)\s*[=:]\s*['\"][^'\"]{6,}",
}
PAPER_OF = {f"{n:02d}": ("1, 2" if n in (1, 2, 6, 7) else "1") for n in range(1, 11)}
PAPER_OF.update({f"{n:02d}": "2" for n in range(11, 16)})


def size_mb(p):
    return p.stat().st_size / 1e6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="working folder that holds the notebooks, data/ and results/")
    ap.add_argument("--dst", default=".", help="the cloned repository (default: current folder)")
    ap.add_argument("--paper1-only", action="store_true", help="copy notebooks 01-10 only (release v1.0)")
    ap.add_argument("--max-mb", type=float, default=20.0, help="largest result file to copy, in MB")
    a = ap.parse_args()
    src, dst = Path(a.src).resolve(), Path(a.dst).resolve()
    last = 10 if a.paper1_only else 15
    numbers = [f"{n:02d}" for n in range(1, last + 1)]
    report = {"missing notebooks": [], "several notebooks with one number": [], "skipped (too large)": [],
              "large notebooks (> 10 MB, GitHub may not render them)": [], "to check by hand": []}

    # 1. notebooks
    names = {}
    for nn in numbers:
        found = sorted(p for p in src.glob(f"{nn}_*.ipynb"))
        if not found:
            report["missing notebooks"].append(nn)
            continue
        if len(found) > 1:
            report["several notebooks with one number"].append(", ".join(p.name for p in found))
        nb = found[0]
        shutil.copy2(nb, dst / nb.name)
        names[nn] = nb.name
        if size_mb(nb) > 10:
            report["large notebooks (> 10 MB, GitHub may not render them)"].append(f"{nb.name} ({size_mb(nb):.1f} MB)")

    # 2. results of the selected notebooks
    n_res = 0
    for d in sorted((src / "results").glob("*")):
        if not d.is_dir():
            continue
        m = re.match(r"(\d\d)_", d.name)
        if m and m.group(1) not in numbers:
            continue
        if not m and a.paper1_only and "paper2" in d.name:
            continue
        for f in d.rglob("*"):
            rel = f.relative_to(src)
            if not f.is_file() or f.suffix.lower() not in KEEP_SUFFIX:
                continue
            if any(part in SKIP_DIRS or part.startswith(SKIP_DIR_PREFIX) for part in rel.parts):
                continue
            if size_mb(f) > a.max_mb:
                report["skipped (too large)"].append(f"{rel} ({size_mb(f):.1f} MB)")
                continue
            out = dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, out)
            n_res += 1

    # 3. supplementary data and fonts
    sup = dst / "supplementary_data"
    sup.mkdir(exist_ok=True)
    for name in PROCESSED_KEEP:
        f = src / "data" / "processed" / name
        if f.exists():
            if size_mb(f) > a.max_mb:
                report["skipped (too large)"].append(f"data/processed/{name} ({size_mb(f):.1f} MB)")
            else:
                shutil.copy2(f, sup / name)
    fonts = sorted((src / "fonts").glob("*.ttf")) if (src / "fonts").exists() else []
    if fonts:
        (dst / "fonts").mkdir(exist_ok=True)
        for f in fonts:
            shutil.copy2(f, dst / "fonts" / f.name)

    # 4. README notebook table with the real file names
    readme = dst / "README.md"
    if readme.exists() and names:
        text = readme.read_text(encoding="utf-8")
        for nn, name in names.items():
            text = text.replace(f"`{nn}_*.ipynb`", f"[`{name}`]({name})")
        if a.paper1_only:      # rows for notebooks 11-15 arrive with release v2.0
            text = "\n".join(l for l in text.split("\n") if not re.match(r"\| 1[1-5] \|", l))
        readme.write_text(text, encoding="utf-8")

    # 5. checks on everything that will be committed
    for f in dst.rglob("*"):
        if not f.is_file() or ".git" in f.parts or f.name == "prepare_repo.py":
            continue
        if size_mb(f) > 50:
            report["to check by hand"].append(f"{f.relative_to(dst)} is {size_mb(f):.0f} MB (GitHub limit 100 MB)")
        if f.suffix in {".ipynb", ".py", ".txt", ".json", ".md", ".csv"} and size_mb(f) < 50:
            text = f.read_text(encoding="utf-8", errors="ignore")
            for what, pat in SECRET_PATTERNS.items():
                hits = sorted(set(m.group(0)[:60] for m in re.finditer(pat, text)))
                if hits:
                    report["to check by hand"].append(f"{f.relative_to(dst)}: {what}: {', '.join(hits[:3])}")

    print(f"copied {len(names)} notebooks and {n_res} result files into {dst}")
    for k, v in report.items():
        if v:
            print(f"\n{k}:")
            for x in v:
                print("  ", x)
    if not any(report.values()):
        print("no problems found")


if __name__ == "__main__":
    main()
