from pathlib import Path
import re

source = Path("switch.txt")
destination = Path("cleaned.txt")

text = source.read_text()
lines = text.splitlines(keepends=True)

case_re = re.compile(r"^\s*(case\b.*|default\s*:)")


def get_helper_arguments(body):
    """Return the top-level arguments of the first attackPlayerHelper call."""
    text = "".join(body)
    match = re.search(r"\battackPlayerHelper\s*\(", text)
    if not match:
        return None

    args = []
    start = match.end()
    depth = 0
    in_string = False
    quote = None

    for pos in range(start, len(text)):
        char = text[pos]

        if in_string:
            if char == quote and (pos == 0 or text[pos - 1] != "\\"):
                in_string = False
            continue

        if char in ("'", '"'):
            in_string = True
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            if depth == 0:
                args.append(text[start:pos].strip())
                return args
            depth -= 1
        elif char == "," and depth == 0:
            args.append(text[start:pos].strip())
            start = pos + 1

    return None


output = []
i = 0

while i < len(lines):
    if not case_re.match(lines[i]):
        output.append(lines[i])
        i += 1
        continue

    # Keep the case label.
    output.append(lines[i])
    i += 1

    # Collect this case body.
    body = []
    while i < len(lines) and not case_re.match(lines[i]) and lines[i].strip() != "}":
        body.append(lines[i])
        i += 1

    args = get_helper_arguments(body)

    if args and len(args) >= 2:
        if len(args) >= 3:
            output.append(f"            cout << {args[2]};\n")
        output.append(f"            return {args[1]};\n")
    else:
        output.append("            return 0;\n")

destination.write_text("".join(output))
