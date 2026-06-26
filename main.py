# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify
import requests
import socket

app = Flask(__name__)

# ================= SOURCE =================

SOURCE_API = "https://necessary-ensemble-view-set.trycloudflare.com/search"

# คีย์ของเว็บหลัก
SOURCE_KEY = "KEY-8589AFF99B19"

# ================= NETWORK =================

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# ================= SEARCH =================

@app.route("/search", methods=["GET", "POST"])
def search():

    if request.method == "GET":
        id_card = request.args.get("id_card", "")

    else:
        body = request.get_json(silent=True) or {}
        id_card = body.get("id_card", "")

    if not id_card.isdigit() or len(id_card) != 13:

        return jsonify({
            "ok": False,
            "error": "เลขบัตรประชาชนต้องมี 13 หลัก"
        }), 400

    try:

        r = requests.get(
            SOURCE_API,
            params={
                "id_card": id_card,
                "key": SOURCE_KEY
            },
            timeout=60
        )

        r.raise_for_status()

        source = r.json()

    except Exception as e:

        return jsonify({
            "ok": False,
            "error": "API หลักตอบกลับไม่ได้",
            "detail": str(e)
        }), 502

    parsed = (
        source
        .get("results", {})
        .get("opec_regis_student", {})
        .get("data", {})
        .get("parsed", {})
    )

    student = parsed.get("student", {})
    father = parsed.get("father", {})
    mother = parsed.get("mother", {})

    return jsonify({

        "ok": True,

        "เลขบัตรประชาชน":
            student.get("id_card"),

        "ข้อมูลนักเรียน":
            student,

        "ข้อมูลบิดา":
            father,

        "ข้อมูลมารดา":
            mother

    })

# ================= STATUS =================

@app.route("/status")
def status():

    return jsonify({
        "server": "online"
    })

# ================= HOME =================

@app.route("/")
def home():

    ip = get_local_ip()

    return jsonify({
        "server": "online",
        "local_url": "http://127.0.0.1:8005",
        "network_url": f"http://{ip}:8005",
        "status_url": f"http://{ip}:8005/status",
        "search_example": f"http://{ip}:8005/search?id_card=1234567890123"
    })

# ================= RUN =================

if __name__ == "__main__":

    ip = get_local_ip()

    print("\n" + "=" * 70)
    print("SERVER ONLINE")
    print("=" * 70)
    print(f"LOCAL URL   : http://127.0.0.1:8005")
    print(f"NETWORK URL : http://{ip}:8005")
    print(f"STATUS URL  : http://{ip}:8005/status")
    print(f"SEARCH URL  : http://{ip}:8005/search?id_card=1234567890123")
    print("=" * 70 + "\n")

    app.run(
        host="0.0.0.0",
        port=8005,
        debug=False
  )
