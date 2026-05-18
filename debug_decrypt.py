import pathlib
import binascii
from ncm_converter import parse_ncm_file, decrypt_audio

# Parse the NCM file
key, meta, offset = parse_ncm_file('王菲 - 如愿.ncm')

# Decrypt audio data
output_path = 'temp_decrypted.mp3'
decrypt_audio('王菲 - 如愿.ncm', output_path, key, offset, meta)

# Read the decrypted data
data = pathlib.Path(output_path).open('rb').read()

print('Total decrypted size:', len(data))
print('First 64 bytes:', binascii.hexlify(data[:64]))

# Find first 10 MP3 frames
frame_count = 0
pos = 0
while pos < len(data) - 4 and frame_count < 10:
    if data[pos] == 0xff and (data[pos + 1] & 0xe0) == 0xe0:
        header = data[pos:pos+4]
        print(f'Frame {frame_count} at {pos}: {binascii.hexlify(header)}')
        frame_count += 1
        # Skip frame (rough estimate)
        pos += 1000  # Skip to next potential frame
    else:
        pos += 1

if frame_count == 0:
    print('No MP3 frames found')