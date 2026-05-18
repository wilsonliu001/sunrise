import struct
import binascii

path = '王菲 - 如愿.ncm'
with open(path, 'rb') as f:
    header = f.read(16)
    print('header', header)
    f.seek(8)
    key_len_data = f.read(4)
    print('key_len_data', key_len_data, len(key_len_data))
    if len(key_len_data) == 4:
        key_len = struct.unpack('<I', key_len_data)[0]
        print('key_len', key_len)
        key = f.read(key_len)
        print('key_data length', len(key))
        print('key_data first', binascii.hexlify(key[:32]))
        meta_len_data = f.read(4)
        print('meta_len_data', meta_len_data, len(meta_len_data))
        if len(meta_len_data) == 4:
            meta_len = struct.unpack('<I', meta_len_data)[0]
            print('meta_len', meta_len)
            meta = f.read(min(meta_len, 64))
            print('meta_data first', binascii.hexlify(meta))
