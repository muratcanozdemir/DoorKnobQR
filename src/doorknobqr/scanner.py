"""Reads frames, finds QR codes, records check-ins and publishes JPEG frames."""

import io
import logging
import threading
import time

import pygame
import zxingcpp

from .camera import Camera
from .storage import Store

log = logging.getLogger(__name__)

RED = (255, 0, 0)


class Scanner:
    def __init__(self, camera: Camera, store: Store, cooldown: float = 60.0):
        self.camera = camera
        self.store = store
        self.cooldown = cooldown
        self._last_seen: dict[str, float] = {}
        self._jpeg: bytes | None = None
        self._frame_number = 0
        self._new_frame = threading.Condition()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def process(self, frame: pygame.Surface) -> list[str]:
        """Outline the QR codes in the frame and record the new ones."""
        found = []
        pixels = pygame.surfarray.array3d(frame).swapaxes(0, 1)
        for code in zxingcpp.read_barcodes(pixels, formats=zxingcpp.BarcodeFormat.QRCode):
            p = code.position
            corners = [p.top_left, p.top_right, p.bottom_right, p.bottom_left]
            pygame.draw.polygon(frame, RED, [(c.x, c.y) for c in corners], width=3)
            self._record(code.text)
            found.append(code.text)
        return found

    def _record(self, data: str) -> None:
        # A code counts again only after it has been out of view for `cooldown` seconds.
        now = time.monotonic()
        last = self._last_seen.get(data)
        if last is None or now - last >= self.cooldown:
            try:
                self.store.save(data)
            except Exception:
                log.exception("Could not save check-in; will retry on the next frame")
                return
            log.info("Checked in: %r", data)
        self._last_seen[data] = now

    def run(self) -> None:
        """Scan until stop() is called."""
        while not self._stop.is_set():
            try:
                frame = self.camera.read()
                self.process(frame)
                encoded = io.BytesIO()
                pygame.image.save(frame, encoded, "frame.jpg")
            except Exception:
                log.exception("Frame failed")
                self._stop.wait(1)
                continue
            with self._new_frame:
                self._jpeg = encoded.getvalue()
                self._frame_number += 1
                self._new_frame.notify_all()

    def start(self) -> None:
        self._thread = threading.Thread(target=self.run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)
        self.camera.close()

    def frames(self):
        """Yield each new JPEG frame. A slow reader skips frames."""
        seen = 0
        while not self._stop.is_set():
            with self._new_frame:
                if self._frame_number == seen:
                    self._new_frame.wait(timeout=1)
                if self._frame_number == seen:
                    continue
                seen, jpeg = self._frame_number, self._jpeg
            yield jpeg
