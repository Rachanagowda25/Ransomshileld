from flask import Flask, render_template, jsonify

from detector import BehaviourDetector
from monitor import start_monitor

from database import (
    init_db,
    get_alerts,
    save_alert
)

from pathlib import Path

from datetime import datetime

import threading
import time

import winsound


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(__name__)


# ============================================================
# BASE DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent


# ============================================================
# MONITORED FOLDER
# ============================================================

MONITORED_FOLDER = (
    BASE_DIR / "monitored_folder"
)


# ============================================================
# ALARM SOUND FILE
# ============================================================

ALARM_SOUND = (
    BASE_DIR
    / "static"
    / "sounds"
    / "ransomware_alarm.wav"
)


# ============================================================
# ALARM VARIABLES
# ============================================================

alarm_playing = False

alarm_stopped_by_user = False


# ============================================================
# ALARM LOCK
# ============================================================

alarm_lock = threading.Lock()


# ============================================================
# START PYTHON ALARM
# ============================================================

def start_alarm():

    global alarm_playing
    global alarm_stopped_by_user


    with alarm_lock:

        # ----------------------------------------------------
        # Don't start if user manually stopped current alarm
        # ----------------------------------------------------

        if alarm_stopped_by_user:

            print(
                "[ALARM] Alarm is stopped by user."
            )

            return


        # ----------------------------------------------------
        # Don't start if already playing
        # ----------------------------------------------------

        if alarm_playing:

            return


        # ----------------------------------------------------
        # Check alarm file
        # ----------------------------------------------------

        if not ALARM_SOUND.exists():

            print(
                "[ALARM ERROR] Sound file not found:"
            )

            print(
                ALARM_SOUND
            )

            return


        try:

            winsound.PlaySound(
                str(ALARM_SOUND),
                winsound.SND_FILENAME
                | winsound.SND_ASYNC
                | winsound.SND_LOOP
            )


            alarm_playing = True


            print(
                "🔊 [ALARM STARTED]"
            )

            print(
                "Sound:",
                ALARM_SOUND
            )


        except Exception as error:

            print(
                "[ALARM ERROR]",
                error
            )


# ============================================================
# STOP PYTHON ALARM
# ============================================================

def stop_alarm():

    global alarm_playing
    global alarm_stopped_by_user


    with alarm_lock:

        try:

            winsound.PlaySound(
                None,
                winsound.SND_PURGE
            )

        except Exception as error:

            print(
                "[ALARM STOP ERROR]",
                error
            )


        alarm_playing = False


        # ----------------------------------------------------
        # Lock the alarm.
        #
        # It will not restart while the same suspicious
        # condition remains.
        # ----------------------------------------------------

        alarm_stopped_by_user = True


        print(
            "🔇 [ALARM STOPPED]"
        )


# ============================================================
# RESET ALARM
# ============================================================

def reset_alarm():

    global alarm_stopped_by_user


    with alarm_lock:

        alarm_stopped_by_user = False


    print(
        "🔄 [ALARM RESET]"
    )


# ============================================================
# DETECTOR
# ============================================================

detector = BehaviourDetector()


# ============================================================
# DATABASE
# ============================================================

init_db()


# ============================================================
# START MONITORING
# ============================================================

observer = start_monitor(
    str(MONITORED_FOLDER),
    detector
)


# ============================================================
# ALERT WORKER
# ============================================================

