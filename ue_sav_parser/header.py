from .models import CustomVersion, EngineVersion, SaveGameHeader
from .reader import Reader

UE4_SAVEGAME_FILE_TYPE_TAG = 0x53415647  # "sAvG"


def read_guid(reader: Reader) -> str:
    """Read a FGuid and return it formatted as a hyphenated hex string."""
    a = reader.read_u32()
    b = reader.read_u32()
    c = reader.read_u32()
    d = reader.read_u32()
    return f"{a:08X}-{b >> 16:04X}-{b & 0xFFFF:04X}-{c >> 16:04X}-{c & 0xFFFF:04X}{d:08X}"


def _read_engine_version(reader: Reader) -> EngineVersion:
    """Read a serialized FEngineVersion."""
    return EngineVersion(
        major=reader.read_u16(),
        minor=reader.read_u16(),
        patch=reader.read_u16(),
        changelist=reader.read_u32(),
        branch=reader.read_fstring(),
    )


def _read_custom_versions(reader: Reader, fmt: int) -> list[CustomVersion]:
    """Read the custom version table for the given serialization format."""
    versions: list[CustomVersion] = []
    match fmt:
        case 3:  # Optimized
            count = reader.read_i32()
            for _ in range(count):
                versions.append(CustomVersion(key=read_guid(reader), version=reader.read_i32()))
        case 1:  # Guids (deprecated)
            count = reader.read_i32()
            for _ in range(count):
                versions.append(
                    CustomVersion(
                        key=read_guid(reader),
                        version=reader.read_i32(),
                        friendly_name=reader.read_fstring(),
                    )
                )
        case 2:  # Enums (deprecated)
            count = reader.read_i32()
            for _ in range(count):
                versions.append(
                    CustomVersion(key=None, version=reader.read_i32(), enum_tag=reader.read_u32())
                )
        case _:
            pass

    return versions


def parse_savegame_header(data: bytes) -> tuple[SaveGameHeader, int]:
    """Parse a FSaveGameHeader from raw bytes.

    Returns the parsed header and the byte offset where the payload begins.
    """
    r = Reader(data)
    file_type_tag = r.read_u32()
    tag_str = f"0x{file_type_tag:08X}"

    if file_type_tag != UE4_SAVEGAME_FILE_TYPE_TAG:
        r.seek(0)
        class_name = r.read_fstring()
        return (
            SaveGameHeader(
                file_type_tag=tag_str,
                file_type_tag_valid=False,
                savegame_file_version=1,
                savegame_class_name=class_name,
            ),
            r.tell(),
        )

    savegame_file_version = r.read_i32()
    package_file_ue4_version = r.read_i32()
    saved_engine_version = _read_engine_version(r)

    custom_version_format: int | None = None
    custom_versions: list[CustomVersion] = []
    if savegame_file_version >= 2:
        custom_version_format = r.read_i32()
        custom_versions = _read_custom_versions(r, custom_version_format)

    return (
        SaveGameHeader(
            file_type_tag=tag_str,
            file_type_tag_valid=True,
            savegame_file_version=savegame_file_version,
            savegame_class_name=r.read_fstring(),
            package_file_ue4_version=package_file_ue4_version,
            saved_engine_version=saved_engine_version,
            custom_version_format=custom_version_format,
            custom_versions=custom_versions,
        ),
        r.tell(),
    )
