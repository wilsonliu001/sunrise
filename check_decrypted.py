import struct
import binascii
from Crypto.Cipher import AES

path = '王菲 - 如愿.ncm'
with open(path, 'rb') as f:
    f.read(8)
    f.read(2)
    keylen = struct.unpack('<I', f.read(4))[0]
    keydata = f.read(keylen)
    mlen = struct.unpack('<I', f.read(4))[0]
    f.read(mlen)
    f.read(5)
    audio = f.read()

key_xor = bytes(b ^ 0x64 for b in keydata)
cipher = AES.new(bytes.fromhex('687A4852416D736F356B496E62617857'), AES.MODE_ECB)
dec_key = cipher.decrypt(key_xor)
dec_key = dec_key[17:-dec_key[-1]]
dec_key = bytes(b ^ 0x63 for b in dec_key)
decrypted = bytes(audio[i] ^ dec_key[i % len(dec_key)] for i in range(len(audio)))

print('First 10 MP3 frames in decrypted data:')
count = 0
for i in range(len(decrypted) - 4):
    if decrypted[i] == 0xff and (decrypted[i + 1] & 0xe0) == 0xe0:
        print(f'Frame at {i}: {decrypted[i:i+4].hex()}')
        count += 1
        if count >= 10:
            break