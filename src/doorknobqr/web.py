from flask import Flask, Response, render_template

from .scanner import Scanner


def create_app(scanner: Scanner) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/video_feed")
    def video_feed():
        parts = (
            b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"
            for jpeg in scanner.frames()
        )
        return Response(parts, mimetype="multipart/x-mixed-replace; boundary=frame")

    return app
