from prompt_toolkit import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import HSplit, Window
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl
from prompt_toolkit.styles import Style

from desfr.markdown import find_matches

def interactive_search(content, headings):
    matches = []
    selected_index = 0
    window_start = 0

    search_buffer = Buffer()

    def update_matches(_):
        nonlocal matches, selected_index,window_start

        matches = find_matches(content, headings, search_buffer.text)
        selected_index = 0
        window_start = 0

    search_buffer.on_text_changed += update_matches

    def render_results():
        result = []

        if not search_buffer.text:
            return [("", "Start typing to search...")]

        if not matches:
            return [("", "No matches found")]

        total = len(matches)

        start = window_start # we'll render max 5 results in the window at once
        end = min(total, start+5)

        for index in range(start, end):
            match = matches[index]

            marker = "> " if index == selected_index else " "
            style = "class:selected" if index == selected_index else ""

            section = match["section_number"] or "No section"
            title = match["section_title"] or "Untitled"

            result.append((
                style,
                f"{marker}[{index+1}/{total}] Section {section} | {title} | Line {match['line']}\n"
            ))

            result.append((style, f"    {match['text']}\n\n"))

        return result

    bindings = KeyBindings()

    @bindings.add("up")
    def previous_match(event):
        nonlocal selected_index, window_start
        if matches:
            selected_index = (selected_index-1) % len(matches)

            if selected_index < window_start:
                window_start = selected_index
            elif selected_index >= window_start+5:
                window_start = max(0, len(matches)-5)

    @bindings.add("down")
    def next_match(event):
        nonlocal selected_index, window_start
        if matches:
            selected_index = (selected_index + 1) % len(matches)

            if selected_index >= window_start+5:
                window_start = selected_index-4
            elif selected_index < window_start:
                window_start = 0

    @bindings.add("enter")
    def select_match(event):
        event.app.exit(
            result = matches[selected_index] if matches else None
        )

    @bindings.add("escape")
    def exit_search(event):
        event.app.exit(result=None)

    search_window = Window(
        BufferControl(buffer=search_buffer),
        height=1
    )

    results_window = Window(
        FormattedTextControl(render_results),
        wrap_lines=True
    )

    layout = Layout(
        HSplit([
            Window(FormattedTextControl("Search:")),
            search_window,
            Window(FormattedTextControl("")),
            results_window,
            Window(FormattedTextControl("↑↓ Navigate | Enter Jump | Esc Close")),
        ]),
        focused_element=search_window
    )

    style = Style.from_dict({
        "selected": "bold reverse",
    })

    app = Application(
        layout = layout,
        key_bindings=bindings,
        style = style,
        full_screen=False
    )

    return app.run()
