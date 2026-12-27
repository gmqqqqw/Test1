from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from database import CROPS, SEED_NORMS, CropPlan, session


class InputTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        self.header = QLabel('Расчёт плана продажи продукции растениеводства')
        self.header.setStyleSheet('font-weight: bold;')
        lay.addWidget(self.header)

        self.crop = QComboBox()
        self.crop.addItems(CROPS)
        self.year = QSpinBox()
        self.year.setRange(2020, 2030)
        self.year.setValue(2025)
        self.area = QLineEdit()
        self.area.setPlaceholderText('Площадь посева, га')
        self.yield_ = QLineEdit()
        self.yield_.setPlaceholderText('Урожайность, ц/га')

        for label, widget in [
            ('Культура:', self.crop),
            ('Год посева:', self.year),
            ('Площадь посева:', self.area),
            ('Урожайность:', self.yield_),
        ]:
            row = QHBoxLayout()
            row.addWidget(QLabel(label))
            row.addWidget(widget)
            lay.addLayout(row)

        self.volume_field = self._result_field()
        self.waste_field = self._result_field()
        self.norm_field = self._result_field()
        self.seeds_field = self._result_field()
        self.sales_field = self._result_field()

        for label, field in [
            ('Объём производства:', self.volume_field),
            ('Зерноотходы:', self.waste_field),
            ('Норма посева:', self.norm_field),
            ('Объём на семена:', self.seeds_field),
            ('Реализация:', self.sales_field),
        ]:
            row = QHBoxLayout()
            row.addWidget(QLabel(label))
            row.addWidget(field)
            lay.addLayout(row)

        for text, handler in [
            ('Объём производства', self.calc_volume),
            ('Зерноотходы', self.calc_waste),
            ('Норма посева', self.calc_norm),
            ('Объём на семена', self.calc_seeds),
            ('Реализация', self.calc_sales),
        ]:
            button = QPushButton(text)
            button.clicked.connect(handler)
            lay.addWidget(button)

        save_button = QPushButton('Сохранить в БД')
        save_button.clicked.connect(self.save)
        lay.addWidget(save_button)
        lay.addStretch()

    def _result_field(self):
        field = QLineEdit()
        field.setReadOnly(True)
        field.setText('—')
        return field

    def _area(self):
        try:
            area = float(self.area.text())
        except ValueError:
            return None
        if area <= 0:
            return None
        return area

    def _yield(self):
        try:
            yield_ = float(self.yield_.text())
        except ValueError:
            return None
        if yield_ <= 0:
            return None
        return yield_

    def _volume(self):
        area = self._area()
        yield_ = self._yield()
        if area is None or yield_ is None:
            return None
        return area * yield_

    def _waste(self):
        volume = self._volume()
        if volume is None:
            return None
        return volume * 0.03

    def _norm(self):
        return SEED_NORMS[self.crop.currentText()]

    def _seeds(self):
        area = self._area()
        if area is None:
            return None
        return area * self._norm()

    def _sales(self):
        volume = self._volume()
        if volume is None:
            return None
        return volume - volume * 0.03 - self._seeds()

    def _show(self, field, value, unit):
        if value is None:
            QMessageBox.warning(self, 'Ошибка', 'Заполните числовые поля корректно')
            return
        field.setText(f'{value:.2f} {unit}')

    def calc_volume(self):
        self._show(self.volume_field, self._volume(), 'ц')

    def calc_waste(self):
        self._show(self.waste_field, self._waste(), 'ц')

    def calc_norm(self):
        self.norm_field.setText(f'{self._norm():.2f} ц/га')

    def calc_seeds(self):
        self._show(self.seeds_field, self._seeds(), 'ц')

    def calc_sales(self):
        self._show(self.sales_field, self._sales(), 'ц')

    def save(self):
        volume = self._volume()
        if volume is None:
            QMessageBox.warning(
                self, 'Ошибка', 'Заполните площадь и урожайность корректно'
            )
            return
        area = self._area()
        yield_ = self._yield()
        waste = self._waste()
        seeds = self._seeds()
        sales = self._sales()
        session.add(
            CropPlan(
                crop=self.crop.currentText(),
                year=self.year.value(),
                area=area,
                yield_=yield_,
                volume=volume,
                waste=waste,
                seeds=seeds,
                sales=sales,
            )
        )
        session.commit()
        QMessageBox.information(self, 'Готово', 'Запись сохранена')
        self.area.clear()
        self.yield_.clear()
        for field in (
            self.volume_field,
            self.waste_field,
            self.norm_field,
            self.seeds_field,
            self.sales_field,
        ):
            field.setText('—')
