# utils/helpers.py
from datetime import datetime

def log_to_file(path: str, line: str):
    """간단한 파일로깅 헬퍼(append)"""
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        # 로깅 실패시 무시 (프로덕션에서는 로거 사용 권장)
        pass

def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
