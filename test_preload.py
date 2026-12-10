"""Single-output PCM continuity feasibility probe, not production gapless."""
import math
import sys
import hashlib
import struct
import time
import faulthandler
from PySide6.QtCore import QByteArray, QBuffer, QIODevice
from PySide6.QtMultimedia import QAudioFormat, QAudioSink, QMediaDevices, QAudio
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest

faulthandler.enable()
faulthandler.dump_traceback_later(20)
app = QApplication([])
rate, channels = 48000, 2
fmt = QAudioFormat()
fmt.setSampleRate(rate)
fmt.setChannelCount(channels)
fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
frames = rate
def track(offset):
    return b"".join(struct.pack("<h", int(4000 * math.sin(2 * math.pi * 440 * (offset+i)/rate))) * channels for i in range(frames))
first, second = track(0), track(frames)
pcm = first + second
assert len(pcm) == 2 * frames * channels * 2
buffer = QBuffer()
buffer.setData(QByteArray(pcm))
assert buffer.open(QIODevice.OpenModeFlag.ReadOnly)
# Verify byte-exact consumption across the track boundary with uneven reads.
chunks = []
while not buffer.atEnd():
    chunks.append(bytes(buffer.read(4093)))
actual = b"".join(chunks)
assert actual == pcm
assert actual[:len(first)] == first and actual[len(first):] == second
assert hashlib.sha256(actual).digest() == hashlib.sha256(pcm).digest()
print("PCM_BUFFER_OK", len(actual), flush=True)
assert buffer.seek(0)
if "--device" not in sys.argv:
    print("DEVICE_PLAYBACK_NOT_TESTED: run with --device on a Windows PC", flush=True)
    faulthandler.cancel_dump_traceback_later()
    sys.exit(0)
device = QMediaDevices.defaultAudioOutput()
assert not device.isNull(), "No audio output device: continuity not verified"
assert device.isFormatSupported(fmt), "PCM format unsupported"
sink = QAudioSink(device, fmt)
sink.stateChanged.connect(lambda state: print("SINK_STATE", state, flush=True))
print("PCM_START", rate, channels, len(pcm), flush=True)
sink.start(buffer)
deadline = time.monotonic() + 12
try:
    while time.monotonic() < deadline:
        QTest.qWait(20)
        if sink.state() == QAudio.State.IdleState and buffer.atEnd():
            break
        if sink.state() == QAudio.State.StoppedState:
            raise RuntimeError(f"Audio stopped: {sink.error()}")
    assert buffer.atEnd(), "PCM not fully consumed"
    assert sink.state() == QAudio.State.IdleState, "Output did not drain"
    elapsed = sink.processedUSecs()
    print("PCM_PROCESSED_US", elapsed, flush=True)
    assert elapsed >= 1800000, "Insufficient playback progression"
    print("SINGLE_OUTPUT_PCM_OK", flush=True)
finally:
    sink.stop()
    buffer.close()
    faulthandler.cancel_dump_traceback_later()
