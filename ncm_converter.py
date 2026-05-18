#!/usr/bin/env python3
import argparse
import base64
import json
import os
import struct
import sys
import zlib

try:
    from Crypto.Cipher import AES
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, TIT2, TPE1, TALB
    import eyed3
except ImportError:
    raise SystemExit("Please install pycryptodome, mutagen and eyed3 first: pip install pycryptodome mutagen eyed3")

CORE_KEY = bytes.fromhex('687A4852416D736F356B496E62617857')
META_KEY = bytes.fromhex('2331346C6A6B5F215C5D2630553C2728')


def parse_ncm_file(path):
    with open(path, 'rb') as f:
        header = f.read(8)
        if not header.startswith(b'CTEN'):
            raise ValueError(
                f'Not a valid NCM file: invalid header {header!r}. ' \
                '请确认这是网易云音乐原始 .ncm 文件。'
            )

        f.read(2)
        key_length = struct.unpack('<I', f.read(4))[0]
        key_data = bytearray(f.read(key_length))
        meta_length = struct.unpack('<I', f.read(4))[0]
        meta_data = bytearray(f.read(meta_length))
        f.read(5)

        key = decrypt_key_data(bytes(key_data))
        meta = decrypt_meta_data(bytes(meta_data))
        audio_offset = f.tell()
        return key, meta, audio_offset


def decrypt_key_data(data):
    data = bytes(b ^ 0x64 for b in data)
    cipher = AES.new(CORE_KEY, AES.MODE_ECB)
    decrypted = cipher.decrypt(data)
    decrypted = decrypted[17:-decrypted[-1]]
    decrypted = bytes(b ^ 0x63 for b in decrypted)
    return decrypted


def decrypt_meta_data(data):
    data = bytes(b ^ 0x63 for b in data)
    text = data.decode('utf-8', errors='replace')
    if ':' in text:
        payload = text.split(':', 1)[1]
    else:
        payload = text

    decoded = base64.b64decode(payload)
    cipher = AES.new(META_KEY, AES.MODE_ECB)
    decrypted = cipher.decrypt(decoded)
    decrypted_text = decrypted.decode('utf-8', errors='replace')
    json_start = decrypted_text.find('{')
    if json_start != -1:
        json_end = decrypted_text.rfind('}')
        if json_end != -1:
            decrypted_text = decrypted_text[json_start:json_end + 1]
        else:
            decrypted_text = decrypted_text[json_start:]

    return json.loads(decrypted_text)


def inspect_ncm_file(path):
    with open(path, 'rb') as f:
        header = f.read(8)
        if len(header) < 8:
            raise ValueError('文件太短，无法读取 NCM 头部。')

        f.read(2)
        key_length = struct.unpack('<I', f.read(4))[0]
        key_data = f.read(key_length)
        meta_length = struct.unpack('<I', f.read(4))[0]
        meta_data = f.read(meta_length)
        remaining_bytes = f.read(16)

    return {
        'header': header,
        'key_length': key_length,
        'key_data_length': len(key_data),
        'meta_length': meta_length,
        'meta_data_length': len(meta_data),
        'remaining_sample': remaining_bytes,
    }


def find_audio_start(data, metadata):
    format_sig = (metadata.get('format') or metadata.get('format_tag') or '').lower()
    if format_sig == 'mp3':
        # Check if already has ID3v2
        if data.startswith(b'ID3'):
            # Skip existing ID3v2 tag
            if len(data) >= 10:
                size = ((data[6] & 0x7f) << 21) | ((data[7] & 0x7f) << 14) | ((data[8] & 0x7f) << 7) | (data[9] & 0x7f)
                return 10 + size
        # Otherwise, find first frame
        for i in range(len(data) - 4):
            if data[i] == 0xff and (data[i + 1] & 0xe0) == 0xe0:
                return i
    else:
        signatures = []
        if format_sig == 'flac':
            signatures = [b'fLaC']
        elif format_sig == 'ape':
            signatures = [b'MAC ']
        elif format_sig == 'wav':
            signatures = [b'RIFF']
        elif format_sig in ('m4a', 'mp4'):
            signatures = [b'ftyp']
        else:
            signatures = [b'ID3', b'\xff\xfb', b'\xff\xf3', b'\xff\xfd', b'\xff\xf9', b'fLaC', b'MAC ', b'RIFF', b'ftyp']

        for i in range(len(data) - 4):
            for sig in signatures:
                if data[i:i+len(sig)] == sig:
                    return i
    return 0


