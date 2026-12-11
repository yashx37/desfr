import re

def extract_headings(content):
    headings = []
    document_title_found = False
    code_fence = None

    for line_number, line in enumerate(content.splitlines(), start=1):

        fence_match = re.match(r"^\s*(`{3,}|~{3,})", line)

        if fence_match:
            marker = fence_match.group(1)

            if code_fence is None:
                code_fence = marker
            elif marker[0] == code_fence[0] and len(marker) >= len(code_fence):
                if re.match(r"^\s*(`{3,}|~{3,})\s*$", line):
                    code_fence = None
            continue

        if code_fence is not None:
            continue


        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)

        if match:
            level = len(match.group(1))
            title = match.group(2)

            if level == 1 and not document_title_found:
                document_title_found = True
                continue

            title = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", title)

            headings.append({
                "level": level-1,
                "title": title,
                "line": line_number
            })
    
    return headings

def number_headings(headings):
    counters = [0] * 6

    for heading in headings:
        level = heading["level"]
        counters[level-1] += 1

        for i in range(level, 6):
            counters[i] = 0

        heading["number"] = ".".join(str(counters[i]) for i in range(level))

    return headings

def extract_section(content, headings, section_number):
    target = next( 
        (h for h in headings if h["number"] == section_number), None
        )

    if target is None:
        return None

    lines = content.splitlines()

    start = target["line"]-1
    end = len(lines)

    for heading in headings:
        if heading["line"] <= target["line"]:
            continue

        if heading["level"] <= target["level"]:
            end = heading["line"]-1
            break

    return "\n".join(lines[start:end])

def get_adjacent_section(headings, current_section, direction):
    if not headings:
        return

    section_numbers = [ h["number"] for h in headings]

    if current_section not in section_numbers:
        return headings[0] if direction == "next" else headings[-1]

    current_index = section_numbers.index(current_section)
    next_index = current_index + (1 if direction == "next" else -1)

    if next_index < 0 or next_index >= len(headings):
        return None

    return headings[next_index]

def get_section_progress(headings, section_number):
    for index, heading in enumerate(headings):
        if heading["number"] == section_number:
            return index+1 , len(headings)

    return None

def find_matches(content, headings, query):
    if not query:
        return []
    lines =  content.splitlines()
    matches = []

    heading_index = 0
    current_heading = None

    for line_number, line in enumerate(lines, start=1):

        while(heading_index < len(headings) and headings[heading_index]["line"] <= line_number):
            current_heading = headings[heading_index]
            heading_index += 1

        spans = [
            (match.start(), match.end()) for match in re.finditer(re.escape(query), line, re.IGNORECASE)
        ]

        if spans:
            matches.append({
                "line": line_number,
                "text": line,
                "section_number": current_heading["number"] if current_heading else None,
                "section_title": current_heading["title"] if current_heading else None,
                "spans": spans
            })

    return matches