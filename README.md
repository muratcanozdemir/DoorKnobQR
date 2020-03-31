1) Install ZBar # brew install zbar
2) Make virtual environment and install OpenCV, pyZbar # pip3 install opencv-contrib-python pyzbar imutils flask  psycopg2-binary
3) Go with your business of writing your code to generate QR, scan QR and show webcamvideostream in the browser using Flask
4) Run Docker for PostgreSQL: docker run -P -p 127.0.0.1:5432:5432 -e POSTGRES_PASSWORD="1234" --name postgres postgres:latest