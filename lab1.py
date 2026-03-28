import sys
import random
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QCheckBox, QRadioButton,
    QComboBox, QSlider, QProgressBar, QSpinBox, QListWidget,
    QTextEdit, QGroupBox, QAction, QMessageBox, QTabWidget
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor


class Canvas(QWidget):
    def __init__(self, log_fn):
        super().__init__()
        self.log = log_fn
        self.pos = None
        self.pressed = False
        self.angle = 0
        self.setMinimumHeight(180)
        self.setMouseTracking(True)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(230, 240, 255))
        p.drawText(10, 20, "paintEvent — двигайте мышь, нажимайте кнопку")
        cx, cy = self.width() // 2, self.height() // 2
        p.drawArc(cx - 40, cy - 40, 80, 80, self.angle * 16, 100 * 16)
        if self.pos:
            color = QColor(255, 80, 80) if self.pressed else QColor(80, 200, 80)
            p.setBrush(color)
            p.drawEllipse(self.pos, 12, 12)

    def mouseMoveEvent(self, event):
        self.pos = event.pos()
        self.update()

    def mousePressEvent(self, event):
        self.pressed = True
        self.log(f"Canvas: нажатие мыши ({event.x()}, {event.y()})")
        self.update()

    def mouseReleaseEvent(self, event):
        self.pressed = False
        self.update()


