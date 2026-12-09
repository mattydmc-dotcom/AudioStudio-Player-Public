import tempfile, wave, hashlib, base64
from pathlib import Path
from mutagen.wave import WAVE
from mutagen.id3 import TIT2,TPE1,APIC
from audio_tags import read_tags

with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/"prova.wav"
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,44100,0,"NONE","not compressed"))
        w.writeframes(b"\0"*88200)
    assert read_tags(path)["title"]=="prova"
    audio=WAVE(path)
    audio.add_tags()
    audio.tags.add(TIT2(encoding=3,text=["Titolo prova"]))
    audio.tags.add(TPE1(encoding=3,text=["Artista prova"]))
    cover=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")
    audio.tags.add(APIC(encoding=3,mime="image/png",type=3,desc="Cover",data=cover))
    audio.save()
    before=hashlib.sha256(path.read_bytes()).digest()
    tags=read_tags(path)
    assert "44.1 kHz" in tags["details"], tags
    assert tags["cover"]==cover
    assert hashlib.sha256(path.read_bytes()).digest()==before
    print("TAGS_OK",tags["details"])
