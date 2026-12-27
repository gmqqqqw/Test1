import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ.setdefault(
    'MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'finansi-matplotlib')
)

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest
from PyQt5.QtWidgets import QApplication


@pytest.fixture(scope='session', autouse=True)
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    import chart_tab
    import database
    import input_tab

    engine = create_engine('sqlite:///:memory:')
    database.Base.metadata.create_all(engine)
    sess = sessionmaker(bind=engine)()

    for module in (database, input_tab, chart_tab):
        monkeypatch.setattr(module, 'session', sess)

    yield sess
    sess.close()
