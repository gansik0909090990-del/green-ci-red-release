import json
import unittest

from loader import load_start


TIME = "2026-12-16T19:30:00+03:00"


class ScheduleTests(unittest.TestCase):
    def check_case(self, raw, expected):
        schedule = json.loads(raw)
        try:
            actual = ("OK", load_start(schedule))
        except ValueError as error:
            actual = ("ERROR", str(error))

        print(f"\n{raw}\nОжидание: {expected}\nРезультат: {actual}", flush=True)
        self.assertEqual(actual, expected)

    def test_1_old(self):
        self.check_case('{"startsAt":"2026-12-16T19:30:00+03:00"}', ("OK", TIME))

    def test_2_new(self):
        self.check_case('{"startAt":"2026-12-16T19:30:00+03:00"}', ("OK", TIME))

    def test_3_conflict(self):
        self.check_case(
            '{"startsAt":"2026-12-16T19:30:00+03:00","startAt":"2026-12-16T20:00:00+03:00"}',
            ("ERROR", "TIME_CONFLICT"),
        )

    def test_4_missing(self):
        self.check_case('{"title":"Ночное наблюдение"}', ("ERROR", "MISSING_TIME"))

    def test_5_equal(self):
        self.check_case(
            '{"startsAt":"2026-12-16T19:30:00+03:00","startAt":"2026-12-16T19:30:00+03:00"}',
            ("OK", TIME),
        )
