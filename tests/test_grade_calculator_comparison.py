import json
import tkinter as tk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from grade_calculator import GradeCalculator


class GradeCalculatorComparisonTests(unittest.TestCase):
    def test_import_compare_recalculate_and_export(self) -> None:
        root = tk.Tk()
        self.addCleanup(root.destroy)
        view = GradeCalculator(root).view
        with TemporaryDirectory() as folder, patch("grade_calculator.messagebox") as messages:
            source = Path(folder) / "成绩.xlsx"
            pd.DataFrame({
                "学年学期": ["A", "B"],
                "课程名": ["数学", "音乐"],
                "总成绩": [0, 92],
                "学分": [2, 1],
                "课程性质": ["必修", "选修"],
                "是否有效": ["是", "是"],
            }).to_excel(source, index=False)
            with patch("grade_calculator.filedialog.askopenfilename", return_value=str(source)):
                view.select_button.invoke()
            root.update()
            view.calculate_button.invoke()
            view.refresh_button.invoke()
            self.assertEqual(view.average_var.get(), "0.00")
            rows = [view.comparison_tree.item(i, "values") for i in view.comparison_tree.get_children()]
            self.assertEqual(rows[0][1], "0.00")
            self.assertEqual(rows[1], ("B", "无计入课程", "0", "1", "0.00", "—", "—"))
            self.assertEqual(rows[2][:2], ("全部学期", "0.00"))

            view.semester_combo.set("B")
            view.calculate_button.invoke()
            self.assertEqual(view.average_var.get(), "无计入课程")
            self.assertEqual(view.range_var.get(), "—")
            self.assertEqual(view.tree.item(view.tree.get_children()[0], "values")[-1], "排除")
            self.assertTrue(view.export_button.instate(["disabled"]))
            view.refresh_button.invoke()
            summary = view.comparison_tree.get_children()[-1]
            self.assertEqual(view.comparison_tree.item(summary, "values")[:2], ("所选学期合计", "无计入课程"))
            report = view.analysis_text.get("1.0", "end").strip()
            self.assertIn("B: 无计入课程", report)
            self.assertNotIn("0.00 分", report)

            result = Path(folder) / "结果.json"
            comparison = Path(folder) / "对比.json"
            text = Path(folder) / "对比.txt"
            with patch("grade_calculator.filedialog.asksaveasfilename", side_effect=[result, comparison, text]):
                view.save_button.invoke()
                view.export_button.invoke()
                view.export_button.invoke()
            messages.showerror.assert_not_called()
            payload = json.loads(comparison.read_text(encoding="utf-8"))
            self.assertEqual(payload["analysis"], report)
            self.assertEqual(text.read_text(encoding="utf-8").strip(), report)
            self.assertEqual(payload["total_stats"]["total_credits"], 0)
            self.assertEqual(payload["total_stats"]["semester"], "所选学期合计")
            self.assertEqual(payload["semester_stats"]["B"], json.loads(result.read_text(encoding="utf-8")))
