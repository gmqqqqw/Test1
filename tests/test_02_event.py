from PyQt5.QtWidgets import QMessageBox, QPushButton

from input_tab import InputTab


def find_button(tab, text):
    for button in tab.findChildren(QPushButton):
        if button.text() == text:
            return button
    raise AssertionError(f'Кнопка не найдена: {text}')


def test_calc_buttons_fill_separate_fields():
    tab = InputTab()
    tab.crop.setCurrentText('Пшеница')
    tab.area.setText('100')
    tab.yield_.setText('40')

    find_button(tab, 'Объём производства').click()
    find_button(tab, 'Зерноотходы').click()
    find_button(tab, 'Норма посева').click()
    find_button(tab, 'Объём на семена').click()
    find_button(tab, 'Реализация').click()

    assert '4000.00' in tab.volume_field.text()
    assert '120.00' in tab.waste_field.text()
    assert '2.50' in tab.norm_field.text()
    assert '250.00' in tab.seeds_field.text()
    assert '3630.00' in tab.sales_field.text()


def test_invalid_input_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(QMessageBox, 'warning', lambda *a, **kw: warnings.append(a))

    tab = InputTab()
    find_button(tab, 'Объём производства').click()

    assert len(warnings) == 1
