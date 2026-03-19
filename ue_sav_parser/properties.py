import typing

from .header import read_guid
from .models import PropertyTag
from .reader import Reader


def _read_fname(reader: Reader) -> str:
    """Read an FName serialized as an FString via FNameAsStringProxyArchive."""
    return reader.read_fstring()


def read_property_tag(reader: Reader) -> PropertyTag | None:
    """Read a property tag, returning None on the 'None' end sentinel."""
    name = _read_fname(reader)
    if name == "None":
        return None

    ptype = _read_fname(reader)
    size = reader.read_i32()
    array_index = reader.read_i32()
    tag = PropertyTag(name=name, type=ptype, size=size, array_index=array_index)

    match ptype:
        case "StructProperty":
            tag.struct_name = _read_fname(reader)
            tag.struct_guid = read_guid(reader)
        case "BoolProperty":
            tag.bool_val = reader.read_u8()
        case "ByteProperty" | "EnumProperty":
            tag.enum_name = _read_fname(reader)
        case "ArrayProperty" | "SetProperty":
            tag.inner_type = _read_fname(reader)
        case "MapProperty":
            tag.inner_type = _read_fname(reader)
            tag.value_type = _read_fname(reader)
        case _:
            pass

    tag.has_property_guid = reader.read_u8()
    if tag.has_property_guid:
        tag.property_guid = read_guid(reader)

    return tag


def _make_subreader(reader: Reader, size: int) -> Reader:
    """Slice a sub-reader of `size` bytes from the current position."""
    start = reader.tell()
    end = min(start + size, len(reader.data))
    sub = Reader(reader.data[start:end])
    reader.seek(end)
    return sub


def _parse_basic_value(ptype: str, reader: Reader, size_hint: int) -> typing.Any:
    """Parse a single primitive property value."""
    match ptype:
        case "IntProperty":
            return reader.read_i32()
        case "UInt32Property":
            return reader.read_u32()
        case "Int64Property":
            return reader.read_i64()
        case "UInt64Property":
            return reader.read_u64()
        case "Int16Property":
            return reader.read_i16()
        case "UInt16Property":
            return reader.read_u16()
        case "Int8Property":
            return reader.read_i8()
        case "ByteProperty":
            return reader.read_u8()
        case "FloatProperty":
            return reader.read_f32()
        case "DoubleProperty":
            return reader.read_f64()
        case "BoolProperty":
            return reader.read_u8() != 0
        case "StrProperty":
            return reader.read_fstring()
        case "NameProperty":
            return _read_fname(reader)
        case "ObjectProperty" | "ClassProperty" | "SoftObjectProperty" | "SoftClassProperty":
            return reader.read_fstring()
        case "EnumProperty":
            match size_hint:
                case 1:
                    return reader.read_u8()
                case 2:
                    return reader.read_u16()
                case 4:
                    return reader.read_u32()
                case 8:
                    return reader.read_u64()
                case _:
                    return reader.read_u8()
        case _:
            return None


def _parse_map(inner_type: str, value_type: str, reader: Reader) -> dict[str, typing.Any]:
    """Parse a MapProperty value."""
    result: dict[str, typing.Any] = {}
    num_keys_to_remove = reader.read_i32()
    for _ in range(num_keys_to_remove):
        _parse_basic_value(inner_type, reader, 0)
    num_entries = reader.read_i32()
    for _ in range(num_entries):
        key = _parse_basic_value(inner_type, reader, 0)
        val = _parse_basic_value(value_type, reader, 0)
        result[str(key)] = val
    return result


def parse_properties(
    reader: Reader,
    class_props: dict[str, typing.Any] | None = None,
) -> dict[str, typing.Any]:
    """Parse a sequence of tagged properties until the 'None' sentinel."""
    props: dict[str, typing.Any] = {}
    while reader.tell() < len(reader.data):
        tag = read_property_tag(reader)
        if tag is None:
            break

        sub = _make_subreader(reader, tag.size)

        if tag.type == "BoolProperty":
            value: typing.Any = bool(tag.bool_val)
            if tag.size > 0:
                sub.read(tag.size)
        elif tag.type == "MapProperty" and tag.inner_type and tag.value_type:
            value = _parse_map(tag.inner_type, tag.value_type, sub)
        elif tag.type == "ArrayProperty" and tag.inner_type:
            count = sub.read_i32()
            value = [_parse_basic_value(tag.inner_type, sub, 0) for _ in range(count)]
        elif tag.type == "StructProperty":
            value = {"struct": tag.struct_name, "raw_hex": sub.read(tag.size).hex()}
        else:
            value = _parse_basic_value(tag.type, sub, tag.size)
            if value is None:
                value = {"raw_hex": sub.read(tag.size).hex()}

        info: dict[str, typing.Any] = {
            "type": tag.type,
            "size": tag.size,
            "array_index": tag.array_index,
        }
        if tag.enum_name:
            info["enum_name"] = tag.enum_name
        if tag.struct_name:
            info["struct_name"] = tag.struct_name
        if tag.inner_type:
            info["inner_type"] = tag.inner_type
        if tag.value_type:
            info["value_type"] = tag.value_type
        if class_props and tag.name in class_props:
            info["declared"] = class_props[tag.name]

        props[tag.name] = {"info": info, "value": value}

    return props
