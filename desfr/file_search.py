import os
from pathlib import Path
from desfr.search import interactive_select

DEFAULT_EXCLUDES = {
    ".git",
    "__pycache__",
    "node_modules",
    ".tox",
    ".mypy_cache",
    ".ruff_cache",
    "build",
    "dist",
    "target",
    "out"
}

def is_virtual_environment(path):
    return (
        (path / "pyvenv.cfg").is_file()
        or (path / "conda-meta").is_dir()
    )

def discover_files(root, exclude=None):
    root = Path(root).resolve()
    excluded = DEFAULT_EXCLUDES | {
        name.casefold() for name in (exclude or [])
    }

    discovered = []

    for current_dir, dirs, files in os.walk(root):
        current_path = Path(current_dir)

        dirs[:] = [
            directory for directory in dirs
            if not
            directory.startswith(".") and directory.casefold()
            not in excluded and
            not is_virtual_environment(current_path / directory)
        ]

        for filename in files:
            if filename.startswith("."):
                continue

            file_path = current_path / filename

            if file_path.suffix.lower() == ".md":
                discovered.append(file_path)
    
    return sorted(
        discovered,
        key=lambda path: str(path.relative_to(root)).casefold()
    )

def search_files(files, query, root):
    if not query:
        return []

    query = query.casefold()

    return [
        file_path
        for file_path in files
        if query in str(file_path.relative_to(root)).casefold()
    ]

def interactive_file_search(root, exclude=None):
    root = Path(root).resolve()
    files = discover_files(root, exclude)

    def search_fn(items, query):
        return search_files(items, query, root)

    def display_fn(file_path):
        return str(file_path.relative_to(root))

    return interactive_select(
        items=files,
        search_fn=search_fn,
        display_fn=display_fn,
        placeholder="Type to find a file..."
    )