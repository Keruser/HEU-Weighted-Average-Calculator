import unittest

import pandas as pd

from calculator_core import (
    calculate_all_semesters,
    calculate_semester_stats,
    calculate_total_stats,
    generate_analysis,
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


class SemesterAnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.prepared = prepare_dataframe(pd.DataFrame({
            "学年学期": ["A", "A", "B", "C", "D"],
            "课程名": ["数学", "英语", "音乐", "物理", "实践"],
            "总成绩": [80, 90, 99, 0, 95],
            "学分": [2, 2, 1, 1, 0],
            "课程性质": ["必修", "必修", "选修", "必修", "必修"],
            "是否有效": ["是"] * 5,
        }))

    def test_one_valid_semester_and_an_excluded_semester(self) -> None:
        data = self.prepared.iloc[:3]
        semesters = calculate_all_semesters(data)
        total = calculate_total_stats(data)
        report = generate_analysis(semesters, total)

        self.assertEqual(total["average"], 85.0)
        self.assertEqual(semesters["B"]["included_courses"], 0)
        self.assertFalse(semesters["B"]["courses"][0]["should_include"])
        self.assertIn("A: 85.00 分", report)
        self.assertIn("B: 无计入课程", report)
        self.assertIn("样本学期不足", report)
        for text in ("下降", "需要关注学期", "表现最佳学期", "稳定性", "下滑"):
            self.assertNotIn(text, report)

    def test_zero_is_a_score_and_gaps_do_not_affect_trend(self) -> None:
        semesters = calculate_all_semesters(self.prepared)
        total = calculate_total_stats(self.prepared)
        report = generate_analysis(semesters, total)

        self.assertEqual(total["average"], 68.0)
        self.assertEqual(total["total_credits"], 5.0)
        self.assertIn("C: 0.00 分", report)
        self.assertIn("较 A 下降 85.00 分", report)
        self.assertIn("从 A 到 C，平均分下降了 85.00 分", report)
        self.assertIn("表现最佳学期：A", report)
        self.assertIn("需要关注学期：C", report)
        self.assertIn("方差：3612.50", report)
        self.assertIn("D: 无计入课程", report)

    def test_no_valid_semesters(self) -> None:
        data = self.prepared.iloc[[2, 4]]
        report = generate_analysis(calculate_all_semesters(data), calculate_total_stats(data))

        self.assertIn("B: 无计入课程", report)
        self.assertIn("D: 无计入课程", report)
        self.assertIn("总加权平均分：无计入课程", report)
        for text in ("0.00 分", "基准学期", "表现最佳学期", "需要关注学期", "方差", "💡"):
            self.assertNotIn(text, report)
        self.assertEqual(generate_analysis({}, {}), "暂无数据\n")


if __name__ == "__main__":
    unittest.main()
