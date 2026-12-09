from pathlib import Path
from io import BytesIO
import struct
from PySide6.QtGui import QImage,QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import QBuffer,QIODevice,Qt
root=Path(__file__).resolve().parent
sizes=(16,24,32,48,64,128,256)
renderer=QSvgRenderer(str(root/"app_icon.svg"))
assert renderer.isValid()
images=[]
for size in sizes:
    image=QImage(size,size,QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter=QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(painter)
    painter.end()
    buffer=QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.save(buffer,"PNG")
    images.append(bytes(buffer.data()))
offset=6+16*len(sizes)
data=bytearray(struct.pack("<HHH",0,1,len(sizes)))
for size,png in zip(sizes,images):
    data.extend(struct.pack("<BBBBHHII",size%256,size%256,0,0,1,32,len(png),offset))
    offset+=len(png)
data.extend(b"".join(images))
target=root/"app_icon.ico"
target.write_bytes(data)
assert struct.unpack_from("<HHH",data)==(0,1,7)
for i,size in enumerate(sizes):
    w,h,_,_,_,_,length,start=struct.unpack_from("<BBBBHHII",data,6+16*i)
    image=QImage.fromData(bytes(data[start:start+length]))
    assert image.width()==image.height()==size
    assert (w or 256)==(h or 256)==size
print("ICO_OK:",sizes)
