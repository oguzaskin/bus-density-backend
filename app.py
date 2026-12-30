
import os
import time
import secrets
from functools import wraps

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

bus_data = {}
last_update = {}

# Render ortam değişkeninden alınır
API_ANAHTARI = os.environ.get("BUS_API_KEY")


# -------------------------
# API ANAHTARI KONTROLÜ
# -------------------------
def api_kontrol(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        gelen_anahtar = request.headers.get("X-API-Key", "")

        if not API_ANAHTARI or not secrets.compare_digest(
            gelen_anahtar, API_ANAHTARI
        ):
            return jsonify({
                "error": "Yetkisiz erişim"
            }), 401

        return f(*args, **kwargs)

    return decorated


# -------------------------
# ANA SAYFA
# -------------------------
@app.route("/")
def home():
    return "API çalışıyor!"


# -------------------------
# VERİ GÖNDERME
# -------------------------
@app.route("/update/<int:bus_id>", methods=["POST"])
@api_kontrol
def update_bus(bus_id):
    data = request.get_json(silent=True) or {}

    count = data.get("count", 0)

    if not isinstance(count, int) or count < 0:
        return jsonify({"error": "Geçersiz yolcu sayısı"}), 400

    bus_data[bus_id] = count
    last_update[bus_id] = time.time()

    return jsonify({
        "status": "ok",
        "bus_id": bus_id,
        "count": count
    })


# -------------------------
# TEK OTOBÜS VERİSİ
# -------------------------
@app.route("/bus/<int:bus_id>")
def get_bus(bus_id):

    if bus_id not in last_update:
        return jsonify({"count": 0})

    if time.time() - last_update[bus_id] > 10:
        return jsonify({"count": 0})

    return jsonify({
        "count": bus_data.get(bus_id, 0)
    })


# -------------------------
# TÜM OTOBÜSLER
# -------------------------
@app.route("/buses")
def get_all_buses():

    result = []
    now = time.time()

    for bus_id in [1, 2, 3]:

        if bus_id not in last_update or (
            now - last_update[bus_id] > 10
        ):
            count = 0
        else:
            count = bus_data.get(bus_id, 0)

        result.append({
            "id": bus_id,
            "name": f"Otobüs {bus_id}",
            "passengers": count,
            "maxCapacity": 70
        })

    return jsonify(result)


# -------------------------
# SUNUCUYU BAŞLAT
# -------------------------
if __name__ == "__main__":
    app.run()
