from collections.abc import Callable

from PySide6.QtCore import QObject, QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from . import __version__
from .services.updates import REPOSITORY, Result, read_latest

LATEST_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
MAX_BYTES = 1_000_000


def check_for_update(parent: QObject, done: Callable[[Result], None]) -> None:
    request = QNetworkRequest(QUrl(LATEST_URL))
    request.setTransferTimeout(15_000)
    request.setHeader(
        QNetworkRequest.KnownHeaders.UserAgentHeader, f"MSCoder/{__version__}"
    )
    manager = QNetworkAccessManager(parent)
    reply = manager.get(request)

    def finish() -> None:
        manager.deleteLater()
        if reply.error() != QNetworkReply.NetworkError.NoError:
            done("failed")
            return
        body = bytes(reply.read(MAX_BYTES + 1))
        done(read_latest(body, __version__) if len(body) <= MAX_BYTES else "failed")

    reply.finished.connect(finish)
