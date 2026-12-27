from input_tab import InputTab


def test_volume_formula():
    tab = InputTab()
    tab.area.setText('100')
    tab.yield_.setText('40')
    assert tab._volume() == 4000


def test_seed_norm_and_seed_volume():
    tab = InputTab()
    tab.crop.setCurrentText('Ячмень')
    tab.area.setText('80')
    assert tab._norm() == 2.9
    assert round(tab._seeds(), 2) == 232.0
