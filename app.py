# app.py
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from checker.attendance import attendance_store
from utils.helpers import log_to_file
import os
from threading import Thread
import subprocess
from datetime import datetime
import pytz

LOG_FILE = os.path.join(os.path.dirname(__file__), "attend_log.txt")

# KST(한국시간) 타임존
KST = pytz.timezone("Asia/Seoul")

def start_beacon_sender():
    subprocess.Popen(["python3", "beacon_sender.py"])


def convert_to_kst(utc_str):
    """
    UTC 문자열(예: '2025-09-07 06:47:27')을 한국시간(KST) 문자열로 변환
    """
    try:
        utc_dt = datetime.strptime(utc_str, "%Y-%m-%d %H:%M:%S")
        utc_dt = utc_dt.replace(tzinfo=pytz.utc)
        kst_dt = utc_dt.astimezone(KST)
        return kst_dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return utc_str  # 변환 실패 시 원본 그대로 반환


def now_str_kst():
    """
    현재 시간을 한국시간(KST) 문자열로 반환
    """
    return datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S")


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    CORS(app)  # RN 앱에서 오는 요청 허용

    # ---------------------------
    # 웹 페이지: 전체 출결 현황 조회
    # ---------------------------
    @app.route("/")
    def index():
        rows = attendance_store.as_list_of_dicts()

        # last_seen을 한국시간으로 변환
        for r in rows:
            if "last_seen" in r and r["last_seen"]:
                r["last_seen"] = convert_to_kst(r["last_seen"])

        return render_template("index.html", rows=rows)

    # ---------------------------
    # API: 출결 업데이트 (앱 → 서버)
    # ---------------------------
    @app.route("/api/update", methods=["POST"])
    def api_update():
        try:
            data = request.get_json(silent=True) or {}
            print(f"[DEBUG] /api/update 요청 수신: {data}")  # 요청 로깅

            device_id = str(data.get("deviceId", "")).strip()
            name = str(data.get("name", "")).strip()
            rssi = int(data.get("rssi", -999))

            if not device_id:
                return jsonify({"ok": False, "error": "device_id required"}), 400

            # 출결 업데이트
            item = attendance_store.update(device_id=device_id, name=name, rssi=rssi)

            # 로그 기록 (이제 KST 기준)
            line = f"{now_str_kst()}\t{device_id}\t{name}\t{rssi}"
            log_to_file(LOG_FILE, line)

            print(f"[출결 업데이트] {item.to_dict()}")

            return jsonify({"ok": True, "item": item.to_dict()})
        except Exception as e:
            print(f"[에러] /api/update → {e}")
            return jsonify({"ok": False, "error": "invalid request"}), 400

    # ---------------------------
    # API: 출결 리스트 확인 (앱 → 서버)
    # ---------------------------
    @app.route("/api/list", methods=["GET"])
    def api_list():
        rows = attendance_store.as_list_of_dicts()
        # 리스트도 한국시간으로 변환
        for r in rows:
            if "last_seen" in r and r["last_seen"]:
                r["last_seen"] = convert_to_kst(r["last_seen"])
        return jsonify(rows)

    # ---------------------------
    # 테스트용 API (앱에서 확인용)
    # ---------------------------
    @app.route("/test", methods=["POST"])
    def test_route():
        data = request.get_json(silent=True) or {}
        print("[테스트 수신] React Native →", data)
        return jsonify({"status": "ok", "received": data})

    # ---------------------------
    # 비콘 송신 스레드 실행
    # ---------------------------
    beacon_thread = Thread(target=start_beacon_sender, daemon=True)
    beacon_thread.start()

    return app


if __name__ == "__main__":
    app = create_app()
    # host=0.0.0.0: 외부 접속 허용, port=8080: 앱과 웹에서 동일 사용
    app.run(host="0.0.0.0", port=8080, debug=True)
