"""Collect the third-party packages used by a set of Jupyter notebooks and pin their installed versions.

Run it on the server, with the same Python environment the notebooks used, from the folder that holds them:

    python collect_requirements.py                 # every *.ipynb in this folder and its subfolders
    python collect_requirements.py nb01.ipynb nb02.ipynb

It writes requirements.txt (exact versions) and packages_by_notebook.csv (which notebook uses which
package), and prints anything it could not resolve so you can check it by hand.
"""
import ast
import csv
import json
import re
import sys
from importlib import metadata
from pathlib import Path

# import name -> pip package name, where the two differ
PIP_NAME = {
    "sklearn": "scikit-learn", "skimage": "scikit-image", "PIL": "Pillow", "yaml": "PyYAML",
    "cv2": "opencv-python", "bs4": "beautifulsoup4", "dateutil": "python-dateutil",
    "Bio": "biopython", "umap": "umap-learn", "pydeseq2": "pydeseq2", "gseapy": "gseapy",
}
# packages that pandas or matplotlib load without an import statement in the notebook
INDIRECT = {
    r"read_parquet|to_parquet": "pyarrow",
    r"read_excel|to_excel|ExcelWriter|openpyxl": "openpyxl",
    r"xlsxwriter": "XlsxWriter",
    r"read_feather|to_feather": "pyarrow",
    r"tqdm": "tqdm",
}
NOT_PACKAGES = {"IPython", "ipykernel"}          # provided by Jupyter itself


# import name -> module to import when reading __version__ (pip name and import name differ)
IMPORT_NAME = {v: k for k, v in PIP_NAME.items()}


def resolve(mod, pkg_dist):
    """Map an import name to a pip package name; None if it cannot be found in this environment."""
    if mod in PIP_NAME:
        return PIP_NAME[mod]
    if pkg_dist.get(mod):                       # from installed metadata (pip installs)
        return pkg_dist[mod][0]
    try:                                        # import name is often the package name (conda installs)
        metadata.version(mod)
        return mod
    except metadata.PackageNotFoundError:
        pass
    try:                                        # last resort: the module imports and has a version
        m = __import__(mod)
        return mod if getattr(m, "__version__", None) else None
    except Exception:
        return None


def version_of(dist):
    """Installed version of a package, from metadata or from the module's __version__."""
    try:
        return metadata.version(dist)
    except metadata.PackageNotFoundError:
        pass
    try:
        m = __import__(IMPORT_NAME.get(dist, dist).replace("-", "_"))
        return str(getattr(m, "__version__", "")) or None
    except Exception:
        return None


def code_of(nb_path):
    cells = json.loads(Path(nb_path).read_text(encoding="utf-8")).get("cells", [])
    src = []
    for c in cells:
        if c.get("cell_type") == "code":
            text = "".join(c.get("source", []))
            # drop IPython magics and shell lines, which are not valid Python
            text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(("%", "!")))
            src.append(text)
    return src


def imports_in(src):
    mods = set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        # fall back to a simple pattern for cells that do not parse on their own
        for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))", src, re.M):
            mods.add((m.group(1) or m.group(2)).split(".")[0])
        return mods
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            mods.add(node.module.split(".")[0])
    return mods


def main(paths):
    notebooks = [Path(p) for p in paths] or sorted(p for p in Path(".").rglob("*.ipynb")
                                                   if ".ipynb_checkpoints" not in p.parts)
    stdlib = set(sys.stdlib_module_names)
    local = {p.stem for p in Path(".").rglob("*.py")}          # your own helper modules
    pkg_dist = metadata.packages_distributions()               # import name -> distribution(s)
    used, unresolved = {}, set()
    for nb in notebooks:
        for src in code_of(nb):
            for mod in imports_in(src):
                if mod in stdlib or mod in local or mod in NOT_PACKAGES or mod.startswith("_"):
                    continue
                dist = resolve(mod, pkg_dist)
                if dist is None:
                    unresolved.add(mod)
                    continue
                used.setdefault(dist, set()).add(nb.name)
            for pattern, dist in INDIRECT.items():
                if re.search(pattern, src):
                    used.setdefault(dist, set()).add(nb.name)
    pinned, missing = [], []
    for dist in sorted(used, key=str.lower):
        v = version_of(dist)
        if v:
            pinned.append(f"{dist}=={v}")
        else:
            missing.append(dist)
    header = [f"# Python {sys.version.split()[0]}",
              f"# collected from {len(notebooks)} notebooks by collect_requirements.py"]
    Path("requirements.txt").write_text("\n".join(header + pinned) + "\n")
    with open("packages_by_notebook.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["package", "version", "notebooks"])
        for dist in sorted(used, key=str.lower):
            w.writerow([dist, version_of(dist) or "NOT FOUND", "; ".join(sorted(used[dist]))])
    print(f"{len(notebooks)} notebooks, {len(pinned)} packages pinned -> requirements.txt")
    print("\n".join("  " + p for p in pinned))
    if missing:
        print("listed but not installed here (check the environment):", ", ".join(missing))
    if unresolved:
        print("imports not matched to a package (check by hand):", ", ".join(sorted(unresolved)))


if __name__ == "__main__":
    main(sys.argv[1:])
