# desfr

A dead simple command-line file reader.

## Installation

```bash
pip install desfr
```

## Usage

### Read a file

Read a text file:

```bash
desfr read filename.txt
```

Read and render a Markdown file:

```bash
desfr read filename.md
```

You can also provide an absolute path:

```bash
desfr read /path/to/filename.txt
desfr read /path/to/filename.md
```

### Navigate a Markdown document

Start a reading session:

```bash
desfr enter filename.md
```

Display the document's table of contents:

```bash
desfr toc
```

Jump to a specific section:

```bash
desfr show 1
desfr show 1.1
```

Navigate between sections:

```bash
desfr next
desfr prev
```

Close the active reading session:

```bash
desfr exit
```

### Search within a document

Search interactively within the active document:

```bash
desfr find
```

- Type to search through the document.
- Use `↑` and `↓` to navigate matching results.
- Press `Enter` to jump to the selected result's section.
- Press `Esc` to close the search.

## Supported file formats

Currently supports:

- `.txt` — plain text files
- `.md` — Markdown files