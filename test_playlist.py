import tempfile,wave
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt,QPoint,QThreadPool
from player import Player

app=QApplication([])
with tempfile.TemporaryDirectory() as directory:
    paths=[]
    for i in range(5):
        path=Path(directory)/f"Brano {i}.wav"
        with wave.open(str(path),"wb") as f:
            f.setparams((1,2,8000,0,"NONE","not compressed"))
            f.writeframes(b"\0\0"*80000)
        paths.append(str(path.resolve()))
    w=Player()
    assert not w.playlist_visible and w.height()==396
    QTest.mouseClick(w,Qt.MouseButton.LeftButton,pos=QPoint(55,375))
    assert w.playlist_visible and w.height()==650
    QTest.mouseClick(w,Qt.MouseButton.LeftButton,pos=QPoint(55,375))
    assert not w.playlist_visible and w.height()==396
    w.add_paths(paths)
    assert w.queue==paths and w.current==0
    w.next_track()
    assert w.current==1
    w.move_track(1,3)
    assert w.current==3 and w.queue[3]==paths[1]
    w.remove_track(0)
    assert w.current==2 and w.queue[2]==paths[1]
    w.repeat=1
    w.play_index(len(w.queue)-1)
    w.next_track(automatic=True)
    assert w.current==0
    w.repeat=2
    w.next_track(automatic=True)
    assert w.current==0
    w.repeat=0
    w.shuffle=True
    w.next_track()
    assert w.current!=0
    assert w.queue_pool.waitForDone(15000), 'Metadata workers did not finish'
    for _ in range(100):
        app.processEvents()
        QTest.qWait(50)
        if all(p in w.queue_tags for p in w.queue): break
    assert all(p in w.queue_tags for p in w.queue), f'Missing metadata: {w.pending_tags}'
    assert all(w.queue_tags[p]["duration"]==10000 for p in w.queue)
    QTest.mouseClick(w,Qt.MouseButton.LeftButton,pos=QPoint(392,23))
    assert w.mini and w.width()==360 and w.height()==130
    assert Path(w.engine.player.source().toLocalFile()).resolve() == Path(w.queue[w.current]).resolve()
    QTest.mouseClick(w,Qt.MouseButton.LeftButton,pos=QPoint(315,15))
    assert not w.mini and w.width()==440 and w.height()==396
    w.clear_queue()
    assert not w.queue and w.current==-1
    w.queue_pool.waitForDone()
    QThreadPool.globalInstance().waitForDone()
    w.close()
    for _ in range(100):
        QTest.qWait(50)
        try:
            for path in paths: Path(path).unlink(missing_ok=True)
            break
        except PermissionError: pass
    assert not any(Path(path).exists() for path in paths), 'Audio files still locked after clearing queue'
print("PLAYLIST_OK")
