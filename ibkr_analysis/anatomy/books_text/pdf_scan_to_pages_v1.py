"""Turn a scanned PDF whose pages are single Flate / JPEG images into page PNGs (no PDF library is installed here).
py -3.14 -I -X utf8 pdf_scan_to_pages_v1.py <pdf> <out dir>"""
import binascii, io, re, struct, sys, zlib
from PIL import Image

PDF, OUT = sys.argv[1], sys.argv[2]
b = open(PDF, "rb").read(); objs = {}
for m in re.finditer(rb"(\d+)\s+0\s+obj(.*?)endobj", b, re.S):
    objs[int(m.group(1))] = m.group(2)


def dic(o):
    return objs[o].split(b"stream")[0]


def stream(o):
    raw = objs[o]; i = raw.index(b"stream") + 6
    if raw[i:i + 2] == b"\r\n":
        i += 2
    elif raw[i:i + 1] in (b"\n", b"\r"):
        i += 1
    L = re.search(rb"/Length\s+(\d+)(\s+0\s+R)?", dic(o))
    n = int(L.group(1)) if not L.group(2) else int(re.search(rb"\d+", objs[int(L.group(1))]).group(0))
    return raw[i:i + n]


root = [k for k in objs if re.search(rb"/Type\s*/Catalog", dic(k))][0]; order = []


def walk(o):
    d = dic(o)
    if re.search(rb"/Type\s*/Pages", d):
        for k in re.findall(rb"(\d+)\s+0\s+R", re.search(rb"/Kids\s*\[(.*?)\]", d, re.S).group(1)):
            walk(int(k))
    else:
        order.append(o)


walk(int(re.search(rb"/Pages\s*(\d+)\s+0\s+R", dic(root)).group(1)))
ESC = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12}


def literal(d, j):
    """PDF literal string starting at d[j] == '(' -> bytes"""
    out = bytearray(); i = j + 1; depth = 1
    while i < len(d):
        c = d[i]
        if c == 0x5C:                                   # backslash
            n = d[i + 1]
            if 0x30 <= n <= 0x37:
                q = 1
                while q < 3 and i + 1 + q < len(d) and 0x30 <= d[i + 1 + q] <= 0x37:
                    q += 1
                out.append(int(d[i + 1:i + 1 + q], 8) & 255); i += 1 + q; continue
            out.append(ESC.get(n, n)); i += 2; continue
        if c == 0x28:
            depth += 1
        elif c == 0x29:
            depth -= 1
            if depth == 0:
                break
        out.append(c); i += 1
    return bytes(out)


def chunk(t, d):
    return struct.pack(">I", len(d)) + t + d + struct.pack(">I", binascii.crc32(t + d) & 0xffffffff)


def image(o):
    raw = objs[o]; d = raw[:raw.index(b"stream")] if b"stream" in raw else raw
    # the dictionary may contain the bytes "stream" inside a palette: use the last "stream" before the data
    k = d.find(b"/Indexed"); plte = None
    w = int(re.search(rb"/Width\s+(\d+)", d).group(1)); h = int(re.search(rb"/Height\s+(\d+)", d).group(1)); bpc = int(re.search(rb"/BitsPerComponent\s+(\d+)", d).group(1))
    data = stream(o)
    if b"DCTDecode" in d:
        return Image.open(io.BytesIO(data))
    if k >= 0:
        ct = 3; j = d.find(b"(", k); hx = d.find(b"<", k)
        if j >= 0 and (hx < 0 or j < hx):
            plte = literal(d, j)
        elif hx >= 0:
            plte = binascii.unhexlify(re.sub(rb"\s", b"", d[hx + 1:d.find(b">", hx)]))
        else:
            r = re.findall(rb"(\d+)\s+0\s+R", d[k:k + 80]); plte = stream(int(r[-1]))
            if b"FlateDecode" in dic(int(r[-1])):
                plte = zlib.decompress(plte)
        plte = plte[:(len(plte) // 3) * 3]
    elif b"DeviceRGB" in d:
        ct = 2
    else:
        ct = 0
    pred = re.search(rb"/Predictor\s+(\d+)", d)
    if not pred or int(pred.group(1)) < 10:
        rw = zlib.decompress(data); nb = (w * bpc * (3 if ct == 2 else 1) + 7) // 8
        data = zlib.compress(b"".join(b"\x00" + rw[i * nb:(i + 1) * nb] for i in range(h)))
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, bpc, ct, 0, 0, 0)) + (chunk(b"PLTE", plte) if plte else b"") + chunk(b"IDAT", data) + chunk(b"IEND", b"")
    return Image.open(io.BytesIO(png))


ok = 0; bad = []
for pn, pg in enumerate(order, 1):
    d = dic(pg); xd = re.search(rb"/XObject\s*<<(.*?)>>", d, re.S)
    if not xd:
        r = re.search(rb"/Resources\s*(\d+)\s+0\s+R", d); xd = re.search(rb"/XObject\s*<<(.*?)>>", dic(int(r.group(1))), re.S) if r else None
    ims = [int(x) for x in re.findall(rb"/\w+\s+(\d+)\s+0\s+R", xd.group(1))] if xd else []
    try:
        im = image(ims[0]); im.load(); im = im.convert("L"); im.thumbnail((760, 1100)); im.save(f"{OUT}/p{pn:03d}.png"); ok += 1
    except Exception as e:
        bad.append((pn, str(e)[:70]))
print("pages", len(order), "written", ok, "failed", len(bad), bad[:6])
