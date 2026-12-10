"""Experimental dual-player preloading benchmark; not acoustic gapless."""
import tempfile, wave, time
from pathlib import Path
from PySide6.QtCore import QCoreApplication,QUrl
from PySide6.QtMultimedia import QMediaPlayer,QAudioOutput
from PySide6.QtTest import QTest
app=QCoreApplication([])
with tempfile.TemporaryDirectory() as folder:
    paths=[]
    for i in range(2):
        p=Path(folder)/f"track-{i}.wav"
        with wave.open(str(p),"wb") as f:
            f.setparams((1,2,16000,0,"NONE","not compressed"))
            f.writeframes(b"\0\0"*32000)
        paths.append(p)
    def wait(predicate,seconds=15):
        deadline=time.monotonic()+seconds
        while not predicate():
            assert time.monotonic()<deadline,"Media timeout"
            QTest.qWait(5)
    a,b=QMediaPlayer(),QMediaPlayer()
    ao,bo=QAudioOutput(),QAudioOutput()
    a.setAudioOutput(ao)
    b.setAudioOutput(bo)
    a.setSource(QUrl.fromLocalFile(str(paths[0])))
    b.setSource(QUrl.fromLocalFile(str(paths[1])))
    wait(lambda: all(p.mediaStatus() in (QMediaPlayer.MediaStatus.LoadedMedia,QMediaPlayer.MediaStatus.BufferedMedia) for p in (a,b)))
    stamps=[]
    def transition(status):
        if status==QMediaPlayer.MediaStatus.EndOfMedia:
            stamps.append(time.monotonic())
            b.play()
    a.mediaStatusChanged.connect(transition)
    a.play()
    wait(lambda: bool(stamps) and b.position()>0)
    print("PRELOADED_TRANSITION_PROGRESS_MS",round((time.monotonic()-stamps[0])*1000))
    for p in (a,b):
        p.stop()
        p.setSource(QUrl())
    QTest.qWait(500)
