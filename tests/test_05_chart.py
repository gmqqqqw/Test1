from types import SimpleNamespace

import database
from chart_tab import ChartTab


def add_plans():
    database.session.add_all([
        database.CropPlan(
            crop='Пшеница', year=2025, area=100, yield_=40,
            volume=4000, waste=120, seeds=250, sales=3630,
        ),
        database.CropPlan(
            crop='Ячмень', year=2025, area=80, yield_=35,
            volume=2800, waste=84, seeds=232, sales=2484,
        ),
        database.CropPlan(
            crop='Пшеница', year=2026, area=50, yield_=30,
            volume=1500, waste=45, seeds=125, sales=1330,
        ),
    ])
    database.session.commit()


def test_draw_filters_and_sums_values():
    add_plans()
    tab = ChartTab()
    tab.f_crop.setCurrentText('Пшеница')
    tab.f_year.setCurrentText('2025')
    tab.draw()

    assert tab._names == ['Зерноотходы', 'Семена', 'Реализация']
    assert tab._values == [120, 250, 3630]
    assert len(tab._bars) == 3


def test_click_bar_sets_title():
    add_plans()
    tab = ChartTab()
    tab.f_crop.setCurrentText('Пшеница')
    tab.f_year.setCurrentText('2025')
    tab.draw()

    ax = tab.canvas.figure.axes[0]
    bar = tab._bars[0]
    center = ax.transData.transform((
        bar.get_x() + bar.get_width() / 2,
        bar.get_y() + bar.get_height() / 2,
    ))
    event = SimpleNamespace(inaxes=ax, x=center[0], y=center[1])
    tab.on_click(event)

    assert 'Зерноотходы' in tab.windowTitle()
    assert '120.00' in tab.windowTitle()
