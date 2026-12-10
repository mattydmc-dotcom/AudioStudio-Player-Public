"""Measure end-of-media to next-track progress, not acoustic gaplessness."""
import tempfile, wave, time
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import QThreadPool
from PySide6.QtMultimedia import QMediaPlayer
from player import Player

app=QApplication([])
with tempfile.TemporaryDirectory() as folder:
    paths=[]
    for i in range(3):
        path=Path(folder)/f"transition-{i}.wav"
        with wave.open(str(path),"wb") as f:
            f.setparams((1,2,16000,0,"NONE","not compressed"))
            f.writeframes(b"\0\0"*32000)
        paths.append(str(path.resolve()))
    w=Player()
    w.repeat=0
    w.shuffle=False
    w.preferences["autoplay"]=True
    transitions=[]
    pending=[]
    def status(value):
        if value==QMediaPlayer.MediaStatus.EndOfMedia:
            pending.append(time.monotonic())
    # Observe before the playlist's end-of-media handler.
    w.engine.player.mediaStatusChanged.disconnect(w.media_status)
    w.engine.player.mediaStatusChanged.connect(status)
    w.engine.player.mediaStatusChanged.connect(w.media_status)
    w.add_paths(paths)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        QTest.qWait(10)
        if pending and w.current==len(transitions)+1 and w.engine.player.position()>0:
            transitions.append(round((time.monotonic()-pending.pop(0))*1000))
        if len(transitions)==2 and w.engine.player.mediaStatus()==QMediaPlayer.MediaStatus.EndOfMedia:
            break
    assert len(transitions)==2, transitions
    assert w.current==2
    assert w.engine.player.mediaStatus()==QMediaPlayer.MediaStatus.EndOfMedia
    print("TRANSITION_PROGRESS_MS",transitions)
    w.clear_queue()
    w.queue_pool.waitForDone()
    QThreadPool.globalInstance().waitForDone()
    w.close()
    QTest.qWait(500)
print("CONTINUOUS_PLAYLIST_OK")
