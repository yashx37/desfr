from pathlib import Path
from desfr.markdown import find_matches
from desfr.selector import interactive_select
from desfr.file_search import discover_files, search_files

def interactive_search(content, headings):

    def search_fn(document, query):
        return find_matches(document, headings, query)

    def display_fn(match):
        section = match["section_number"] or "No section"
        title = match["section_title"] or "Untitled"

        return (
            f"Section {section} | Line {match['line']}\n"
            f"  {match['text']}"
        )

    return interactive_select(
        items=content,
        search_fn=search_fn,
        display_fn=display_fn,
        placeholder="Start typing to search..."
    )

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