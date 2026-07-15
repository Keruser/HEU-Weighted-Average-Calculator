from __future__ import annotations

import subprocess
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk

from grade_calculator import GradeCalculator


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class GradeCalculatorStartupTests(unittest.TestCase):
    def test_import_defers_dataframe_engine(self) -> None:
        script = (
            "import sys; import grade_calculator; "
            "print('pandas' in sys.modules, 'calculator_core' in sys.modules)"
        )

        completed = subprocess.run(
            [sys.executable, "-c", script],
            cwd=PROJECT_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertEqual(completed.stdout.strip(), "False False")

    def test_primary_actions_start_disabled(self) -> None:
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)

        app = GradeCalculator(root)

        self.assertTrue(app.view.calculate_button.instate(["disabled"]))
        self.assertTrue(app.view.save_button.instate(["disabled"]))
        self.assertEqual(app.view.calculate_button.cget("style"), "Primary.TButton")
        self.assertEqual(app.view.refresh_button.cget("style"), "Secondary.TButton")

    def test_comparison_keeps_three_rows_visible(self) -> None:
        root = tk.Tk()
        self.addCleanup(root.destroy)

        app = GradeCalculator(root)
        app.view.notebook.select(app.view.comparison_tab)
        root.update()

        row_height = int(ttk.Style(root).lookup("Treeview", "rowheight"))
        self.assertGreaterEqual(app.view.comparison_tree.winfo_height(), row_height * 4)

    def test_long_file_path_keeps_filename_visible(self) -> None:
        root = tk.Tk()
        self.addCleanup(root.destroy)

        app = GradeCalculator(root)
        long_path = str(PROJECT_ROOT / ("very-long-folder-name-" * 8) / "成绩单.xlsx")
        app.view.set_file_path(long_path)
        root.update()

        first, last = app.view.file_path_entry.xview()
        self.assertGreater(first, 0.0)
        self.assertEqual(last, 1.0)
        self.assertTrue(app.view.file_path_var.get().endswith("成绩单.xlsx"))

if __name__ == "__main__":
    unittest.main()