class DynamicArea(QWidget):
    def __init__(self, log_fn):
        super().__init__()
        self.log = log_fn
        self.count = 0
        self.setMinimumHeight(150)
        self.setStyleSheet("background: #f0f0f0; border: 1px solid #aaa;")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.count += 1
            n = self.count
            btn = QPushButton(f"Кнопка {n}", self)
            btn.move(event.x() - 40, event.y() - 14)
            btn.resize(80, 28)
            r, g, b = random.randint(130, 255), random.randint(130, 255), random.randint(130, 255)
            btn.setStyleSheet(f"background: rgb({r},{g},{b})")
            btn.clicked.connect(lambda: self.log(f"Динамическая кнопка {n} нажата!"))
            btn.show()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная работа №1")
        self.resize(900, 650)
        self._setup_menu()
        self._setup_ui()
        self._setup_timers()

    def _setup_menu(self):
        menu = self.menuBar()
        file_m = menu.addMenu("Файл")
        act_exit = QAction("Выход", self)
        act_exit.triggered.connect(self.close)
        file_m.addAction(act_exit)

        edit_m = menu.addMenu("Правка")
        act_prog = QAction("Программно нажать Кнопку 1", self)
        act_prog.triggered.connect(lambda: self.btn1.click())
        edit_m.addAction(act_prog)

        help_m = menu.addMenu("Справка")
        act_about = QAction("О программе", self)
        act_about.triggered.connect(lambda: QMessageBox.about(self, "О программе", "Лабораторная работа №1\nPyQt5"))
        help_m.addAction(act_about)

    def _setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)

        tabs = QTabWidget()
        tabs.addTab(self._tab_controls(), "Элементы управления")
        tabs.addTab(self._tab_dynamic(), "Рисование и динамика")
        tabs.currentChanged.connect(lambda i: self.log(f"Вкладка: {tabs.tabText(i)}"))
        vbox.addWidget(tabs)

        log_box = QGroupBox("Лог событий")
        log_layout = QVBoxLayout(log_box)
        self.log_edit = QTextEdit()
        self.log_edit.setReadOnly(True)
        self.log_edit.setMaximumHeight(100)
        log_layout.addWidget(self.log_edit)
        vbox.addWidget(log_box)

    def _tab_controls(self):
        w = QWidget()
        hbox = QHBoxLayout(w)

        g1 = QGroupBox("Кнопки")
        v1 = QVBoxLayout(g1)
        self.btn1 = QPushButton("Кнопка 1 — красная")
        self.btn2 = QPushButton("Кнопка 2 — зелёная")
        self.btn3 = QPushButton("Кнопка 3 — синяя")
        for b in (self.btn1, self.btn2, self.btn3):
            b.clicked.connect(self._btn_handler)
            v1.addWidget(b)

        self.chk = QCheckBox("Кнопки активны")
        self.chk.setChecked(True)
        self.chk.stateChanged.connect(self._toggle_btns)
        v1.addWidget(self.chk)
        v1.addStretch()

        g2 = QGroupBox("Текст")
        v2 = QVBoxLayout(g2)
        self.lbl = QLabel("Нажмите кнопку")
        self.lbl.setAlignment(Qt.AlignCenter)
        self.lbl.setStyleSheet("border: 1px solid #aaa; padding: 4px;")
        self.edit = QLineEdit()
        self.edit.setPlaceholderText("Введите текст...")
        self.edit.textChanged.connect(lambda t: self.lbl.setText(t or "(пусто)"))
        self.combo = QComboBox()
        self.combo.addItems(["Python", "C++", "Java", "Rust"])
        self.combo.currentTextChanged.connect(lambda t: self.log(f"ComboBox: {t}"))
        self.spin = QSpinBox()
        self.spin.setRange(0, 100)
        self.spin.valueChanged.connect(lambda v: self.log(f"SpinBox: {v}"))
        for lbl, wgt in [("Label:", self.lbl), ("LineEdit:", self.edit),
                          ("ComboBox:", self.combo), ("SpinBox:", self.spin)]:
            v2.addWidget(QLabel(lbl))
            v2.addWidget(wgt)
        v2.addStretch()

        g3 = QGroupBox("Выбор и значения")
        v3 = QVBoxLayout(g3)
        self.rb1 = QRadioButton("Вариант A")
        self.rb2 = QRadioButton("Вариант B")
        self.rb1.setChecked(True)
        self.rb1.toggled.connect(lambda: self.log(f"RadioButton: {'A' if self.rb1.isChecked() else 'B'}"))
        self.list_w = QListWidget()
        self.list_w.addItems(["Элемент 1", "Элемент 2", "Элемент 3"])
        self.list_w.itemClicked.connect(lambda i: self.log(f"List: {i.text()}"))
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.progress = QProgressBar()
        self.slider.valueChanged.connect(self.progress.setValue)
        for wgt in (self.rb1, self.rb2, QLabel("ListWidget:"), self.list_w,
                    QLabel("Slider → ProgressBar:"), self.slider, self.progress):
            v3.addWidget(wgt)
        v3.addStretch()

        hbox.addWidget(g1)
        hbox.addWidget(g2)
        hbox.addWidget(g3)
        return w

    def _tab_dynamic(self):
        w = QWidget()
        vbox = QVBoxLayout(w)
        vbox.addWidget(QLabel("Таймер анимирует дугу. Нажмите кнопки для управления."))

        self.canvas = Canvas(self.log)
        vbox.addWidget(self.canvas)

        hbox = QHBoxLayout()
        btn_start = QPushButton("Запустить таймер")
        btn_stop = QPushButton("Остановить таймер")
        btn_stop.setEnabled(False)
        btn_start.clicked.connect(lambda: (self.timer.start(30), btn_start.setDisabled(True), btn_stop.setEnabled(True), self.log("Таймер запущен")))
        btn_stop.clicked.connect(lambda: (self.timer.stop(), btn_start.setEnabled(True), btn_stop.setDisabled(True), self.log("Таймер остановлен")))
        hbox.addWidget(btn_start)
        hbox.addWidget(btn_stop)
        vbox.addLayout(hbox)

        vbox.addWidget(QLabel("Кликните ниже — появится кнопка:"))
        self.dyn = DynamicArea(self.log)
        vbox.addWidget(self.dyn)
        btn_clear = QPushButton("Очистить")
        btn_clear.clicked.connect(self._clear_dyn)
        vbox.addWidget(btn_clear)
        return w

    def _setup_timers(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)


    def _btn_handler(self):
        colors = {self.btn1: ("#fcc", "Кнопка 1"), self.btn2: ("#cfc", "Кнопка 2"), self.btn3: ("#ccf", "Кнопка 3")}
        color, name = colors[self.sender()]
        self.lbl.setText(f"Нажата: {name}")
        self.lbl.setStyleSheet(f"background: {color}; border: 1px solid #aaa;")
        self.log(f"Нажата: {name}")

    def _toggle_btns(self, state):
        on = state == Qt.Checked
        for b in (self.btn1, self.btn2, self.btn3):
            b.setEnabled(on)

    def _tick(self):
        self.canvas.angle = (self.canvas.angle + 3) % 360
        self.canvas.update()

    def _clear_dyn(self):
        for b in self.dyn.findChildren(QPushButton):
            b.deleteLater()
        self.dyn.count = 0

    def log(self, msg):
        self.log_edit.append(f"▶ {msg}")


    def keyPressEvent(self, event):
        self.log(f"keyPress: «{event.text() or event.key()}»")
        super().keyPressEvent(event)

    def resizeEvent(self, event):
        s = event.size()
        self.statusBar().showMessage(f"Размер окна: {s.width()}×{s.height()}")
        super().resizeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
