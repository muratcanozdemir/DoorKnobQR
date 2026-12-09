import csv

import pygame
import segno

from doorknobqr.camera import DemoCamera
from doorknobqr.scanner import Scanner
from doorknobqr.storage import CsvStore
from doorknobqr.web import create_app


def qr_frame(tmp_path, text):
    path = tmp_path / "qr.png"
    segno.make_qr(text).save(str(path), scale=8)
    return pygame.image.load(path)


def test_scan_records_once_within_cooldown(tmp_path):
    log = tmp_path / "log.csv"
    scanner = Scanner(DemoCamera(), CsvStore(log))
    frame = qr_frame(tmp_path, "Visitor, guest")

    assert scanner.process(frame.copy()) == ["Visitor, guest"]
    scanner.process(frame.copy())

    with log.open(newline="") as file:
        assert [row[1] for row in csv.reader(file)] == ["Visitor, guest"]


def test_failed_save_is_retried(tmp_path):
    class FlakyStore:
        saved = []
        fail = True

        def save(self, data):
            if self.fail:
                self.fail = False
                raise OSError("database down")
            self.saved.append(data)

    store = FlakyStore()
    scanner = Scanner(DemoCamera(), store)
    for _ in range(2):
        scanner.process(qr_frame(tmp_path, "Relative"))

    assert store.saved == ["Relative"]


def test_demo_images_load_and_one_decodes(tmp_path):
    scanner = Scanner(DemoCamera(), CsvStore(tmp_path / "log.csv"))
    assert any([scanner.process(frame.copy()) for frame in scanner.camera.frames])


def test_web_serves_page_and_jpeg_stream(tmp_path):
    scanner = Scanner(DemoCamera(), CsvStore(tmp_path / "log.csv"))
    scanner.start()
    try:
        client = create_app(scanner).test_client()
        assert b'src="/video_feed"' in client.get("/").data
        part = next(iter(client.get("/video_feed").response))
        assert part.startswith(b"--frame\r\nContent-Type: image/jpeg\r\n\r\n\xff\xd8")
    finally:
        scanner.stop()
