"use strict";

const KEY = "doorknobqr.checkins";
const COOLDOWN_MS = 60_000; // same rule as the Python app

const $ = (id) => document.getElementById(id);
const canvas = $("view");
const context = canvas.getContext("2d", { willReadFrequently: true });
const video = document.createElement("video");
const lastSeen = new Map();
let stream = null;

const load = () => JSON.parse(localStorage.getItem(KEY) || "[]");

function render() {
    const rows = load().reverse().map(({ time, data }) => {
        const row = document.createElement("tr");
        for (const text of [new Date(time).toLocaleString(), data]) {
            row.insertCell().textContent = text;
        }
        return row;
    });
    $("log").replaceChildren(...rows);
}

function record(data) {
    const now = Date.now();
    const last = lastSeen.get(data);
    lastSeen.set(data, now);
    if (last !== undefined && now - last < COOLDOWN_MS) return;
    localStorage.setItem(KEY, JSON.stringify([...load(), { time: new Date(now).toISOString(), data }]));
    $("status").textContent = `Checked in: ${data}`;
    render();
}

// Draw a frame, then outline and record the QR code in it, if any.
function scan(source, width, height) {
    canvas.width = width;
    canvas.height = height;
    canvas.classList.add("live");
    context.drawImage(source, 0, 0, width, height);
    const code = jsQR(context.getImageData(0, 0, width, height).data, width, height);
    if (!code?.data) return false;

    const { topLeftCorner, topRightCorner, bottomRightCorner, bottomLeftCorner } = code.location;
    context.beginPath();
    for (const p of [topLeftCorner, topRightCorner, bottomRightCorner, bottomLeftCorner]) {
        context.lineTo(p.x, p.y);
    }
    context.closePath();
    context.lineWidth = 3;
    context.strokeStyle = "red";
    context.stroke();
    record(code.data);
    return true;
}

function tick() {
    if (!stream) return;
    if (video.readyState >= video.HAVE_CURRENT_DATA) {
        scan(video, video.videoWidth, video.videoHeight);
    }
    requestAnimationFrame(tick);
}

function stop() {
    stream?.getTracks().forEach((track) => track.stop());
    stream = null;
    canvas.classList.remove("live");
    $("start").disabled = false;
    $("stop").disabled = true;
}

$("start").addEventListener("click", async () => {
    $("start").disabled = true;
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
        video.srcObject = stream;
        video.playsInline = true;
        await video.play();
        $("stop").disabled = false;
        $("status").textContent = "Scanning";
        tick();
    } catch (error) {
        stop();
        $("status").textContent = `Camera unavailable: ${error.message}`;
    }
});

$("stop").addEventListener("click", stop);

$("file").addEventListener("change", async (event) => {
    const [file] = event.target.files;
    if (!file) return;
    stop();
    try {
        const image = await createImageBitmap(file);
        const scale = Math.min(1, 1000 / Math.max(image.width, image.height));
        const found = scan(image, Math.round(image.width * scale), Math.round(image.height * scale));
        if (!found) $("status").textContent = "No QR code found in that picture";
    } catch {
        $("status").textContent = "That file is not a readable picture";
    }
    event.target.value = "";
});

$("download").addEventListener("click", () => {
    // Quote every field, and keep spreadsheets from running a code as a formula.
    const quote = (text) => `"${text.replace(/^[=+\-@\t\r]/, "'$&").replaceAll('"', '""')}"`;
    const csv = load().map(({ time, data }) => `${quote(time)},${quote(data)}\r\n`).join("");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    link.download = "checkins.csv";
    link.click();
    URL.revokeObjectURL(link.href);
});

$("clear").addEventListener("click", () => {
    if (!confirm("Delete all check-ins stored on this device?")) return;
    localStorage.removeItem(KEY);
    lastSeen.clear();
    render();
});

render();
