# GDDownloader

GDDownloader downloads a Geometry Dash level and saves it as a `.gmd` file.

## Requirements

- Python 3.9 or newer

## Installation

```bash
python -m pip install .
```

For development:

```bash
python -m pip install -e .
```

## Usage

Pass a numeric level ID:

```bash
gddownloader 128
```

You can also run the script directly:

```bash
python downloader.py 128
```

If no level ID is provided, the program prompts for one.

The downloaded file uses the level name and ID in its filename.

## Testing

```bash
python -m unittest discover -v
```
