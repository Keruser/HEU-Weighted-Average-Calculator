from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import TYPE_CHECKING, TypedDict

from calculator_view import CalculatorView, ViewActions
from ui_theme import configure_theme

if TYPE_CHECKING:
    import pandas as pd


class CourseResult(TypedDict):
    course_name: str
    original_score: str | int | float
    converted_score: float
    credit: float
    course_category: str
    exam_type: str
    should_include: bool


class StatisticsResult(TypedDict):
    average: float
    total_courses: int
    included_courses: int
    excluded_courses: int
    total_credits: float
    max_score: float
    max_score_course: str
    min_score: float
    min_score_course: str
    courses: list[CourseResult]


class GradeCalculator:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("成绩均分计算器")
        self.root.geometry("1180x760")
        self.root.minsize(980, 640)
        self.root.resizable(True, True)

        self.df_raw: pd.DataFrame | None = None
        self.df_prepared: pd.DataFrame | None = None
        self.current_file = ""
        self.current_result: StatisticsResult | None = None
        self.semester_stats: dict[str, StatisticsResult] = {}
        self.total_stats: StatisticsResult | None = None

        theme = configure_theme(root)
        actions = ViewActions(
            select_file=self.select_file,
            calculate=self.calculate,
            save_result=self.save_result,
            refresh_comparison=self.refresh_comparison,
            export_comparison=self.export_comparison,
            semester_selected=self.on_semester_selected,
        )
        self.view = CalculatorView(root, theme, actions)

    def select_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="选择成绩 Excel 文件",
            filetypes=[("Excel 文件", "*.xlsx *.xls"), ("所有文件", "*.*")],
        )
        if not file_path:
            return

        self.view.set_status("正在读取成绩表…")
        self.root.update_idletasks()
        try:
            import pandas as pd

            from calculator_core import get_semester_names, prepare_dataframe

            self.df_raw = pd.read_excel(file_path)
            self.df_prepared = prepare_dataframe(self.df_raw)
            self.current_file = file_path
            self.view.set_file_path(file_path)
            semesters = get_semester_names(self.df_prepared)
            self.view.semester_combo["values"] = ["全部学期", *semesters] if semesters else ["全部学期"]
            self.view.selected_semester_var.set("全部学期")
            self.view.set_file_ready()
            self.view.set_status(f"已载入 · {Path(file_path).name}", "success")
        except Exception as exc:  # noqa: BROAD_EXCEPT_OK
            self.df_raw = None
            self.df_prepared = None
            self.view.set_status("读取失败 · 请检查文件格式", "error")
            messagebox.showerror("读取失败", f"无法读取所选文件：\n{exc}")

    def on_semester_selected(self, _: tk.Event) -> None:
        self.view.set_status(f"计算范围 · {self.view.selected_semester_var.get()}")

    def calculate(self) -> None:
        if self.df_prepared is None:
            messagebox.showwarning("尚未选择文件", "请先选择 Excel 成绩表。")
            return

        from calculator_core import calculate_all_semesters, calculate_semester_stats, calculate_total_stats

        self.view.set_status("正在计算…")
        self.root.update_idletasks()
        self.view.tree.delete(*self.view.tree.get_children())
        selected_semester = self.view.selected_semester_var.get().strip() or "全部学期"
        try:
            if selected_semester == "全部学期":
                self.semester_stats = calculate_all_semesters(self.df_prepared)
                self.total_stats = calculate_total_stats(self.df_prepared)
                self.current_result = self.total_stats
            else:
                stats = calculate_semester_stats(self.df_prepared, selected_semester).to_dict()
                self.semester_stats = {selected_semester: stats}
                semester_rows = self.df_prepared["__semester"].astype(str) == selected_semester
                self.total_stats = calculate_total_stats(self.df_prepared[semester_rows])
                self.current_result = stats

            self.display_result(self.current_result, selected_semester)
            self.view.set_result_ready()
            self.view.set_status(f"计算完成 · {selected_semester}", "success")
        except Exception as exc:  # noqa: BROAD_EXCEPT_OK
            self.view.set_status("计算失败 · 请检查成绩数据", "error")
            messagebox.showerror("计算失败", f"计算过程中出现错误：\n{exc}")

    def display_result(self, result: StatisticsResult, semester_name: str) -> None:
        score_range = f"{result['max_score']:.0f} / {result['min_score']:.0f}"
        self.view.set_metrics(
            f"{result['average']:.2f}",
            f"{result['included_courses']} / {result['total_courses']}",
            f"{result['total_credits']:.2f}",
            score_range,
        )
        self.view.scope_var.set(
            f"{semester_name} · 排除 {result['excluded_courses']} 门 · "
            f"最高 {result['max_score_course']} · 最低 {result['min_score_course']}"
        )
        for course in result["courses"]:
            included = course["should_include"]
            self.view.tree.insert(
                "",
                "end",
                values=(
                    course["course_name"],
                    course["original_score"],
                    course["converted_score"],
                    f"{course['credit']:.2f}",
                    course["course_category"],
                    course["exam_type"],
                    "计入" if included else "排除",
                ),
                tags=("included" if included else "excluded",),
            )

    def refresh_comparison(self) -> None:
        if not self.semester_stats:
            messagebox.showwarning("暂无计算结果", "请先完成均分计算。")
            return

        from calculator_core import calculate_total_stats, generate_analysis

        self.view.comparison_tree.delete(*self.view.comparison_tree.get_children())
        for semester in sorted(self.semester_stats):
            data = self.semester_stats[semester]
            self.view.comparison_tree.insert(
                "",
                "end",
                values=(
                    semester,
                    f"{data['average']:.2f}",
                    data["included_courses"],
                    data["total_courses"],
                    f"{data['total_credits']:.2f}",
                    f"{data['max_score']:.2f}",
                    f"{data['min_score']:.2f}",
                ),
            )

        if self.total_stats is None and self.df_prepared is not None:
            self.total_stats = calculate_total_stats(self.df_prepared)
        if self.total_stats is not None:
            self.view.comparison_tree.insert(
                "",
                "end",
                values=(
                    "全部学期",
                    f"{self.total_stats['average']:.2f}",
                    self.total_stats["included_courses"],
                    self.total_stats["total_courses"],
                    f"{self.total_stats['total_credits']:.2f}",
                    f"{self.total_stats['max_score']:.2f}",
                    f"{self.total_stats['min_score']:.2f}",
                ),
                tags=("total",),
            )
            self.view.set_analysis(generate_analysis(self.semester_stats, self.total_stats))
            self.view.set_comparison_ready()
            self.view.set_status("学期对比已更新", "success")

    def export_comparison(self) -> None:
        if not self.semester_stats:
            messagebox.showwarning("暂无对比数据", "请先刷新学期对比。")
            return
        file_path = filedialog.asksaveasfilename(
            title="导出对比报告",
            defaultextension=".json",
            filetypes=[("JSON 文件", "*.json"), ("文本文件", "*.txt"), ("所有文件", "*.*")],
        )
        if not file_path:
            return
        try:
            output_path = Path(file_path)
            if output_path.suffix.lower() == ".json":
                payload = {
                    "semester_stats": self.semester_stats,
                    "total_stats": self.total_stats,
                    "analysis": self.view.analysis_text.get("1.0", "end").strip(),
                }
                with output_path.open("w", encoding="utf-8") as file_obj:
                    json.dump(payload, file_obj, ensure_ascii=False, indent=2)
            else:
                output_path.write_text(self.view.analysis_text.get("1.0", "end"), encoding="utf-8")
            self.view.set_status(f"报告已保存 · {output_path.name}", "success")
            messagebox.showinfo("导出完成", "学期对比报告已保存。")
        except Exception as exc:  # noqa: BROAD_EXCEPT_OK
            self.view.set_status("导出失败", "error")
            messagebox.showerror("导出失败", f"无法保存报告：\n{exc}")

    def save_result(self) -> None:
        if self.current_result is None:
            messagebox.showwarning("暂无计算结果", "请先完成均分计算。")
            return
        file_path = filedialog.asksaveasfilename(
            title="保存计算结果",
            defaultextension=".json",
            filetypes=[("JSON 文件", "*.json"), ("所有文件", "*.*")],
        )
        if not file_path:
            return
        try:
            output_path = Path(file_path)
            with output_path.open("w", encoding="utf-8") as file_obj:
                json.dump(self.current_result, file_obj, ensure_ascii=False, indent=2)
            self.view.set_status(f"结果已保存 · {output_path.name}", "success")
            messagebox.showinfo("保存完成", "计算结果已保存。")
        except Exception as exc:  # noqa: BROAD_EXCEPT_OK
            self.view.set_status("保存失败", "error")
            messagebox.showerror("保存失败", f"无法保存结果：\n{exc}")


def main() -> None:
    root = tk.Tk()
    GradeCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
