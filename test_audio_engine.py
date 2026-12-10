import math, struct, tempfile, time, wave
from pathlib import Path
from PySide6.QtCore import QCoreApplication
from PySide6.QtMultimedia import QMediaPlayer
from audio_engine import AudioEngine

app = QCoreApplication([])
def wait(predicate, timeout=15):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        app.processEvents()
        if predicate(): return
        time.sleep(.01)
    raise AssertionError("Timeout waiting for media state")

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "prova qualità.wav"
    with wave.open(str(path), "wb") as w:
        w.setparams((1,2,16000,0,"NONE","not compressed"))
        w.writeframes(b"".join(struct.pack("<h",int(3000*math.sin(2*math.pi*440*i/16000))) for i in range(16000*25)))
    engine = AudioEngine()
    engine.open(path, autoplay=False)
    wait(lambda: engine.player.duration() > 0 and engine.player.isSeekable())
    assert abs(engine.player.duration()-25000)<100
    engine.seek(5000)
    wait(lambda: abs(engine.player.position()-5000)<250)
    engine.skip(10)
    wait(lambda: abs(engine.player.position()-15000)<250)
    engine.skip(-10)
    wait(lambda: abs(engine.player.position()-5000)<250)
    engine.volume(.4)
    assert abs(engine.output.volume()-.4)<.01
    engine.toggle()
    wait(lambda: engine.player.playbackState()==QMediaPlayer.PlaybackState.PlayingState and engine.player.position()>5200)
    engine.toggle()
    wait(lambda: engine.player.playbackState()==QMediaPlayer.PlaybackState.PausedState)
    engine.open(path, autoplay=True)
    wait(lambda: engine.player.playbackState()==QMediaPlayer.PlaybackState.PlayingState and engine.player.position()>100)
    engine.pause()
    wait(lambda: engine.player.playbackState()==QMediaPlayer.PlaybackState.PausedState)
    paused_at=engine.player.position()
    end=time.monotonic()+3
    while time.monotonic()<end:
        app.processEvents()
        time.sleep(.01)
    assert engine.player.playbackState()==QMediaPlayer.PlaybackState.PausedState
    assert abs(engine.player.position()-paused_at)<100
    engine.stop()
    broken=Path(folder)/"danneggiato.mp3"
    broken.write_bytes(b"not an audio stream")
    errors=[]
    engine.player.errorOccurred.connect(lambda error,message: errors.append(error))
    engine.open(broken, autoplay=True)
    wait(lambda: bool(errors))
    assert not engine.pending_play
    engine.open(path, autoplay=True)
    wait(lambda: engine.player.playbackState()==QMediaPlayer.PlaybackState.PlayingState and engine.player.position()>100)
    engine.stop()
    engine.player.setSource(__import__("PySide6.QtCore",fromlist=["QUrl"]).QUrl())
    app.processEvents()
print("ENGINE_OK")
