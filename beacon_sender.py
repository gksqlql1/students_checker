# beacon_sender.py
import signal
import sys
import os
import time

# 고유 값(커스텀 광고 페이로드) - 필요시 수정
CUSTOM_UUID = "DEADBEEF01020304"

_running = True

def _stop_advertising(signum=None, frame=None):
    global _running
    try:
        os.system("sudo hciconfig hci0 noleadv")
    except Exception:
        pass
    _running = False
    print("Advertising stopped")
    # don't sys.exit here when run as subprocess; let main exit
    try:
        sys.exit(0)
    except SystemExit:
        pass

# 시그널 등록 (서브프로세스/직접 실행 모두 동작)
signal.signal(signal.SIGINT, _stop_advertising)
signal.signal(signal.SIGTERM, _stop_advertising)

def send_custom_beacon():

    try:
        os.system("sudo hciconfig hci0 up")
        os.system("sudo hciconfig hci0 leadv 3")
        os.system("sudo hcitool -i hci0 cmd 0x08 0x0008 " +
                  "0F 02 01 1A 03 03 34 12 06 16 34 12 DE AD BE EF 01 02 03 04")
    except Exception as e:
        print("Error while issuing HCI commands:", e)

    print(f"Advertising custom BLE signal with UUID: {CUSTOM_UUID}")

    while _running:
        time.sleep(3)

if __name__ == "__main__":
    send_custom_beacon()
