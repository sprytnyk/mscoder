.PHONY: clean build test run icons gif all

all: build

test:
	uv run pytest

# start the app from source
run:
	uv run python -m mscoder

# remake assets/icon.ico and assets/icon.icns from assets/icon.svg
icons:
	QT_QPA_PLATFORM=offscreen uv run python scripts/make_icons.py

# Rebuild the README demo at assets/mscoder/tabs.gif. Requires ffmpeg.
gif:
	QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 uv run python -m scripts.make_gif

clean:
	rm -rf build dist __pycache__ icon.iconset .pytest_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.spec~" -delete

build:
	uv run pyinstaller mscoder.spec --clean
