#!/usr/bin/env python3
import os
import io
import sys
import requests
from yt_dlp import YoutubeDL
from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3, APIC, USLT
from PIL import Image

COOKIES = "firefox"

def crop_cover(image_bytes):
    img = Image.open(io.BytesIO(image_bytes))
    size = min(img.size)
    left = (img.width - size) // 2
    top = (img.height - size) // 2
    img = img.crop((left, top, left + size, top + size))
    out_bytes = io.BytesIO()
    img.save(out_bytes, format="JPEG")
    return out_bytes.getvalue()

def tag_mp3(mp3_path, info, cover_bytes):
    audio = EasyID3(mp3_path)
    audio['title'] = info.get('title', '')
    if 'artist' in info and info['artist']:
        audio['artist'] = info['artist']
    elif 'artists' in info and info['artists']:
        audio['artist'] = info['artists'][0]
    else:
        audio['artist'] = ''
    audio['album'] = info.get('album', '')
    audio.save(mp3_path)

    id3 = ID3(mp3_path)
    if cover_bytes:
        id3.add(APIC(
            encoding=3,
            mime='image/jpeg',
            type=3,
            desc='Cover',
            data=cover_bytes
        ))

    if info.get('description'):
        id3.add(USLT(
            encoding=3,
            lang='eng',
            desc='Lyrics',
            text=info['description']
        ))
    id3.save(mp3_path)

def main():
    if len(sys.argv) < 2:
        print("Missing required argument: PLAYLIST_URL")
        sys.exit(1)

    playlist_url = sys.argv[1]
    ydl_opts = {
        'cookiesfrombrowser': (COOKIES,),
        'format': 'bestaudio/best',
        'outtmpl': '%(title)s.%(ext)s',
        'writethumbnail': True,
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '0',
            },
            {
                'key': 'FFmpegThumbnailsConvertor',
                'format': 'jpg',
            },
        ],
    }

    with YoutubeDL(ydl_opts) as ydl:
        infos = ydl.extract_info(playlist_url, download=True)

    entries = infos['entries'] if 'entries' in infos else [infos]

    for info in entries:
        if not info:
            continue
        mp3_path = f"{info['title']}.mp3"

        cover_bytes = None
        if 'thumbnail' in info:
            r = requests.get(info['thumbnail'])
            if r.ok:
                cover_bytes = crop_cover(r.content)

        if os.path.exists(mp3_path):
            print(f"Tagging: {mp3_path}")
            tag_mp3(mp3_path, info, cover_bytes)

    for f in os.listdir('.'):
        if f.lower().endswith('.jpg'):
            os.remove(f)

if __name__ == '__main__':
    main()
