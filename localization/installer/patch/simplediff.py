"""Tiny block diff/patch, pure Python.

Format: b'SDF1' + u32 old_len + u32 new_len + ops.
  b'A' u32 n + n literal bytes
  b'C' u32 off u32 n   (copy n bytes from old at off)
"""
import struct

BLOCK = 16


def make_patch(old: bytes, new: bytes) -> bytes:
    index = {}
    for i in range(0, len(old) - BLOCK + 1):
        index.setdefault(old[i:i + BLOCK], []).append(i)
    ops = bytearray()
    lit = bytearray()

    def flush():
        if lit:
            ops.extend(b'A' + struct.pack('<I', len(lit)) + lit)
            lit.clear()

    i = 0
    while i < len(new):
        key = new[i:i + BLOCK]
        cand = index.get(key)
        best = (0, -1)
        if cand:
            for p in cand[:8]:
                n = 0
                while i + n < len(new) and p + n < len(old) and new[i + n] == old[p + n]:
                    n += 1
                if n > best[0]:
                    best = (n, p)
        if best[0] >= BLOCK:
            flush()
            n, p = best
            ops.extend(b'C' + struct.pack('<II', p, n))
            i += n
        else:
            lit.append(new[i])
            i += 1
    flush()
    return b'SDF1' + struct.pack('<II', len(old), len(new)) + bytes(ops)


def apply_patch(old: bytes, patch: bytes) -> bytes:
    if patch[:4] != b'SDF1':
        raise ValueError('not an SDF1 patch')
    old_len, new_len = struct.unpack_from('<II', patch, 4)
    if old_len != len(old):
        raise ValueError('old file length differs')
    out = bytearray()
    at = 12
    while at < len(patch):
        op = patch[at:at + 1]
        at += 1
        if op == b'A':
            n = struct.unpack_from('<I', patch, at)[0]
            at += 4
            out += patch[at:at + n]
            at += n
        elif op == b'C':
            off, n = struct.unpack_from('<II', patch, at)
            at += 8
            out += old[off:off + n]
        else:
            raise ValueError(f'bad op {op!r}')
    if len(out) != new_len:
        raise ValueError('new file length differs')
    return bytes(out)
