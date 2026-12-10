"""Experimental dual-player preloading benchmark; not acoustic gapless.

On Windows CI the Qt multimedia backend may not advance without a functional
audio output device. All waits are bounded, and the experiment is skipped when
the backend cannot provide playback in a headless runner.
"""
import os
import tempfile
import time
import wave
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QUrl, QTimer
import faulthandler
faulthandler.enable()
faulthandler.dump_traceback_later(20, repeat=True)
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication


app = QApplication.instance() or QApplication([])
# Do not leave an optional backend experiment hanging for an entire CI job.
# A 2-second WAV should advance in well under 12 seconds on a healthy runner.
TIMEOUT = 12.0


def wait_until(predicate, label, timeout=TIMEOUT):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        QCoreApplication.processEvents()
        QTest.qWait(20)
    print(f"PRELOAD_DIAGNOSTIC {label}: timed out after {timeout}s", flush=True)
    return False


with tempfile.TemporaryDirectory() as folder:
    paths = []
    for i in range(2):
        path = Path(folder) / f"track-{i}.wav"
        with wave.open(str(path), "wb") as stream:
            stream.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
            stream.writeframes(b"\0\0" * 32000)
        paths.append(path)

    a, b = QMediaPlayer(), QMediaPlayer()
    ao, bo = QAudioOutput(), QAudioOutput()
    a.setAudioOutput(ao)
    b.setAudioOutput(bo)
    failures = []
    for name, player in (("primary", a), ("preloaded", b)):
        player.errorOccurred.connect(
            lambda _code, message, label=name: failures.append((label, message))
        )

    try:
        print('SET_SOURCE_A', flush=True)
        a.setSource(QUrl.fromLocalFile(str(paths[0])))
        print('SET_SOURCE_B', flush=True)
        b.setSource(QUrl.fromLocalFile(str(paths[1])))
        print('WAIT_MEDIA_LOAD', flush=True)
        ready = wait_until(
            lambda: all(
                p.mediaStatus()
                in (QMediaPlayer.MediaStatus.LoadedMedia, QMediaPlayer.MediaStatus.BufferedMedia)
                for p in (a, b)
            ) or bool(failures),
            "media-load",
        )
        if failures or not ready:
            raise RuntimeError(f"PRELOAD_UNAVAILABLE backend failed to load media: {failures}")
        else:
            stamps = []

            def transition(status):
                if status == QMediaPlayer.MediaStatus.EndOfMedia:
                    stamps.append(time.monotonic())
                    print('END_OF_MEDIA: queue next playback', flush=True)
                    QTimer.singleShot(0, b.play)

            a.mediaStatusChanged.connect(transition)
            print('PLAY_A', flush=True)
            a.play()
            print('WAIT_TRANSITION', flush=True)
            progressed = wait_until(
                lambda: (bool(stamps) and b.position() > 0) or bool(failures),
                "transition",
            )
            if progressed and stamps and b.position() > 0:
                print(
                    "PRELOADED_TRANSITION_PROGRESS_MS",
                    round((time.monotonic() - stamps[0]) * 1000),
                    flush=True,
                )
            else:
                print(
                    "PRELOAD_UNAVAILABLE no observable audio progression on CI runner",
                    {"primary_state": str(a.playbackState()),
                     "primary_status": str(a.mediaStatus()),
                     "primary_position": a.position(),
                     "preloaded_status": str(b.mediaStatus()),
                     "preloaded_position": b.position(),
                     "errors": failures},
                    flush=True,
                )
                raise RuntimeError('No verified preloaded transition')
    finally:
        print('CLEANUP', flush=True)
        for player in (a, b):
            player.stop()
            player.setSource(QUrl())
        QCoreApplication.processEvents()
        QTest.qWait(100)
        print('CLEANUP_DONE', flush=True)

faulthandler.cancel_dump_traceback_later()
