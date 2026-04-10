from typing import Any

WIM_HISTORY_MARKER = "WIM3_History = {"
WHITESPACE = " \t\n\r"
DIGITS = "0123456789"
KEYWORDS = {
    "true": True,
    "false": False,
}


def parse(source: str, i: int) -> tuple[Any, int]:
    while source[i] in WHITESPACE:
        i += 1
    if source[i] == "{":
        return parse_table(source, i)
    if source[i] in "'\"":
        return parse_string_literal(source, i)
    if source[i] in DIGITS:
        return parse_number(source, i)
    for keyword, value in KEYWORDS.items():
        length = len(keyword)
        if source[i : i + length] == keyword:
            return value, i + length
    raise ValueError(f"What is that at {i}: {source[i:i+50]!r}")


def parse_table(source: str, start: int = 0) -> tuple[dict[Any, Any] | list[Any], int]:
    assert source[start] == "{"
    i = start
    i += 1
    table: dict[Any, Any] = {}
    # "assossiative" array or something
    table_is_dictionary = False
    while True:
        i = parse_whitespace(source, i)
        if source[i] == "}":
            break
        if source[i] == "[":
            table_is_dictionary = True
            key, i = parse_string_literal(source, i + 1)
            assert source[i] == "]"
            i = parse_whitespace(source, i + 1)
            assert source[i] == "="
            i = parse_whitespace(source, i + 1)
            value, i = parse(source, i)
            table[key] = value
        else:
            value, i = parse(source, i)
            table[len(table)] = value
        i = parse_whitespace(source, i)
        if source[i] == ",":
            i += 1
    if table_is_dictionary or not table:
        return table, i
    return list(table.values()), i


def parse_string_literal(source: str, start: int = 0) -> tuple[str, int]:
    quote = source[start]
    assert quote in "'\""
    end = start + 1
    while end < len(source) and source[end] != quote:
        end += 1
    return source[start + 1 : end], end + 1


def parse_number(source: str, start: int = 0) -> tuple[int, int]:
    i = start
    while source[i] in "0123456789":
        i += 1
    return int(source[start:i]), i


def parse_whitespace(source: str, start: int) -> int:
    i = start
    while source[i] in WHITESPACE:
        i += 1
    return i


def parse_wim_history(lines: list[str]) -> dict[str, Any]:
    start = next(i for i, line in enumerate(lines) if line == WIM_HISTORY_MARKER)
    end = start + 1
    while lines[end] != "}":
        end += 1
    s = "\n".join(lines[start : end + 1]).split("=", 1)[1].strip()
    return parse(s, 0)[0]


def main() -> None:
    sample_lines = [
        "WIM3_History = {",
        '\t["Somewhere"] = {',
        '\t\t["Player1"] = {',
        '\t\t\t["Player2"] = {',
        "\t\t\t\t{",
        '\t\t\t\t\t["type"] = 1,',
        '\t\t\t\t\t["time"] = 1771777777,',
        '\t\t\t\t\t["from"] = "Tratatat",',
        '\t\t\t\t\t["msg"] = "go there and do that",',
        '\t\t\t\t\t["inbound"] = true,',
        '\t\t\t\t\t["convo"] = "Tratatat",',
        "\t\t\t\t}",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
    ]

    data = parse_wim_history(sample_lines)
    print(data)


if __name__ == "__main__":
    main()
