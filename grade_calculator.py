from __future__ import annotations

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

import pandas as pd

from calculator_core import (
    calculate_all_semesters,
    calculate_semester_stats,
    calculate_total_stats,
    generate_analysis,
    get_semester_names,
    prepare_dataframe,
)


class GradeCalculator:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("成绩均分计算器 - 优化版")
        self.root.geometry("1280x860")
        self.root.resizable(True, True)

        self.df_raw: pd.DataFrame | None = None
        self.df_prepared: pd.DataFrame | None = None
        self.current_file: str = ""
        self.current_result: dict[str, Any] | None = None
        self.semester_stats: dict[str, dict[str, Any]] = {}
        self.total_stats: dict[str, Any] | None = None

        self.setup_ui()

    def setup_ui(self) -> None:
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

        title = ttk.Label(
            main_frame,
            text="成绩均分计算器（优化版）",
            font=("Microsoft YaHei UI", 18, "bold"),
        )
        title.grid(row=0, column=0, sticky=tk.W, pady=(0, 8))

        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.single_semester_frame = ttk.Frame(self.notebook, padding=8)
        self.comparison_frame = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(self.single_semester_frame, text="单学期计算")
        self.notebook.add(self.comparison_frame, text="多学期对比")

        self.setup_single_semester_ui()
        self.setup_comparison_ui()

        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(8, 0))

    def setup_single_semester_ui(self) -> None:
        frame = self.single_semester_frame
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(3, weight=1)

        file_frame = ttk.LabelFrame(frame, text="文件操作", padding=10)
        file_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 8))
        file_frame.columnconfigure(0, weight=1)

        self.file_path_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.file_path_var).grid(
            row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 8)
        )
        ttk.Button(file_frame, text="选择文件", command=self.select_file).grid(row=0, column=1, padx=(0, 8))
        ttk.Button(file_frame, text="计算均分", command=self.calculate).grid(row=0, column=2, padx=(0, 8))
        ttk.Button(file_frame, text="保存结果", command=self.save_result).grid(row=0, column=3)

        semester_frame = ttk.LabelFrame(frame, text="学期选择", padding=10)
        semester_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 8))
        semester_frame.columnconfigure(1, weight=1)

        ttk.Label(semester_frame, text="选择学期：").grid(row=0, column=0, sticky=tk.W, padx=(0, 8))
        self.selected_semester_var = tk.StringVar(value="全部学期")
        self.semester_combo = ttk.Combobox(
            semester_frame,
            textvariable=self.selected_semester_var,
            state="readonly",
            values=["全部学期"],
        )
        self.semester_combo.grid(row=0, column=1, sticky=(tk.W, tk.E))
        self.semester_combo.bind("<<ComboboxSelected>>", self.on_semester_selected)

        rules_text = (
            "计算规则：1) 仅计入“是否有效=是”；2) 排除公选/选修课；"
            "3) 考查课文字等级按映射，数字按分段折算。"
        )
        ttk.Label(semester_frame, text=rules_text, foreground="#555").grid(
            row=1, column=0, columnspan=2, sticky=tk.W, pady=(8, 0)
        )

        result_frame = ttk.LabelFrame(frame, text="计算结果", padding=10)
        result_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 8))
        self.summary_var = tk.StringVar(value="请先选择 Excel 文件并点击计算")
        ttk.Label(result_frame, textvariable=self.summary_var, justify=tk.LEFT).grid(row=0, column=0, sticky=tk.W)

        table_frame = ttk.LabelFrame(frame, text="课程明细", padding=10)
        table_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("课程名", "原成绩", "折算成绩", "学分", "课程类别", "考试类型", "计入")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("课程名", width=280, anchor=tk.W)
        self.tree.column("原成绩", width=90, anchor=tk.CENTER)
        self.tree.column("折算成绩", width=90, anchor=tk.CENTER)
        self.tree.column("学分", width=80, anchor=tk.CENTER)
        self.tree.column("课程类别", width=160, anchor=tk.W)
        self.tree.column("考试类型", width=80, anchor=tk.CENTER)
        self.tree.column("计入", width=80, anchor=tk.CENTER)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        v_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        v_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=v_scroll.set)

        h_scroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        h_scroll.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree.configure(xscrollcommand=h_scroll.set)

    def setup_comparison_ui(self) -> None:
        frame = self.comparison_frame
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        button_frame = ttk.Frame(frame)
        button_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 8))
        ttk.Button(button_frame, text="刷新对比数据", command=self.refresh_comparison).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(button_frame, text="导出对比报告", command=self.export_comparison).pack(side=tk.LEFT)

        paned = ttk.PanedWindow(frame, orient=tk.VERTICAL)
        paned.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        overview_frame = ttk.LabelFrame(paned, text="学期概览对比", padding=10)
        analysis_frame = ttk.LabelFrame(paned, text="详细趋势分析", padding=10)
        paned.add(overview_frame, weight=3)
        paned.add(analysis_frame, weight=4)

        overview_frame.columnconfigure(0, weight=1)
        overview_frame.rowconfigure(0, weight=1)
        columns = ("学期", "均分", "计入课程", "总课程", "总学分", "最高分", "最低分")
        self.comparison_tree = ttk.Treeview(overview_frame, columns=columns, show="headings")
        for col in columns:
            self.comparison_tree.heading(col, text=col)
            self.comparison_tree.column(col, width=140, anchor=tk.CENTER)
        self.comparison_tree.column("学期", width=220, anchor=tk.W)
        self.comparison_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        comp_scroll = ttk.Scrollbar(overview_frame, orient=tk.VERTICAL, command=self.comparison_tree.yview)
        comp_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.comparison_tree.configure(yscrollcommand=comp_scroll.set)
        self.comparison_tree.tag_configure("total", background="#f2f2f2")

        analysis_frame.columnconfigure(0, weight=1)
        analysis_frame.rowconfigure(0, weight=1)
        self.analysis_text = tk.Text(analysis_frame, wrap=tk.WORD)
        self.analysis_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        analysis_scroll = ttk.Scrollbar(analysis_frame, orient=tk.VERTICAL, command=self.analysis_text.yview)
        analysis_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.analysis_text.configure(yscrollcommand=analysis_scroll.set)
        self.analysis_text.insert(
            tk.END,
            "请先上传成绩文件并计算，然后点击「刷新对比数据」查看多学期对比分析。\n",
        )
        self.analysis_text.configure(state=tk.DISABLED)

    def select_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="选择成绩 Excel 文件",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
        )
        if not file_path:
            return

        try:
            self.df_raw = pd.read_excel(file_path)
            self.df_prepared = prepare_dataframe(self.df_raw)
            self.current_file = file_path
            self.file_path_var.set(file_path)

            semesters = get_semester_names(self.df_prepared)
            values = ["全部学期", *semesters] if semesters else ["全部学期"]
            self.semester_combo["values"] = values
            self.selected_semester_var.set("全部学期")

            self.status_var.set(f"已选择文件: {os.path.basename(file_path)}")
        except Exception as exc:  # noqa: BLE001
            self.df_raw = None
            self.df_prepared = None
            messagebox.showerror("错误", f"读取文件失败：{exc}")

    def on_semester_selected(self, _: tk.Event) -> None:
        self.status_var.set(f"已选择学期：{self.selected_semester_var.get()}")

    def calculate(self) -> None:
        if self.df_prepared is None:
            messagebox.showwarning("警告", "请先选择 Excel 文件")
            return

        self.status_var.set("正在计算...")
        self.root.update()

        self.tree.delete(*self.tree.get_children())
        selected_semester = self.selected_semester_var.get().strip() or "全部学期"

        try:
            if selected_semester == "全部学期":
                self.semester_stats = calculate_all_semesters(self.df_prepared)
                self.total_stats = calculate_total_stats(self.df_prepared)
                self.current_result = self.total_stats
                self.display_result(self.total_stats, selected_semester)
                self.status_var.set("全部学期计算完成")
            else:
                stats = calculate_semester_stats(self.df_prepared, selected_semester).to_dict()
                self.semester_stats = {selected_semester: stats}
                self.total_stats = calculate_total_stats(
                    self.df_prepared[self.df_prepared["__semester"].astype(str) == selected_semester]
                )
                self.current_result = stats
                self.display_result(stats, selected_semester)
                self.status_var.set(f"学期 {selected_semester} 计算完成")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("计算失败", f"计算过程中出现错误：\n{exc}")
            self.status_var.set("计算失败")

    def display_result(self, result: dict[str, Any], semester_name: str) -> None:
        summary = (
            f"学期：{semester_name}\n"
            f"• 学分加权平均分：{result['average']:.2f}\n"
            f"• 总课程数：{result['total_courses']} 门\n"
            f"• 计入课程：{result['included_courses']} 门（{result['total_credits']:.2f} 学分）\n"
            f"• 排除课程：{result['excluded_courses']} 门\n"
            f"• 最高分：{result['max_score_course']}（{result['max_score']:.2f}）\n"
            f"• 最低分：{result['min_score_course']}（{result['min_score']:.2f}）"
        )
        self.summary_var.set(summary)

        for course in result["courses"]:
            include_mark = "✓" if course["should_include"] else "✗"
            self.tree.insert(
                "",
                tk.END,
                values=(
                    course["course_name"],
                    course["original_score"],
                    course["converted_score"],
                    f"{course['credit']:.2f}",
                    course["course_category"],
                    course["exam_type"],
                    include_mark,
                ),
            )

    def refresh_comparison(self) -> None:
        if not self.semester_stats:
            messagebox.showwarning("警告", "请先上传成绩文件并计算")
            return

        self.comparison_tree.delete(*self.comparison_tree.get_children())
        semesters = sorted(self.semester_stats.keys())
        for semester in semesters:
            data = self.semester_stats[semester]
            self.comparison_tree.insert(
                "",
                tk.END,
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
            self.comparison_tree.insert(
                "",
                tk.END,
                values=(
                    "📊 全部学期",
                    f"{self.total_stats['average']:.2f}",
                    self.total_stats["included_courses"],
                    self.total_stats["total_courses"],
                    f"{self.total_stats['total_credits']:.2f}",
                    f"{self.total_stats['max_score']:.2f}",
                    f"{self.total_stats['min_score']:.2f}",
                ),
                tags=("total",),
            )

            analysis = generate_analysis(self.semester_stats, self.total_stats)
            self.analysis_text.configure(state=tk.NORMAL)
            self.analysis_text.delete("1.0", tk.END)
            self.analysis_text.insert(tk.END, analysis)
            self.analysis_text.configure(state=tk.DISABLED)

        self.status_var.set("多学期对比分析已更新")
        messagebox.showinfo("完成", "多学期对比分析已完成！")

    def export_comparison(self) -> None:
        if not self.semester_stats:
            messagebox.showwarning("警告", "暂无对比数据可导出")
            return

        file_path = filedialog.asksaveasfilename(
            title="导出对比报告",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not file_path:
            return

        try:
            if file_path.endswith(".json"):
                payload = {
                    "semester_stats": self.semester_stats,
                    "total_stats": self.total_stats,
                    "analysis": self.analysis_text.get("1.0", tk.END).strip(),
                }
                with open(file_path, "w", encoding="utf-8") as file_obj:
                    json.dump(payload, file_obj, ensure_ascii=False, indent=2)
            else:
                with open(file_path, "w", encoding="utf-8") as file_obj:
                    file_obj.write(self.analysis_text.get("1.0", tk.END))

            self.status_var.set(f"对比报告已保存: {os.path.basename(file_path)}")
            messagebox.showinfo("成功", "对比报告导出成功！")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("错误", f"导出失败：{exc}")

    def save_result(self) -> None:
        if self.current_result is None:
            messagebox.showwarning("警告", "请先进行计算")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存计算结果",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as file_obj:
                json.dump(self.current_result, file_obj, ensure_ascii=False, indent=2)
            self.status_var.set(f"结果已保存: {os.path.basename(file_path)}")
            messagebox.showinfo("成功", "结果保存成功！")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("错误", f"保存失败：{exc}")


def main() -> None:
    root = tk.Tk()
    app = GradeCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
