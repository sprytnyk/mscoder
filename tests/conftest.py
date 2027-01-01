import os
from pathlib import Path

import pytest
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QFileDialog, QWidget

from mscoder.__main__ import MSCoder


@pytest.fixture(scope="session")
def app(tmp_path_factory: pytest.TempPathFactory) -> QApplication:
    # Use a temporary home directory for Qt's caches.
    home = tmp_path_factory.mktemp("home")
    os.environ.update(
        HOME=str(home),
        XDG_CONFIG_HOME=str(home / ".config"),
        XDG_DATA_HOME=str(home / ".local" / "share"),
        XDG_CACHE_HOME=str(home / ".cache"),
        XDG_STATE_HOME=str(home / ".local" / "state"),
        QT_QPA_PLATFORM="offscreen",
    )
    return QApplication.instance() or QApplication([])


@pytest.fixture
def make_widget(app):
    """Create hidden widgets and delete them after each test."""
    widgets: list[QWidget] = []

    def make[Widget: QWidget](widget_type: type[Widget]) -> Widget:
        widget = widget_type()
        widgets.append(widget)
        return widget

    yield make
    for widget in reversed(widgets):
        widget.close()
        widget.deleteLater()
    # Deliver the deletion events because the tests don't run Qt's event loop.
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


@pytest.fixture
def window(make_widget) -> MSCoder:
    return make_widget(MSCoder)


@pytest.fixture
def choose_file(monkeypatch: pytest.MonkeyPatch):
    """Answer the next file dialog with this path."""

    def choose(path: Path) -> None:
        monkeypatch.setattr(
            QFileDialog, "getOpenFileName", lambda *args, **kwargs: (str(path), "")
        )

    return choose