def decrypt_audio(input_path, output_path, key, start_offset, metadata=None):
    with open(input_path, 'rb') as infile:
        infile.seek(start_offset)
        position = 0
        key_len = len(key)
        decrypted = bytearray()
        chunk_size = 65536
        while True:
            chunk = infile.read(chunk_size)
            if not chunk:
                break
            block = bytearray(len(chunk))
            for i, byte in enumerate(chunk):
                block[i] = byte ^ key[(position + i) % key_len]
            position += len(chunk)
            decrypted.extend(block)

    if metadata is not None:
        start_index = find_audio_start(decrypted, metadata)
    else:
        start_index = 0

    if start_index > 0:
        print(f'Skipped {start_index} bytes of non-audio prefix.')

    with open(output_path, 'wb') as outfile:
        outfile.write(decrypted[start_index:])

    # Add ID3 tags for MP3 files
    if output_path.lower().endswith('.mp3'):
        try:
            audiofile = eyed3.load(output_path)
            if audiofile.tag is None:
                audiofile.initTag()
            
            title = metadata.get('musicName', 'Unknown') if metadata else 'Unknown'
            artist = metadata.get('artist', []) if metadata else []
            if isinstance(artist, list) and artist:
                if isinstance(artist[0], list):
                    artist = artist[0][0] if artist[0] else 'Unknown'
                else:
                    artist = ', '.join(str(a) for a in artist)
            else:
                artist = 'Unknown'
            album = metadata.get('album', 'Unknown') if metadata else 'Unknown'
            
            audiofile.tag.title = title
            audiofile.tag.artist = artist
            audiofile.tag.album = album
            audiofile.tag.save()
        except Exception as e:
            print(f'Warning: Failed to add ID3 tags: {e}')


def choose_output_path(input_path, metadata, explicit_output=None):
    if explicit_output:
        return explicit_output

    audio_format = metadata.get('format') or metadata.get('format_tag') or ''
    audio_format = audio_format.lower()
    if audio_format in ('mp3', 'flac', 'ape', 'wav', 'm4a'):
        ext = audio_format
    else:
        ext = 'mp3'
    return os.path.splitext(input_path)[0] + '.' + ext


def metadata_pretty(metadata):
    result = []
    if 'musicName' in metadata:
        result.append(f"Title: {metadata['musicName']}")
    if 'artist' in metadata:
        artists = metadata['artist']
        if isinstance(artists, list):
            flat_artists = []
            for a in artists:
                if isinstance(a, (list, tuple)) and a:
                    flat_artists.append(str(a[0]))
                else:
                    flat_artists.append(str(a))
            result.append(f"Artist: {', '.join(flat_artists)}")
        else:
            result.append(f"Artist: {artists}")
    if 'album' in metadata:
        result.append(f"Album: {metadata['album']}")
    if 'format' in metadata:
        result.append(f"Format: {metadata['format']}")
    return '\n'.join(result)


def main():
    parser = argparse.ArgumentParser(description='Convert NCM files to MP3/FLAC by decrypting the embedded audio stream.')
    parser.add_argument('input', help='Input .ncm file path')
    parser.add_argument('output', nargs='?', help='Output file path (optional). If omitted, output uses the original audio format.')
    parser.add_argument('--inspect', action='store_true', help='Inspect the NCM file header and metadata without decrypting the audio.')
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        raise SystemExit(f'Input file not found: {args.input}')

    if args.inspect:
        info = inspect_ncm_file(args.input)
        print('NCM file inspection:')
        print(f"  header: {info['header']}")
        print(f"  key_length: {info['key_length']}")
        print(f"  key_data_length: {info['key_data_length']}")
        print(f"  meta_length: {info['meta_length']}")
        print(f"  meta_data_length: {info['meta_data_length']}")
        print(f"  remaining sample: {info['remaining_sample']}")
        return

    key, meta, offset = parse_ncm_file(args.input)
    output_path = choose_output_path(args.input, meta, args.output)
    decrypt_audio(args.input, output_path, key, offset, meta)

    print('Decryption finished:')
    print(f'  Input:  {args.input}')
    print(f'  Output: {output_path}')
    print(metadata_pretty(meta))


if __name__ == '__main__':
    main()
