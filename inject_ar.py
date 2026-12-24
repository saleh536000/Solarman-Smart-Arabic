import struct, json, hashlib

data = bytearray(open("bundle_check.bin", "rb").read())
items = json.load(open("russian_exact.json", encoding="utf-8"))
fields = struct.unpack_from("<16I", data, 32)
align4 = lambda x: (x + 3) & ~3

pos = align4(128 + fields[2] * 16)
pos = align4(pos + fields[3] * 4)
pos = align4(pos + fields[4] * 4)
small_pos = pos
pos = align4(pos + fields[5] * 4)
over_pos = pos
storage_pos = align4(pos + fields[6] * 8)
slots = sorted([[x["offset"], x["offset"] + x["byte_len"]] for x in items])
merged = []
for s, e in slots:
    if merged and s <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], e)
    else:
        merged.append([s, e])
for s, e in merged:
    data[s:e] = b"\x00" * (e - s)
for x in items:
    ar = x.get("ar") or x["ru"]
    raw = ar.encode("utf-16le")
    placed = False
    for slot in merged:
        if slot[1] - slot[0] >= len(raw):
            abs_off = slot[0]; slot[0] += len(raw); placed = True; break
    while not placed and len(raw) > 2:
        ar = ar[:-1]; raw = ar.encode("utf-16le")
        for slot in merged:
            if slot[1] - slot[0] >= len(raw):
                abs_off = slot[0]; slot[0] += len(raw); placed = True; break
    rel_off = abs_off - storage_pos
    char_len = len(raw) // 2
    idx = x["id"]
    entry = struct.unpack_from("<I", data, small_pos + idx * 4)[0]
    if ((entry >> 24) & 0xFF) == 0xFF:
        ov_idx = (entry >> 1) & 0x7FFFFF
        struct.pack_into("<II", data, over_pos + ov_idx * 8, rel_off, char_len)
    elif char_len < 255 and rel_off <= 0x7FFFFF:
        struct.pack_into("<I", data, small_pos + idx * 4, 1 | (rel_off << 1) | (char_len << 24))
data[-20:] = hashlib.sha1(data[:-20]).digest()
open("bundle_ar.bin", "wb").write(data)
print("Successfully generated bundle_ar.bin!")
