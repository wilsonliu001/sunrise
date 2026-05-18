import base64
import struct
import zlib

path = r'E:/vscode/王菲 - 如愿.ncm'
with open(path, 'rb') as f:
    f.read(8)
    f.read(2)
    key_length = struct.unpack('<I', f.read(4))[0]
    f.read(key_length)
    meta_length = struct.unpack('<I', f.read(4))[0]
    meta_data = f.read(meta_length)

data = bytes(b ^ 0x63 for b in meta_data)
text = data.decode('utf-8', errors='replace')
print('decoded text prefix:')
print(text[:200])
print('---')
print('suffix sample:')
print(text[-200:])

prefix_end = text.find(':')
print('prefix_end', prefix_end)
payload = text[prefix_end + 1:]
print('payload length', len(payload))
print('payload starts:', payload[:80])

try:
    payload_bytes = base64.b64decode(payload)
    print('payload_bytes len', len(payload_bytes))
    print('payload bytes head', payload_bytes[:32])
    try:
        decompressed = zlib.decompress(payload_bytes)
        print('decompressed len', len(decompressed))
        print(decompressed[:400])
    except Exception as e:
        print('zlib decompress failed:', e)
        print('zlib header', payload_bytes[:2])
        print('try raw inflate:')
        try:
            decompressed = zlib.decompress(payload_bytes, -15)
            print('raw inflate succeeded', len(decompressed))
            print(decompressed[:400])
        except Exception as e2:
            print('raw inflate failed:', e2)
except Exception as e:
    print('base64 decode failed:', e)
