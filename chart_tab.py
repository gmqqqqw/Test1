from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from database import CROPS, CropPlan, session


class ChartTab(QWidget):
    def __init__(self):
        super().__init__()
        self._bars = []
        self._names = []
        self._values = []

        lay = QVBoxLayout(self)

        self.f_crop = QComboBox()
        self.f_crop.addItem('Все')
        self.f_crop.addItems(CROPS)
        self.f_year = QComboBox()
        self._reload_years()
        button = QPushButton('Гистограмма распределения урожая')
        button.clicked.connect(self.draw)

        filters = QHBoxLayout()
        for widget in (
            QLabel('Культура:'), self.f_crop,
            QLabel('Год:'), self.f_year, button,
        ):
            filters.addWidget(widget)
        lay.addLayout(filters)

        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        lay.addWidget(self.canvas)

        self.canvas.mpl_connect('button_press_event', self.on_click)
        self.canvas.mpl_connect('motion_notify_event', self.on_move)

    def _reload_years(self):
        years = sorted({row.year for row in session.query(CropPlan).all()})
        current = self.f_year.currentText() if hasattr(self, 'f_year') else 'Все'
        self.f_year.clear()
        self.f_year.addItem('Все')
        for year in years:
            self.f_year.addItem(str(year))
        index = self.f_year.findText(current)
        if index >= 0:
            self.f_year.setCurrentIndex(index)

    def draw(self):
        self._reload_years()
        query = session.query(CropPlan)
        crop = self.f_crop.currentText()
        year = self.f_year.currentText()
        if crop != 'Все':
            query = query.filter(CropPlan.crop == crop)
        if year != 'Все':
            query = query.filter(CropPlan.year == int(year))
        rows = query.all()

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        self._bars = []
        self._names = ['Зерноотходы', 'Семена', 'Реализация']
        self._values = [0.0, 0.0, 0.0]
        if rows:
            self._values = [
                sum(row.waste for row in rows),
                sum(row.seeds for row in rows),
                sum(row.sales for row in rows),
            ]
            bars = ax.barh(
                self._names,
                self._values,
                color=['#d9822b', '#4a90d9', '#2e8b57'],
            )
            self._bars = list(bars)
            ax.set_xlabel('Объём, ц')
            ax.set_title('Распределение урожая')
            ax.grid(axis='x', alpha=0.3)
            ax.axvline(0, color='black', linewidth=0.8)
        else:
            ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
        self.figure.tight_layout()
        self.canvas.draw()

    def on_click(self, event):
        if event.inaxes and self._bars:
            for bar, name, value in zip(self._bars, self._names, self._values):
                if bar.contains(event)[0]:
                    self.window().setWindowTitle(f'{name}: {value:.2f} ц')
                    break

    def on_move(self, event):
        if event.inaxes and self._bars:
            over = any(bar.contains(event)[0] for bar in self._bars)
            self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)
