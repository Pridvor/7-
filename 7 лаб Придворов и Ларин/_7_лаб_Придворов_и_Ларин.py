import sys
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt

img_src = img_res1 = img_res2 = None

def open_file():
    global img_src
    path, _ = QFileDialog.getOpenFileName()
    if path:
        img = QImage(path)
        img_src = img.scaled(320, 240, Qt.AspectRatioMode.KeepAspectRatio)
        lbl_src.setPixmap(QPixmap.fromImage(img_src))
        lbl_size.setText(f"{img_src.width()}")

def convolve():
    global img_res1
    if not img_src: return
    w, h = img_src.width(), img_src.height()
    img_res1 = QImage(w, h, QImage.Format.Format_RGB32)
    img_res1.fill(0)
    
    for y in range(1, h-1):
        for x in range(1, w-1):
            rs = gs = bs = 0
            for ky in range(-1, 2):
                for kx in range(-1, 2):
                    c = img_src.pixel(x+kx, y+ky)
                    rs += ((c >> 16) & 0xFF) / 9.0
                    gs += ((c >> 8) & 0xFF) / 9.0
                    bs += (c & 0xFF) / 9.0
            
            o = img_src.pixel(x, y)
            r = min(255, max(0, int(((o >> 16) & 0xFF) - rs) + 128))
            g = min(255, max(0, int(((o >> 8) & 0xFF) - gs) + 128))
            b = min(255, max(0, int((o & 0xFF) - bs) + 128))
            img_res1.setPixel(x, y, (255 << 24) | (r << 16) | (g << 8) | b)
    lbl_res1.setPixmap(QPixmap.fromImage(img_res1))

def sharpness():
    global img_res2
    if not img_src: return
    w, h = img_src.width(), img_src.height()
    img_res2 = QImage(w, h, QImage.Format.Format_RGB32)
    img_res2.fill(0)
    
    kl = [[-1,-1,-1], [-1,8,-1], [-1,-1,-1]]
    kg = [[-1,-2,-3,-2,-1], [-2,0,4,0,-2], [-3,4,16,4,-3], [-2,0,4,0,-2], [-1,-2,-3,-2,-1]]
    
    for y in range(2, h-2):
        for x in range(2, w-2):
            if x < w // 2:
                k, s = kl, 1
            else:
                k, s = kg, 2
                
            rs = 0
            for ky in range(-s, s+1):
                for kx in range(-s, s+1):
                    c = img_src.pixel(x+kx, y+ky)
                    gray = int(0.299*((c>>16)&0xFF) + 0.587*((c>>8)&0xFF) + 0.114*(c&0xFF))
                    rs += gray * k[ky+s][kx+s]
            
            o = img_src.pixel(x, y)
            r = min(255, max(0, ((o >> 16) & 0xFF) + int(rs / 4)))
            g = min(255, max(0, ((o >> 8) & 0xFF) + int(rs / 4)))
            b = min(255, max(0, (o & 0xFF) + int(rs / 4)))
            img_res2.setPixel(x, y, (255 << 24) | (r << 16) | (g << 8) | b)
    lbl_res2.setPixmap(QPixmap.fromImage(img_res2))

def save(img):
    if not img: return
    p, _ = QFileDialog.getSaveFileName()
    if p: img.save(p)

app = QApplication(sys.argv)
win = QWidget()
win.setWindowTitle("Form1")
win.setFixedSize(1080, 380)
layout = QVBoxLayout(win)
top = QHBoxLayout()

btn_open = QPushButton("Открыть")
lbl_size = QLabel("")
lbl_size.setFixedWidth(40)
btn_conv = QPushButton("свертка")
btn_save1 = QPushButton("Сохранить")
btn_sharp = QPushButton("Резкость")
lbl_thresh = QLabel("Порог контрастности (0..255)")
entry_thresh = QLineEdit("25")
entry_thresh.setFixedWidth(40)
btn_save2 = QPushButton("Сохранить")

top.addWidget(btn_open)
top.addWidget(lbl_size)
top.addWidget(btn_conv)
top.addWidget(btn_save1)
top.addSpacing(30)
top.addWidget(btn_sharp)
top.addWidget(lbl_thresh)
top.addWidget(entry_thresh)
top.addWidget(btn_save2)
top.addStretch()
layout.addLayout(top)

imgs = QHBoxLayout()
lbl_src, lbl_res1, lbl_res2 = QLabel(), QLabel(), QLabel()
for lbl in (lbl_src, lbl_res1, lbl_res2):
    lbl.setFixedSize(320, 240)
    lbl.setStyleSheet("border: 1px solid #ccc;")
    imgs.addWidget(lbl)
layout.addLayout(imgs)

btn_open.clicked.connect(open_file)
btn_conv.clicked.connect(convolve)
btn_save1.clicked.connect(lambda: save(img_res1))
btn_sharp.clicked.connect(sharpness)
btn_save2.clicked.connect(lambda: save(img_res2))

win.show()
sys.exit(app.exec())