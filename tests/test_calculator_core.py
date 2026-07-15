import unittest

import pandas as pd

from calculator_core import (
    calculate_all_semesters,
    calculate_semester_stats,
    calculate_total_stats,
    prepare_dataframe,
)


class CalculatorCoreTests(unittest.TestCase):
    def test_single_semester_rules(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "学年学期": "2024-2025学年1学期",
                    "课程名": "高等数学",
                    "总成绩": 85,
                    "学分": 4,
                    "课程类别": "专业必修",
                    "课程性质": "必修",
                    "校公选课类别": "",
                    "考试类型": "考试",
                    "是否有效": "是",
                },
                {
                    "学年学期": "2024-2025学年1学期",
                    "课程名": "大学英语",
                    "总成绩": "优秀",
                    "学分": 3,
                    "课程类别": "专业必修",
                    "课程性质": "必修",
                    "校公选课类别": "",
                    "考试类型": "考查",
                    "是否有效": "是",
                },
                {
                    "学年学期": "2024-2025学年1学期",
                    "课程名": "音乐欣赏",
                    "总成绩": 90,
                    "学分": 2,
                    "课程类别": "通识课程",
                    "课程性质": "选修",
                    "校公选课类别": "",
                    "考试类型": "考查",
                    "是否有效": "是",
                },
                {
                    "学年学期": "2024-2025学年1学期",
                    "课程名": "体育",
                    "总成绩": 100,
                    "学分": 1,
                    "课程类别": "必修",
                    "课程性质": "必修",
                    "校公选课类别": "",
                    "考试类型": "考试",
                    "是否有效": "否",
                },
            ]
        )

        prepared = prepare_dataframe(df)
        result = calculate_semester_stats(prepared, "2024-2025学年1学期").to_dict()

        self.assertAlmostEqual(result["average"], 89.29, places=2)
        self.assertEqual(result["total_courses"], 4)
        self.assertEqual(result["included_courses"], 2)
        self.assertEqual(result["excluded_courses"], 2)
        self.assertEqual(result["max_score_course"], "大学英语")
        self.assertEqual(result["min_score_course"], "高等数学")

    def test_total_stats_across_semesters(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "学年学期": "2024-2025学年1学期",
                    "课程名": "课程A",
                    "总成绩": 80,
                    "学分": 2,
                    "课程类别": "必修",
                    "课程性质": "必修",
                    "校公选课类别": "",
                    "考试类型": "考试",
                    "是否有效": "是",
                },
                {
                    "学年学期": "2024-2025学年2学期",
                    "课程名": "课程B",
                    "总成绩": 90,
                    "学分": 3,
                    "课程类别": "必修",
                    "课程性质": "必修",
                    "校公选课类别": "",
                    "考试类型": "考试",
                    "是否有效": "是",
                },
                {
                    "学年学期": "2024-2025学年2学期",
                    "课程名": "课程C",
                    "总成绩": 95,
                    "学分": 2,
                    "课程类别": "通识选修",
                    "课程性质": "选修",
                    "校公选课类别": "校公选",
                    "考试类型": "考试",
                    "是否有效": "是",
                },
            ]
        )

        prepared = prepare_dataframe(df)
        by_semester = calculate_all_semesters(prepared)
        total = calculate_total_stats(prepared)

        self.assertEqual(len(by_semester), 2)
        self.assertAlmostEqual(total["average"], 86.0, places=2)
        self.assertEqual(total["included_courses"], 2)
        self.assertEqual(total["total_courses"], 3)
        self.assertEqual(total["max_score"], 90.0)
        self.assertEqual(total["min_score"], 80.0)
        self.assertEqual(len(total["courses"]), 3)
        self.assertEqual(
            {course["course_name"] for course in total["courses"]},
            {
                "[2024-2025学年1学期] 课程A",
                "[2024-2025学年2学期] 课程B",
                "[2024-2025学年2学期] 课程C",
            },
        )
        self.assertFalse(next(course for course in total["courses"] if course["course_name"].endswith("课程C"))["should_include"])


if __name__ == "__main__":
    unittest.main()