def alert_worker():

    previous_level = "SAFE"

    previous_suspicious_count = 0


    while True:

        try:

            # ------------------------------------------------
            # Get current risk result
            # ------------------------------------------------

            result = detector.calculate_risk()


            level = result["level"]


            # ------------------------------------------------
            # Get suspicious files
            # ------------------------------------------------

            suspicious_files = (
                detector.get_suspicious_files()
            )


            current_suspicious_count = (
                len(suspicious_files)
            )


            # =================================================
            # NO SUSPICIOUS FILES
            # =================================================

            if current_suspicious_count == 0:

                if previous_suspicious_count > 0:

                    stop_alarm()

                    reset_alarm()


                previous_suspicious_count = 0


            # =================================================
            # NEW SUSPICIOUS FILE
            # =================================================

            elif (
                current_suspicious_count
                > previous_suspicious_count
            ):

                print()
                print(
                    "🚨 NEW SUSPICIOUS FILE DETECTED!"
                )


                print(
                    "Suspicious files:",
                    current_suspicious_count
                )


                print(
                    "Risk level:",
                    level
                )


                # ------------------------------------------------
                # New detection means alarm is allowed again
                # ------------------------------------------------

                reset_alarm()


                if (
                    level == "SUSPICIOUS"
                    or
                    level == "HIGH RISK"
                ):

                    start_alarm()


                # ------------------------------------------------
                # Save security alert
                # ------------------------------------------------

                reason = ", ".join(
                    result["reasons"]
                )


                save_alert(

                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),

                    result["score"],

                    level,

                    reason

                )


                print(
                    "[ALERT SAVED]",
                    level,
                    result["score"]
                )


                previous_suspicious_count = (
                    current_suspicious_count
                )


            # =================================================
            # EXISTING SUSPICIOUS FILES
            # =================================================

            else:

                # ------------------------------------------------
                # Don't restart the alarm here.
                #
                # This is what allows STOP ALARM to actually
                # remain stopped.
                # ------------------------------------------------

                previous_suspicious_count = (
                    current_suspicious_count
                )


            # =================================================
            # RISK LEVEL CHANGED
            # =================================================

            if (
                level != previous_level
                and level in [
                    "SUSPICIOUS",
                    "HIGH RISK"
                ]
            ):

                reason = ", ".join(
                    result["reasons"]
                )


                save_alert(

                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),

                    result["score"],

                    level,

                    reason

                )


                print(
                    "[RISK ALERT SAVED]",
                    level,
                    result["score"]
                )


            previous_level = level


        except Exception as error:

            print(
                "[ALERT WORKER ERROR]",
                error
            )


        # ----------------------------------------------------
        # Check every 1 second
        # ----------------------------------------------------

        time.sleep(1)


# ============================================================
# START ALERT WORKER
# ============================================================

threading.Thread(
    target=alert_worker,
    daemon=True
).start()


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/")
def home():

    return render_template(

        "index.html",

        monitored_folder=str(
            MONITORED_FOLDER
        )

    )


# ============================================================
# STATUS API
# ============================================================

@app.route("/api/status")
def status():

    result = (
        detector.calculate_risk()
    )


    print(
        "[API STATUS]",
        result
    )


    return jsonify(result)


# ============================================================
# EVENTS API
# ============================================================

@app.route("/api/events")
def events():

    return jsonify(
        detector.get_recent_events()
    )


# ============================================================
# SUSPICIOUS FILES API
# ============================================================

@app.route("/api/suspicious-files")
def suspicious_files():

    data = (
        detector.get_suspicious_files()
    )


    print(
        "[API SUSPICIOUS FILES]",
        len(data)
    )


    return jsonify(data)


# ============================================================
# ALERTS API
# ============================================================

@app.route("/api/alerts")
def alerts():

    rows = get_alerts()


    result = []


    for row in rows:

        result.append({

            "time": row[0],

            "score": row[1],

            "level": row[2],

            "reason": row[3]

        })


    return jsonify(result)


# ============================================================
# STOP ALARM API
# ============================================================

@app.route(
    "/api/stop-alarm",
    methods=["POST"]
)
def stop_alarm_api():

    print(
        "🛑 STOP ALARM REQUEST RECEIVED"
    )


    stop_alarm()


    return jsonify({

        "success": True,

        "message":
            "Alarm stopped successfully."

    })


# ============================================================
# ALARM STATUS API
# ============================================================

@app.route("/api/alarm-status")
def alarm_status():

    return jsonify({

        "playing":
            alarm_playing,

        "stopped":
            alarm_stopped_by_user

    })


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    print()

    print(
        "=" * 60
    )

    print(
        "RANSOMGUARD AI"
    )

    print(
        "REAL-TIME RANSOMWARE BEHAVIOUR DETECTION"
    )

    print(
        "=" * 60
    )


    print(
        "Monitoring:",
        MONITORED_FOLDER
    )


    print(
        "Alarm sound:",
        ALARM_SOUND
    )


    if ALARM_SOUND.exists():

        print(
            "🔊 Alarm sound file: FOUND"
        )

    else:

        print(
            "❌ Alarm sound file: NOT FOUND"
        )


    print()

    print(
        "Dashboard:"
    )


    print(
        "http://127.0.0.1:5000"
    )


    print()


    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False

    )