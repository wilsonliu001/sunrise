import pathlib

p = pathlib.Path('王菲 - 如愿.mp3')
data = p.open('rb').read(65536)  # Read more data
count = 0
for i in range(len(data) - 4):
    if data[i] == 0xff and (data[i + 1] & 0xe0) == 0xe0:
        header = data[i:i+4]
        print(f'Frame at {i}: {header.hex()}')
        count += 1
        if count > 20:
            break
if count == 0:
    print('No MP3 frames found in first 64KB')