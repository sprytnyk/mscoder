import json

import pytest
from PySide6.QtCore import QBuffer, QCoreApplication, QEvent, QIODevice, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtTest import QSignalSpy

from mscoder import __version__, theme
from mscoder.__main__ import MSCoder
from mscoder.releases import MAX_BYTES
from mscoder.services.updates import Newer, read_latest
from mscoder.translations import en, uk


@pytest.mark.parametrize(
    ("tag", "current", "result"),
    [
        ("v0.10.0", "0.9.0", Newer("0.10.0")),
        ("v1.0.0", "0.0.0", Newer("1.0.0")),
        ("v1.2.3", "1.2.3", "up_to_date"),
        ("v1.2.3", "1.2.4", "up_to_date"),
        ("v1.2.3", "invalid", "failed"),
        ("1.2.3", "1.0.0", "failed"),
        ("v1.2.3-rc1", "1.0.0", "failed"),
        ("v1.02.3", "1.0.0", "failed"),
        ("v1.2", "1.0.0", "failed"),
        (None, "1.0.0", "failed"),
    ],
)
def test_release_tags(tag, current, result):
    body = json.dumps({"tag_name": tag}).encode()
    assert read_latest(body, current) == result


@pytest.mark.parametrize("body", [b"", b"[]", b"{}", b"rate limited", b"\xff"])
def test_invalid_response(body):
    assert read_latest(body, "0.1.0") == "failed"


class Reply(QBuffer):
    finished = Signal()
    error_code = QNetworkReply.NetworkError.NoError

    def error(self):
        return self.error_code

    def complete(self, body):
        self.setData(body)
        self.open(QIODevice.OpenModeFlag.ReadOnly)
        self.finished.emit()


@pytest.fixture
def replies(monkeypatch):
    pending = []

    def get(manager, request):
        assert request.url().toString() == (
            "https://api.github.com/repos/sprytnyk/mscoder/releases/latest"
        )
        assert request.transferTimeout() == 15_000
        agent = request.header(QNetworkRequest.KnownHeaders.UserAgentHeader)
        assert agent == f"MSCoder/{__version__}"
        reply = Reply(manager)
        pending.append(reply)
        return reply

    monkeypatch.setattr(QNetworkAccessManager, "get", get)
    return pending


def test_check_on_first_visit_keeps_result_and_translates_it(window, replies):
    window.show()
    tab = window.about_tab
    assert not replies
    window.tabs.setCurrentWidget(tab)
    assert tab.status.text() == en.ABOUT["update_checking"]
    assert tab.spinner.timer.isActive()
    window.tabs.setCurrentIndex(0)
    assert not tab.spinner.timer.isActive()
    window.tabs.setCurrentWidget(tab)
    window.language_buttons["uk"].click()
    assert tab.status.text() == uk.ABOUT["update_checking"]
    assert len(replies) == 1
    replies[0].complete(b'{"tag_name":"v100.0.0"}')
    assert not tab.spinner.isVisible()
    assert tab.status.openExternalLinks()
    url = "https://github.com/sprytnyk/mscoder/releases/tag/v100.0.0"
    for lang, tr in [("uk", uk), ("en", en)]:
        window.language_buttons[lang].click()
        assert tab.status.text() == tr.ABOUT["update_newer"].format(
            version="100.0.0", url=url
        )
    window.tabs.setCurrentIndex(0)
    window.tabs.setCurrentWidget(tab)
    assert len(replies) == 1


@pytest.mark.parametrize("failure", ["timeout", "oversize", "invalid"])
def test_retry_only_when_about_reopens(window, replies, failure):
    tab = window.about_tab
    window.tabs.setCurrentWidget(tab)
    body = b'{"tag_name":"v0.0.0"}'
    if failure == "timeout":
        replies[0].error_code = QNetworkReply.NetworkError.TimeoutError
    elif failure == "oversize":
        body += b" " * MAX_BYTES
    else:
        body = b"invalid"
    replies[0].complete(body)
    assert tab.status.text() == en.ABOUT["update_failed"]
    window.language_buttons["uk"].click()
    assert tab.status.text() == uk.ABOUT["update_failed"]
    assert len(replies) == 1
    window.tabs.setCurrentIndex(0)
    window.tabs.setCurrentWidget(tab)
    assert len(replies) == 2
    replies[1].complete(b'{"tag_name":"v0.0.0"}')
    assert tab.status.text() == uk.ABOUT["update_none"]
    window.tabs.setCurrentIndex(0)
    window.tabs.setCurrentWidget(tab)
    assert len(replies) == 2


def test_rendered_links_follow_theme_changes(window, replies, app):
    window.show()
    tab = window.about_tab
    window.tabs.setCurrentWidget(tab)
    replies[0].complete(b'{"tag_name":"v100.0.0"}')
    for selected in (theme.LIGHT, theme.DARK, theme.LIGHT):
        selector = window.theme_selector
        selector.setCurrentIndex(selector.findData(selected.name))
        app.processEvents()
        for label in (tab.author, tab.guide, tab.status):
            image = label.grab().toImage()
            assert any(
                image.pixelColor(x, y).name() == selected.focus
                for y in range(image.height())
                for x in range(image.width())
            )
    assert len(replies) == 1


def test_destroying_window_destroys_pending_request(app, replies):
    window = MSCoder()
    window.tabs.setCurrentWidget(window.about_tab)
    destroyed = QSignalSpy(replies[0].destroyed)
    window.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert destroyed.count() == 1
