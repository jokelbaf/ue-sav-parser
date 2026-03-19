# ue-sav-parser

Parse Unreal Engine 4.25 `.sav` files from the command line or as a Python library.

## Installation

```sh
pip install git+https://github.com/jokelbaf/ue-sav-parser.git
```

Or with [uv](https://github.com/astral-sh/uv):

```sh
uv add https://github.com/jokelbaf/ue-sav-parser.git
```

## CLI

```sh
# Parse all .sav files in a directory
ue-sav-parser /path/to/SaveGames/

# Parse a single file
ue-sav-parser PlayerData.sav

# Write JSON output to a file
ue-sav-parser /path/to/SaveGames/ --out parsed.json

# Provide a dumper-7 ClassesInfo.json for richer property type hints
ue-sav-parser /path/to/SaveGames/ --classes ClassesInfo.json
```

## Library

```python
from ue_sav_parser import parse_file

result = parse_file("PlayerData.sav")
print(result.header.savegame_class_name)
print(result.header.saved_engine_version)

for name, prop in result.payload.items():
    print(f"{name}: {prop['value']}")
```

Loading a class dump for type hints:

```python
from ue_sav_parser import parse_file
from ue_sav_parser.parser import _load_class_dump

class_map = _load_class_dump("ClassesInfo.json")
result = parse_file("PlayerData.sav", class_map=class_map)
```

## Output format

Each parsed file is returned as a `ParseResult` dataclass. The CLI serializes these to a JSON array. Top-level structure per file:

```json
{
  "file": "PlayerData.sav",
  "file_size": 1234,
  "payload_offset": 128,
  "payload_size": 1106,
  "header": {
    "file_type_tag": "0x53415647",
    "file_type_tag_valid": true,
    "savegame_file_version": 3,
    "savegame_class_name": "/Script/Project.UPlayerSaveData",
    "package_file_ue4_version": 522,
    "saved_engine_version": {
      "major": 4, "minor": 25, "patch": 0,
      "changelist": 12345678, "branch": "++UE4+Release-4.25"
    },
    "custom_version_format": 3,
    "custom_versions": [{ "key": "...", "version": 42 }]
  },
  "payload": {
    "Score": {
      "info": { "type": "IntProperty", "size": 4, "array_index": 0 },
      "value": 42
    }
  }
}
```

Struct properties and unrecognized types fall back to `{"raw_hex": "..."}`.

## Format reference

The implementation follows the UE 4.25 binary serialization format:

- `Engine/Source/Runtime/Engine/Private/GameplayStatics.cpp` — `FSaveGameHeader`
- `Engine/Source/Runtime/Core/Public/Serialization/CustomVersion.h` — `ECustomVersionSerializationFormat`
- `Engine/Source/Runtime/Core/Private/Misc/EngineVersion.cpp` — `FEngineVersion`
- `Engine/Source/Runtime/Core/Public/Serialization/Formatters/BinaryArchiveFormatter.h`

## License

The project is licensed under the GNU General Public License v3.0. See [LICENSE](./LICENSE) for details.
