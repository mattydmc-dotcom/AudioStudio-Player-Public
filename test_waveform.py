import math, struct, tempfile, time, wave
from pathlib import Path
from PySide6.QtCore import QCoreApplication
from waveform import Waveform

app=QCoreApplication([])
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/"onda qualità.wav"
    rate=8000
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,rate,0,"NONE","not compressed"))
        for amplitude in (2000,8000,16000):
            chunk=b"".join(struct.pack("<h",int(amplitude*math.sin(2*math.pi*400*i/rate))) for i in range(rate))
            for _ in range(10): w.writeframes(chunk)
    decoder=Waveform()
    results=[]; errors=[]
    decoder.ready.connect(results.append)
    decoder.failed.connect(errors.append)
    started=time.monotonic()
    decoder.start(path)
    while not results and not errors and time.monotonic()-started<30:
        app.processEvents()
        time.sleep(.005)
    assert not errors, errors
    assert results, "Decoder timeout"
    bins=results[0]
    assert len(bins)==113, len(bins)
    assert all(0<=v<=1 for v in bins)
    assert .10<bins[0]<.16, bins[0]
    assert .45<bins[56]<.55, bins[56]
    assert bins[-1]>.95, bins[-1]
    assert 299<=len(decoder.peaks)<=301, len(decoder.peaks)
    print(f"WAVEFORM_OK: {len(bins)} bins, {len(decoder.peaks)} blocks, {time.monotonic()-started:.3f}s")
    decoder.stop()
