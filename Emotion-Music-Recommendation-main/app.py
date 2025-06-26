from flask import Flask, render_template, Response, jsonify
from camera import *
import threading
import sys

app = Flask(__name__)

headings = ("Name", "Album", "Artist")
df1 = music_rec()
df1 = df1.head(15)

@app.route('/')
def index():
    return render_template('index.html', headings=headings, data=df1)

def gen(camera):
    while True:
        global df1
        frame, df1 = camera.get_frame()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(gen(VideoCamera()), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/t')
def gen_table():
    return df1.to_json(orient='records')

# This function will run in the Flask thread
def run_flask():
    app.run(port=5000, use_reloader=False)

if __name__ == '__main__':
    app.debug = True
    
    # Start Flask in a background thread with reloader disabled
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    print("Flask server running on http://localhost:5000")
    
    # Let Streamlit continue running in the main thread
    # Don't try to manually import or run Streamlit here
    # This file should be executed with: streamlit run app.py
    
    # Keep the main thread alive
    try:
        # This keeps the main thread alive without blocking Streamlit
        while flask_thread.is_alive():
            flask_thread.join(timeout=1.0)
    except KeyboardInterrupt:
        print("Shutting down...")
        # Stop the camera stream
        VideoCamera().stop()
        sys.exit(0)