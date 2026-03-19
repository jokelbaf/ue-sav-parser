import typing
from dataclasses import dataclass, field

type JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None


@dataclass
class EngineVersion:
    """Serialized FEngineVersion."""

    major: int
    minor: int
    patch: int
    changelist: int
    branch: str


@dataclass
class CustomVersion:
    """An entry in the custom version table."""

    key: str | None
    version: int
    friendly_name: str | None = None
    enum_tag: int | None = None


@dataclass
class SaveGameHeader:
    """Parsed FSaveGameHeader."""

    file_type_tag: str
    file_type_tag_valid: bool
    savegame_file_version: int
    savegame_class_name: str
    package_file_ue4_version: int | None = None
    saved_engine_version: EngineVersion | None = None
    custom_version_format: int | None = None
    custom_versions: list[CustomVersion] = field(default_factory=list[CustomVersion])


@dataclass
class PropertyTag:
    """Metadata tag for a serialized UE property."""

    name: str
    type: str
    size: int
    array_index: int
    struct_name: str | None = None
    struct_guid: str | None = None
    bool_val: int | None = None
    enum_name: str | None = None
    inner_type: str | None = None
    value_type: str | None = None
    has_property_guid: int | None = None
    property_guid: str | None = None


@dataclass
class ParseResult:
    """Parsed .sav file."""

    file: str
    file_size: int
    header: SaveGameHeader
    payload: dict[str, typing.Any]
    payload_offset: int
    payload_size: int
