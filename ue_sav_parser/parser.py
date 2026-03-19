import json
import typing

from .header import parse_savegame_header
from .models import JSON, ParseResult
from .properties import parse_properties
from .reader import Reader


def load_class_dump(path: str) -> dict[str, dict[str, typing.Any]]:
    """Load a dumper-7 ClassesInfo.json and return a class name to properties map."""
    with open(path, encoding="utf-8") as f:
        data: JSON = json.load(f)

    class_map: dict[str, dict[str, typing.Any]] = {}

    if isinstance(data, list):
        class_entries: list[typing.Any] = data
    elif isinstance(data, dict):
        class_entries = [data]
    else:
        return class_map

    for entry in class_entries:
        if not isinstance(entry, dict):
            continue

        entry = typing.cast(dict[str, JSON], entry)

        for class_name, items in entry.items():
            if not isinstance(items, list):
                continue
            props: dict[str, typing.Any] = {}
            for item in items:
                if not isinstance(item, dict):
                    continue
                for k, v in item.items():
                    if not k.startswith("__"):
                        props[k] = v
            class_map[class_name] = props

    return class_map


def _class_name_from_path(path: str) -> str:
    """Extract the short class name from a UE object path.

    '/Script/Project.UPMSaveLogin' -> 'UPMSaveLogin'
    """
    if "." in path:
        return path.split(".")[-1]
    return path


def parse_file(
    path: str,
    class_map: dict[str, dict[str, typing.Any]] | None = None,
) -> ParseResult:
    """Parse a .sav file and return a structured result."""
    with open(path, "rb") as f:
        data = f.read()

    header, payload_offset = parse_savegame_header(data)

    class_props: dict[str, typing.Any] | None = None
    if class_map:
        class_name = _class_name_from_path(header.savegame_class_name)
        class_props = class_map.get(class_name)

    payload = parse_properties(Reader(data[payload_offset:]), class_props=class_props)

    return ParseResult(
        file=path,
        file_size=len(data),
        header=header,
        payload=payload,
        payload_offset=payload_offset,
        payload_size=len(data) - payload_offset,
    )
