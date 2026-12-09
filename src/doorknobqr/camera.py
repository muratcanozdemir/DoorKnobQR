"""Camera sources. Each one returns a pygame Surface from read()."""

import time
from pathlib import Path
from typing import Protocol

import pygame
import pygame.camera

DEMO_DIR = Path(__file__).resolve().parents[2] / "data"
SIZE = (640, 480)


class Camera(Protocol):
    def read(self) -> pygame.Surface: ...
    def close(self) -> None: ...


class DemoCamera:
    """Cycles through still images, one per second. Needs no hardware."""

    def __init__(self, directory: Path = DEMO_DIR):
        paths = sorted(directory.glob("*.png"))
        if not paths:
            raise RuntimeError(f"No PNG images in {directory}")
        self.frames = [self._load(path) for path in paths]

    @staticmethod
    def _load(path: Path) -> pygame.Surface:
        image = pygame.image.load(path)
        # Flatten transparency onto white, so a QR code stays readable.
        frame = pygame.Surface(image.get_size(), depth=24)
        frame.fill("white")
        frame.blit(image, (0, 0))
        return frame

    def read(self) -> pygame.Surface:
        time.sleep(0.1)
        return self.frames[int(time.monotonic()) % len(self.frames)].copy()

    def close(self) -> None:
        pass


class Webcam:
    def __init__(self, index: int = 0):
        pygame.camera.init()
        devices = pygame.camera.list_cameras()
        if index >= len(devices):
            raise RuntimeError(f"Cannot open webcam {index}: found {len(devices)}")
        self.camera = pygame.camera.Camera(devices[index], SIZE)
        self.camera.start()

    def read(self) -> pygame.Surface:
        return self.camera.get_image()

    def close(self) -> None:
        self.camera.stop()


class PiCamera:
    """Raspberry Pi camera. Needs the system package python3-picamera2."""

    def __init__(self):
        from picamera2 import Picamera2

        self.camera = Picamera2()
        # picamera2's "BGR888" is laid out as RGB in memory, which is what pygame expects.
        main = {"size": SIZE, "format": "BGR888"}
        self.camera.configure(self.camera.create_video_configuration(main=main))
        self.camera.start()

    def read(self) -> pygame.Surface:
        # picamera2 arrays are (row, column); pygame wants (column, row).
        return pygame.surfarray.make_surface(self.camera.capture_array().swapaxes(0, 1))

    def close(self) -> None:
        self.camera.close()


def open_camera(name: str) -> Camera:
    """Open "demo", "pi", or a webcam by index ("0", "1", ...)."""
    if name == "demo":
        return DemoCamera()
    if name == "pi":
        return PiCamera()
    if name.isdigit():
        return Webcam(int(name))
    raise ValueError(f"Unknown camera {name!r}: use 'demo', 'pi' or a webcam index")
