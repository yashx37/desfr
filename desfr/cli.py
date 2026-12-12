import argparse
from pathlib import Path
from rich.console import Console
from rich.markdown import Markdown
from desfr.session import save_session, load_session, clear_session, update_current_section
from desfr.markdown import extract_headings, number_headings, extract_section, get_adjacent_section, get_section_progress
from desfr.search import interactive_search, interactive_file_search

def main():
    parser = argparse.ArgumentParser(
          description="A dead simple file reader in CLI"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    read_parser = subparsers.add_parser("read", help="Read a file")
    read_parser.add_argument("filename")

    enter_parser = subparsers.add_parser("enter", help="Open a markdown document session")
    enter_parser.add_argument("filename")

    toc_parser = subparsers.add_parser("toc", help="Display the active document's Table of Contents")

    show_parser = subparsers.add_parser("show", help="Display a section of the active document")
    show_parser.add_argument("section", help="Section number, e.g. 1 or 1.1 of any nesting level")

    exit_parser = subparsers.add_parser("exit", help="Close the active document section")

    next_parser = subparsers.add_parser("next", help="Navigate to the next section")

    prev_parser = subparsers.add_parser("prev", help="Navigate to the previous section")

    find_parser = subparsers.add_parser(
         "find",
         help="Interactively search the active document"
    )

    look_parser = subparsers.add_parser(
     "look",
     help="Interactively search .md files in current directory"
    )

    look_parser.add_argument(
         "--exclude",
         nargs="+",
         default=[],
         help="Exclude any directory whie searching for files"
    )

    args = parser.parse_args()

    console = Console()

    if args.command == "enter":
         file = Path(args.filename)

         if file.suffix.lower() != ".md":
              parser.error("Only Markdown files are supported")
         if not file.exists():
            parser.error(f"File '{args.filename}' does not exist")
         save_session(file)

         print(f'Entered: {file.resolve()}')

    if args.command == "look":
         selected_file = interactive_file_search(
              Path.cwd(),
              args.exclude
         )

         if selected_file is None:
              return

         save_session(selected_file)
         print(f"Entered: {selected_file.resolve()}")

    if args.command == "toc":
        session = load_session()

        current_section = session.get("current_section") if session else None

        if session is None:
             parser.error("No active document. Enter a file first. Type desfr -h for help.")
        file = Path(session["active_file"])

        if not file.exists():
             parser.error("The active document no longer exists.")

        content = file.read_text(encoding="utf-8")

        headings = extract_headings(content)
        headings = number_headings(headings)

        if not headings:
             print("No Markdown headings found.")
             return

        for heading in headings:
             indent = " " * (heading["level"]-1)

             if heading["number"] == current_section:
                  console.print(f"{indent}[bold green][{heading['number']}] {heading['title']} <- current[/bold green]")
             else:
               console.print(
                    f"{indent}[bold][{heading['number']}][/bold] {heading['title']}"
               )

    if args.command == "show":

         session = load_session()

         if session is None:
              parser.error("No active document. Enter a document first. Type desfr -h")

         file = Path(session["active_file"])

         if not file.exists():
              parser.error("The active document no longer exists")

         content = file.read_text(encoding="utf-8")

         headings = extract_headings(content)
         headings = number_headings(headings)

         section = extract_section(content, headings, args.section)

         if section is not None:
              update_current_section(args.section)
          
         if section is None:
              parser.error(f"Section '{args.section}' not found.")

         current, total = get_section_progress(headings, args.section)

         console.print(f"[dim]Section {current} of {total}[/dim]\n")
         console.print(Markdown(section))
         return

    if args.command in {"next", "prev"}:
         session = load_session()

         if session is None:
              parser.error("No active document. Enter a document session first. Type desfr -h for help.")

         file = Path(session["active_file"])

         if not file.exists():
              parser.error("The active document no longer exists.")

         content = file.read_text(encoding="utf_8")
         headings = number_headings(extract_headings(content))

         direction = args.command
         current_section = session.get("current_section")

         target = get_adjacent_section(headings, current_section, direction)

         if target is None:
              message = "Already at the last section." if direction == "next" else "Already at the start of the document."
              print(message)
              return

         update_current_section(target["number"])
         section = extract_section(content, headings, target["number"])

         console.print(f"[bold][{target['number']}]: {target['title']}[/bold]\n")

         current, total = get_section_progress(headings, target["number"])

         console.print(f"[dim]Section {current} of {total}[/dim]\n")
         console.print(Markdown(section))

         return
          
    if args.command == "exit":
         if load_session() is None:
              print("No active document session.")
              return

         clear_session()
         print("Document session closed.")
         return

    if args.command == "find":
         session = load_session()

         if session is None:
              parser.error("No active document. Enter a document first")

         file = Path(session["active_file"])

         if not file.exists():
               parser.error("The active document no longer exists")

         content = file.read_text(encoding="utf-8")
         headings = number_headings(extract_headings(content))

         selected_match = interactive_search(content, headings)

         if selected_match is None:
              return

         section_number = selected_match["section_number"]

         if section_number is None:
              print(f"No section heading found. Match at line {selected_match['line']}.")
              return
         section = extract_section(content, headings, section_number)

         update_current_section(section_number)

         current, total = get_section_progress(headings, section_number)

         console.print(f"\n[dim]Section {current} of {total}[/dim]\n")
         console.print(Markdown(section))
     

    
    if args.command == "read":
        file = Path(args.filename)
        
        if file.suffix.lower() not in {".txt", ".md"}:
                    parser.error("Error: Only text and markdown files are supported.")
        
        if not file.exists():
            parser.error(f"Error: The File '{args.filename}' does not exist")
            return
        try:   
            content = file.read_text(encoding="utf-8")

            if file.suffix.lower() == ".md":
                 console.print(Markdown(content))
            else:
                print(content, end="")
                
        except OSError as e:
            parser.error(f"Cannot read file: {e}")

    
if __name__ == "__main__":
    main()