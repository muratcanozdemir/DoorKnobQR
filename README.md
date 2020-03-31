1) Install ZBar # brew install zbar
2) Make virtual environment and install OpenCV, pyZbar for QR code scanning, imutils for webcam and picamear streaming, flask to show it on the browser, psycopg2 to make connections to Postgres # pip3 install opencv-contrib-python pyzbar imutils flask  psycopg2-binary
3) Go with your business of writing your code to generate QR, scan QR and show webcamvideostream in the browser using Flask
4) Run Docker for PostgreSQL: docker run -P -p <IP><PORT>:<PORT> -e POSTGRES_PASSWORD="secret" --name postgres postgres:latest