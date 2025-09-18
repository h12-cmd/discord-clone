from flask import Flask, render_template, request, redirect, session, url_for
from flask_socketio import SocketIO, join_room, leave_room, send
import os

app = Flask(__name__)
app.secret_key = "discord_clone_secret"

# Khởi tạo SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

# Trang login
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        room = request.form["room"]
        session["username"] = username
        session["room"] = room
        return redirect(url_for("chat"))
    return render_template("login.html")

# Trang chat
@app.route("/chat")
def chat():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("chat.html", username=session["username"], room=session["room"])

# SocketIO: khi user join room
@socketio.on("join")
def handle_join(data):
    room = data["room"]
    join_room(room)
    send(f"{data['username']} đã vào phòng {room}", to=room)

# SocketIO: khi user gửi message
@socketio.on("message")
def handle_message(data):
    room = data["room"]
    msg = f"{data['username']}: {data['message']}"
    send(msg, to=room)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host="0.0.0.0", port=port)
