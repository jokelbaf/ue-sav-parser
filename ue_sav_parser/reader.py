import struct


class Reader:
    """Binary data reader with UE serialization helpers."""

    def __init__(self, data: bytes) -> None:
        """Initialize with raw bytes."""
        self.data = data
        self.pos = 0

    def tell(self) -> int:
        """Return the current read position."""
        return self.pos

    def seek(self, pos: int) -> None:
        """Seek to an absolute position."""
        if pos < 0 or pos > len(self.data):
            raise ValueError(f"seek out of range: {pos}")
        self.pos = pos

    def read(self, n: int) -> bytes:
        """Read exactly n bytes."""
        if self.pos + n > len(self.data):
            raise ValueError("unexpected EOF")
        b = self.data[self.pos : self.pos + n]
        self.pos += n
        return b

    def read_u8(self) -> int:
        """Read an unsigned 8-bit integer."""
        return int.from_bytes(self.read(1), "little", signed=False)

    def read_i8(self) -> int:
        """Read a signed 8-bit integer."""
        return int.from_bytes(self.read(1), "little", signed=True)

    def read_u16(self) -> int:
        """Read an unsigned 16-bit integer."""
        return int.from_bytes(self.read(2), "little", signed=False)

    def read_i16(self) -> int:
        """Read a signed 16-bit integer."""
        return int.from_bytes(self.read(2), "little", signed=True)

    def read_u32(self) -> int:
        """Read an unsigned 32-bit integer."""
        return int.from_bytes(self.read(4), "little", signed=False)

    def read_i32(self) -> int:
        """Read a signed 32-bit integer."""
        return int.from_bytes(self.read(4), "little", signed=True)

    def read_u64(self) -> int:
        """Read an unsigned 64-bit integer."""
        return int.from_bytes(self.read(8), "little", signed=False)

    def read_i64(self) -> int:
        """Read a signed 64-bit integer."""
        return int.from_bytes(self.read(8), "little", signed=True)

    def read_f32(self) -> float:
        """Read a 32-bit IEEE 754 float."""
        return struct.unpack("<f", self.read(4))[0]  # type: ignore[no-any-return]

    def read_f64(self) -> float:
        """Read a 64-bit IEEE 754 float."""
        return struct.unpack("<d", self.read(8))[0]  # type: ignore[no-any-return]

    def read_fstring(self) -> str:
        """Read a UE FString (length-prefixed; UTF-16LE if length is negative)."""
        length = self.read_i32()
        if length == 0:
            return ""
        if length < 0:
            length = -length
            raw = self.read(length * 2)
            return raw.decode("utf-16-le", errors="replace").removesuffix("\x00")
        raw = self.read(length)
        try:
            s = raw.decode("utf-8", errors="replace")
        except Exception:
            s = raw.decode("latin-1", errors="replace")
        return s.removesuffix("\x00")
