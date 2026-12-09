from pathlib import Path
from tempfile import TemporaryDirectory
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from preferences import DEFAULTS, load_preferences, save_preferences, SettingsDialog
from player import Player

app=QApplication([])
with TemporaryDirectory() as directory:
    path=Path(directory)/"player-settings.json"
    assert load_preferences(path)==DEFAULTS
    path.write_text("invalid json",encoding="utf-8")
    assert load_preferences(path)==DEFAULTS
    data=DEFAULTS | {"volume":0.42,"mini_on_start":True,"always_on_top":True,"autoplay":False}
    save_preferences(data,path)
    assert load_preferences(path)==data
    w=Player(settings_path=path)
    assert w.mini and w.width()==360 and w.height()==130
    assert w.pinned and bool(w.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
    assert abs(w.engine.output.volume()-.42)<.01
    dialog=SettingsDialog(w.preferences,w)
    assert dialog.values()["autoplay"] is False
    dialog.fields["remember_volume"].setChecked(False)
    assert dialog.values()["remember_volume"] is False
    dialog.close()
    w.engine.volume(.63)
    w.close()
    assert abs(load_preferences(path)["volume"]-.63)<.01
    w2=Player(settings_path=path)
    assert abs(w2.engine.output.volume()-.63)<.01
    w2.preferences["remember_volume"]=False
    w2.close()
    assert load_preferences(path)["volume"]==.75
    w3=Player(settings_path=path)
    assert abs(w3.engine.output.volume()-.75)<.01
    w3.close()
print("Preferences persistence passed")
