import sys
from pathlib import Path

EXTENSIONS=(".mp3",".wav",".flac",".aac",".m4a",".aiff",".aif",".ogg",".opus",".wma")
PROGID="AudioStudioPlayer.Audio"
APP="AudioStudio Player"
CAPABILITIES=r"Software\AudioStudioPlayer\Capabilities"

def register_player():
    if sys.platform!="win32" or not getattr(sys,"frozen",False):
        raise RuntimeError("Disponibile nella versione portable Windows.")
    import winreg as reg
    exe=str(Path(sys.executable).resolve())
    def put(path,name,value):
        with reg.CreateKey(reg.HKEY_CURRENT_USER,path) as key:
            reg.SetValueEx(key,name,0,reg.REG_SZ,value)
    base="Software\\Classes\\"+PROGID
    put(base,"","File audio AudioStudio Player")
    put(base+r"\DefaultIcon","",f'"{exe}",0')
    put(base+r"\shell\open\command","",f'"{exe}" "%1"')
    put(CAPABILITIES,"ApplicationName",APP)
    put(CAPABILITIES,"ApplicationDescription","Lettore audio locale e portable")
    put(CAPABILITIES,"ApplicationIcon",f'"{exe}",0')
    for ext in EXTENSIONS:
        put(CAPABILITIES+r"\FileAssociations",ext,PROGID)
        put("Software\\Classes\\"+ext+r"\OpenWithProgids",PROGID,"")
    put(r"Software\RegisteredApplications",APP,CAPABILITIES)
    import ctypes
    ctypes.windll.shell32.SHChangeNotify(0x08000000,0,None,None)
