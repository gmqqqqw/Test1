from PyQt5.QtWidgets import QMessageBox

import database
from input_tab import InputTab


def test_save_writes_record(monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)

    tab = InputTab()
    tab.crop.setCurrentText('Пшеница')
    tab.year.setValue(2025)
    tab.area.setText('100')
    tab.yield_.setText('40')
    tab.save()

    records = database.session.query(database.CropPlan).all()
    assert len(records) == 1
    record = records[0]
    assert record.crop == 'Пшеница'
    assert record.year == 2025
    assert record.area == 100
    assert record.yield_ == 40
    assert record.volume == 4000
    assert round(record.waste, 2) == 120
    assert record.seeds == 250
    assert round(record.sales, 2) == 3630
