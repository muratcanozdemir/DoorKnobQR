import argparse
import logging
import os
from pathlib import Path

import segno

from .camera import open_camera
from .scanner import Scanner
from .storage import CsvStore, PostgresStore
from .web import create_app


def build_scanner(args: argparse.Namespace) -> Scanner:
    url = os.environ.get("DATABASE_URL")
    store = PostgresStore(url) if url else CsvStore(args.csv)
    return Scanner(open_camera(args.camera), store, cooldown=args.cooldown)


def main() -> None:
    parser = argparse.ArgumentParser(prog="doorknobqr", description="QR check-in at the door")
    commands = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--camera", default="0", help="webcam index, 'pi' or 'demo' (default: 0)")
    common.add_argument("--csv", type=Path, default=Path("checkins.csv"),
                        help="used when DATABASE_URL is not set (default: checkins.csv)")
    common.add_argument("--cooldown", type=float, default=60.0,
                        help="seconds out of view before a code counts again (default: 60)")

    serve = commands.add_parser("serve", parents=[common], help="scan and show the camera view")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=5000)

    commands.add_parser("scan", parents=[common], help="scan without the web page")

    generate = commands.add_parser("generate", help="create a QR code image")
    generate.add_argument("text")
    generate.add_argument("-o", "--output", type=Path, default=Path("qr.png"))

    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    if args.command == "generate":
        segno.make_qr(args.text, error="m").save(str(args.output), scale=10)
        return

    scanner = build_scanner(args)
    try:
        if args.command == "serve":
            scanner.start()
            create_app(scanner).run(host=args.host, port=args.port, threaded=True)
        else:
            scanner.run()
    except KeyboardInterrupt:
        pass
    finally:
        scanner.stop()
