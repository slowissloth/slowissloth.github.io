"""Refresh the anonymous schedule from the weekly table (Python 3.9+)."""
import json
import os
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, build_opener
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")
WEEK = timedelta(weeks=1)
ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets/data/shifts.json"
CODES = json.loads((ROOT / "_data/shift_codes.json").read_text(encoding="utf-8"))
MAX_WEEKS = 260
EMPTY_LIMIT = 3


class ScheduleError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request_table(day):
    params = urlencode({"ymod": os.environ["ROSTER_GROUP"], "ydate": day.isoformat()})
    url = os.environ["ROSTER_ENDPOINT"] + "?" + params
    for attempt in range(3):
        try:
            with build_opener(NoRedirect()).open(url, timeout=14) as response:
                data = json.loads(response.read(512_000))
            if isinstance(data, dict) and data.get("data"):
                return data["data"]
        except (URLError, OSError, ValueError):
            pass
        if attempt < 2:
            time.sleep(2 ** attempt)
    raise ScheduleError(f"{day} 주간표 조회 실패")


def parse_week(rows, day, name):
    if not isinstance(rows, list) or not rows or any(
        not isinstance(row, list) or len(row) < 2 for row in rows
    ):
        raise ScheduleError(f"{day} 표 형식 오류")
    header = rows[0]
    if header[:2] != ["날짜", "날짜"]:
        raise ScheduleError(f"{day} 날짜 행 오류")
    if len(header) == 2:
        return {}
    selected = [row for row in rows[1:] if str(row[1]).strip() == name]
    if len(selected) != 1 or len(selected[0]) != len(header):
        raise ScheduleError(f"{day} 대상 행이 없거나 중복 또는 누락됨")

    # Resolve MMDD from the returned header. The source can repeat or shift a
    # week around New Year. Never assign a shift based only on its column index.
    nearby = {d.strftime("%m%d"): d for d in
              (day + timedelta(days=i) for i in range(-14, 15))}
    result = {}
    for label, raw in zip(header[2:], selected[0][2:]):
        actual = nearby.get(str(label))
        if actual is None:
            raise ScheduleError(f"{day} 날짜 범위 오류")
        code = "" if raw is None else str(raw).strip()
        if code and code not in CODES:
            raise ScheduleError(f"{actual} 등록되지 않은 근무 기호. 원본을 확인하세요.")
        # Some holiday columns appear twice, in a different order.
        if actual in result and result[actual] != code:
            raise ScheduleError(f"{actual} 중복 열의 값 불일치")
        result[actual] = code
    if (max(result) - min(result)).days + 1 != len(result) or len(result) > 7:
        raise ScheduleError(f"{day} 주간 날짜 오류")
    return result


def collect(today, name, fetch=request_table, pause=time.sleep):
    start = today.replace(day=1)
    query = start - timedelta(days=(start.weekday() + 1) % 7)
    calendar = {}
    empty = 0
    for i in range(MAX_WEEKS):
        if i:
            pause(0.45)
        day = query + WEEK * i
        table = parse_week(fetch(day), day, name)
        # A dated week of null cells is real. Only undated tables mark the end.
        empty = 0 if table else empty + 1
        for actual, code in table.items():
            if actual in calendar and calendar[actual] != code:
                raise ScheduleError(f"{actual} 중복 날짜의 값 불일치")
            calendar[actual] = code
        if empty >= EMPTY_LIMIT and day >= today + WEEK * EMPTY_LIMIT:
            break
    else:
        raise ScheduleError("조회 상한 도달. 날짜 범위를 확인하세요.")
    shifts = {d.isoformat(): code for d, code in sorted(calendar.items()) if d >= start and code}
    if not shifts or today not in calendar or max(shifts) < today.isoformat():
        raise ScheduleError("현재 또는 미래 근무표를 확인할 수 없음")
    return shifts, max(calendar)


def main():
    if not all(os.environ.get(key, "").strip() for key in
               ("ROSTER_ENDPOINT", "ROSTER_GROUP", "ROSTER_NAME")):
        raise ScheduleError("근무표 조회 설정 누락")
    now = datetime.now(KST)
    shifts, through = collect(now.date(), os.environ["ROSTER_NAME"].strip())
    snapshot = {"updated": now.isoformat(timespec="minutes"), "shifts": shifts}
    DEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = DEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(DEST)
    print(f"확인한 마지막 날짜 {through} / 표시 {len(shifts)}일 / 마지막 근무 기호 {max(shifts)}")


if __name__ == "__main__":
    try:
        main()
    except ScheduleError as error:
        sys.exit(str(error))
    except Exception:
        sys.exit("근무표를 갱신할 수 없습니다. 기존 파일을 확인하세요.")
