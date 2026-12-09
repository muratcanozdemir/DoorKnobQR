# DoorKnobQR

Scans QR codes at the door, records each check-in, and shows the camera view in the browser.

## Run

Needs [uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run doorknobqr generate "Visitor" -o visitor.png   # make a code
uv run doorknobqr serve                               # webcam, http://127.0.0.1:5000
uv run doorknobqr serve --camera demo                 # no webcam: loops the images in data/
uv run doorknobqr scan                                # scan without the web page
```

Check-ins go to `checkins.csv` by default.

Webcam capture uses `pygame.camera`, which supports Linux and Windows,
not macOS.

## Browser test build

`site/` is a separate, browser-only version for trying things out, published to GitHub Pages by
`.github/workflows/pages.yml`. It decodes with jsQR and keeps check-ins in the browser, so it does
not exercise the Python code, `pygame` or PostgreSQL.

## PostgreSQL

```sh
export POSTGRES_PASSWORD='choose-a-password'
docker compose up -d
export DATABASE_URL="postgresql://doorknob:$POSTGRES_PASSWORD@127.0.0.1:5432/doorknob"
uv run doorknobqr serve
```

A password containing `@`, `:`, `/`, `?` or `#` must be percent-encoded in `DATABASE_URL`.

## Raspberry Pi

Install `python3-picamera2` with apt, create the environment with
`uv venv --system-site-packages`, then run `uv sync` and
`uv run doorknobqr serve --camera pi`.

## Network access

The page has no login. `--host 0.0.0.0` shows the camera to everyone on the network.

## Development

```sh
uv run pytest
uv run ruff check
```

## License

MIT, see [LICENSE](LICENSE).
