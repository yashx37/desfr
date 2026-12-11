from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.key_binding import KeyBindings
from desfr.markdown import find_matches

def interactive_search(content, headings):
    matches = []
    selected_index = 0

    bindings = KeyBindings()

    @bindings.add("escape")
    def exit_search(event):
        event.app.exit(result=None)

    session = PromptSession()

    query = session.prompt(
        "Search: ", 
        key_bindings = bindings
    )

    if query:
        matches = find_matches(content, headings, query)
        print(f"\nFound {len(matches)} matching lines")

    return query