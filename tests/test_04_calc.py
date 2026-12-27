from input_tab import InputTab


def test_waste_seeds_sales_formulas():
    tab = InputTab()
    tab.crop.setCurrentText('Пшеница')
    tab.area.setText('100')
    tab.yield_.setText('40')
    assert round(tab._waste(), 2) == 120
    assert tab._seeds() == 250
    assert round(tab._sales(), 2) == 3630
