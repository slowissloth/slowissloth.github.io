import unittest
from datetime import date, timedelta

from fetch_shifts import ScheduleError, collect, parse_week


def rows(labels, codes):
    return [
        ["날짜", "날짜", *labels],
        ["group", "selected-other", *(["unrelated"] * len(labels))],
        ["group", "selected", *codes],
    ]


class CalendarTests(unittest.TestCase):
    def test_exact_match_and_repeated_holiday_across_new_year(self):
        table = rows(["1231", "0101", "0102", "0101"], ["○4반", "※", "●", "※"])
        self.assertEqual(parse_week(table, date(2026, 12, 27), "selected"), {
            date(2026, 12, 31): "○4반",
            date(2027, 1, 1): "※",
            date(2027, 1, 2): "●",
        })

    def test_reject_ambiguous_or_invalid_tables(self):
        valid = rows(["1219"], ["○"])
        for table in [
            valid[:-1], valid + [valid[-1]], rows(["1219"], []),
            rows(["1219", "1219"], ["○", "※"]),
            rows(["1219", "1221"], ["○", "※"]),
            rows(["0110"], ["○"]), rows(["1219"], ["private text"]),
        ]:
            with self.subTest(table=table), self.assertRaises(ScheduleError) as error:
                parse_week(table, date(2026, 12, 19), "selected")
            self.assertNotIn("private text", str(error.exception))

    def test_search_past_blank_weeks_and_clip_prior_month(self):
        visited = []
        codes = {date(2026, 11, 30): "○", date(2026, 12, 1): "◑",
                 date(2026, 12, 19): "●", date(2027, 1, 23): "/"}

        def fetch(day):
            visited.append(day)
            if day == date(2027, 1, 3) or day >= date(2027, 1, 31):
                return [["날짜", "날짜"]]
            dates = [day + timedelta(days=i) for i in range(7)]
            return rows([d.strftime("%m%d") for d in dates], [codes.get(d) for d in dates])

        shifts, through = collect(date(2026, 12, 19), "selected", fetch, lambda _: None)
        self.assertEqual(shifts, {"2026-12-01": "◑", "2026-12-19": "●", "2027-01-23": "/"})
        self.assertEqual(through, date(2027, 1, 30))
        self.assertEqual(visited[-1], date(2027, 2, 14))

    def test_empty_result_cannot_overwrite_snapshot(self):
        with self.assertRaises(ScheduleError):
            collect(date(2026, 12, 19), "selected", lambda _: [["날짜", "날짜"]], lambda _: None)


if __name__ == "__main__":
    unittest.main()
