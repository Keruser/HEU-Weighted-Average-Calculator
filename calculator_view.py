from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass
from tkinter import ttk

from ui_theme import Theme


@dataclass(frozen=True, slots=True)
class ViewActions:
    select_file: Callable[[], None]
    calculate: Callable[[], None]
    save_result: Callable[[], None]
    refresh_comparison: Callable[[], None]
    export_comparison: Callable[[], None]
    semester_selected: Callable[[tk.Event], None]


class CalculatorView:
    def __init__(self, root: tk.Tk, theme: Theme, actions: ViewActions) -> None:
        self.root = root
        self.theme = theme
        self.actions = actions
        self._build_shell()
        self._build_calculator_tab()
        self._build_comparison_tab()
        self._build_status_bar()

    def _build_shell(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame = ttk.Frame(self.root, style="App.TFrame", padding=(20, 16, 20, 12))
        self.main_frame.grid(row=0, column=0, sticky="nsew")
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(2, weight=1)

        header = ttk.Frame(self.main_frame, style="Brand.TFrame", padding=(24, 18))
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="成绩均分计算器", style="Brand.Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="导入教务成绩表，快速核对计入课程、加权均分与学期趋势",
            style="Brand.Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.grid(row=2, column=0, sticky="nsew")
        self.calculator_tab = ttk.Frame(self.notebook, style="App.TFrame", padding=(0, 12, 0, 0))
        self.comparison_tab = ttk.Frame(self.notebook, style="App.TFrame", padding=(0, 12, 0, 0))
        self.notebook.add(self.calculator_tab, text="均分计算")
        self.notebook.add(self.comparison_tab, text="学期对比")

    def _build_calculator_tab(self) -> None:
        frame = self.calculator_tab
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        controls = ttk.Frame(frame, style="Card.TFrame", padding=16)
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        controls.columnconfigure(0, weight=1)
        ttk.Label(controls, text="导入与计算", style="Section.TLabel").grid(row=0, column=0, columnspan=5, sticky="w")

        self.file_path_var = tk.StringVar(value="请选择教务导出的 Excel 成绩表")
        self.file_path_entry = ttk.Entry(controls, textvariable=self.file_path_var)
        self.file_path_entry.grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=(0, 12), pady=(12, 10)
        )
        self.select_button = ttk.Button(
            controls,
            text="选择文件",
            style="Secondary.TButton",
            command=self.actions.select_file,
        )
        self.select_button.grid(row=1, column=2, padx=(0, 8), pady=(12, 10))
        self.calculate_button = ttk.Button(
            controls,
            text="计算均分",
            style="Primary.TButton",
            command=self.actions.calculate,
        )
        self.calculate_button.grid(row=1, column=3, padx=(0, 8), pady=(12, 10))
        self.save_button = ttk.Button(
            controls,
            text="保存结果",
            style="Secondary.TButton",
            command=self.actions.save_result,
        )
        self.save_button.grid(row=1, column=4, pady=(12, 10))

        ttk.Label(controls, text="计算范围", style="Muted.TLabel").grid(row=2, column=0, sticky="w")
        self.selected_semester_var = tk.StringVar(value="全部学期")
        self.semester_combo = ttk.Combobox(
            controls,
            textvariable=self.selected_semester_var,
            state="readonly",
            values=["全部学期"],
            width=28,
        )
        self.semester_combo.grid(row=2, column=1, sticky="w", padx=(8, 16))
        self.semester_combo.bind("<<ComboboxSelected>>", self.actions.semester_selected)
        ttk.Label(
            controls,
            text="仅计入有效课程，自动排除公选/选修课；考查课按等级或分段折算。",
            style="Muted.TLabel",
        ).grid(row=2, column=2, columnspan=3, sticky="w")

        metrics = ttk.Frame(frame, style="App.TFrame")
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        metric_specs = (
            ("加权均分", "average_var", "学分加权"),
            ("计入课程", "courses_var", "计入 / 总数"),
            ("计入学分", "credits_var", "有效课程学分"),
            ("成绩区间", "range_var", "最高 / 最低"),
        )
        for column, (label, variable_name, note) in enumerate(metric_specs):
            metrics.columnconfigure(column, weight=1, uniform="metric")
            card = ttk.Frame(metrics, style="Card.TFrame", padding=(16, 12))
            card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 4, 0 if column == 3 else 4))
            value_var = tk.StringVar(value="—")
            setattr(self, variable_name, value_var)
            ttk.Label(card, text=label, style="Metric.Label.TLabel").grid(row=0, column=0, sticky="w")
            ttk.Label(card, textvariable=value_var, style="Metric.Value.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 2))
            ttk.Label(card, text=note, style="Metric.Note.TLabel").grid(row=2, column=0, sticky="w")

        table_card = ttk.Frame(frame, style="Card.TFrame", padding=16)
        table_card.grid(row=2, column=0, sticky="nsew")
        table_card.columnconfigure(0, weight=1)
        table_card.rowconfigure(2, weight=1)
        ttk.Label(table_card, text="课程明细", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.scope_var = tk.StringVar(value="选择文件并完成计算后，可在此核对每门课程是否计入。")
        ttk.Label(table_card, textvariable=self.scope_var, style="Muted.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 10))

        columns = ("课程名", "原成绩", "折算成绩", "学分", "课程类别", "考试类型", "计入状态")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings")
        widths = (260, 90, 90, 80, 160, 90, 90)
        for column, width in zip(columns, widths, strict=True):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=width, anchor="w" if column in {"课程名", "课程类别"} else "center")
        self.tree.grid(row=2, column=0, sticky="nsew")
        self.tree.tag_configure("included", foreground=self.theme.success)
        self.tree.tag_configure("excluded", foreground=self.theme.warning)
        vertical = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        vertical.grid(row=2, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(table_card, orient="horizontal", command=self.tree.xview)
        horizontal.grid(row=3, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)

        self.calculate_button.state(["disabled"])
        self.save_button.state(["disabled"])

    def _build_comparison_tab(self) -> None:
        frame = self.comparison_tab
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        toolbar = ttk.Frame(frame, style="Card.TFrame", padding=16)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        toolbar.columnconfigure(0, weight=1)
        ttk.Label(toolbar, text="学期趋势与总览", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.refresh_button = ttk.Button(
            toolbar,
            text="刷新对比",
            style="Secondary.TButton",
            command=self.actions.refresh_comparison,
        )
        self.refresh_button.grid(row=0, column=1, padx=(8, 8))
        self.export_button = ttk.Button(
            toolbar,
            text="导出报告",
            style="Secondary.TButton",
            command=self.actions.export_comparison,
        )
        self.export_button.grid(row=0, column=2)

        paned = ttk.PanedWindow(frame, orient="vertical")
        paned.grid(row=1, column=0, sticky="nsew")
        overview = ttk.Frame(paned, style="Card.TFrame", padding=16)
        analysis = ttk.Frame(paned, style="Card.TFrame", padding=16)
        paned.add(overview, weight=3)
        paned.add(analysis, weight=4)

        overview.columnconfigure(0, weight=1)
        overview.rowconfigure(1, weight=1)
        ttk.Label(overview, text="学期概览", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))
        columns = ("学期", "均分", "计入课程", "总课程", "总学分", "最高分", "最低分")
        self.comparison_tree = ttk.Treeview(overview, columns=columns, show="headings", height=7)
        for column in columns:
            self.comparison_tree.heading(column, text=column)
            self.comparison_tree.column(column, width=132, anchor="center")
        self.comparison_tree.column("学期", width=220, anchor="w")
        self.comparison_tree.grid(row=1, column=0, sticky="nsew")
        self.comparison_tree.tag_configure("total", background=self.theme.surface_muted, foreground=self.theme.brand)
        overview_scroll = ttk.Scrollbar(overview, orient="vertical", command=self.comparison_tree.yview)
        overview_scroll.grid(row=1, column=1, sticky="ns")
        self.comparison_tree.configure(yscrollcommand=overview_scroll.set)

        analysis.columnconfigure(0, weight=1)
        analysis.rowconfigure(1, weight=1)
        ttk.Label(analysis, text="趋势解读", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))
        self.analysis_text = tk.Text(
            analysis,
            height=12,
            wrap="word",
            borderwidth=0,
            background=self.theme.surface,
            foreground=self.theme.text,
            font=(self.theme.font, 11),
            padx=4,
            pady=4,
        )
        self.analysis_text.grid(row=1, column=0, sticky="nsew")
        analysis_scroll = ttk.Scrollbar(analysis, orient="vertical", command=self.analysis_text.yview)
        analysis_scroll.grid(row=1, column=1, sticky="ns")
        self.analysis_text.configure(yscrollcommand=analysis_scroll.set)
        self.refresh_button.state(["disabled"])
        self._reset_comparison()

    def _reset_comparison(self) -> None:
        self.comparison_tree.delete(*self.comparison_tree.get_children())
        self.set_analysis("完成均分计算后，点击“刷新对比”查看多学期趋势。")
        self.export_button.state(["disabled"])

    def _build_status_bar(self) -> None:
        self.status_var = tk.StringVar(value="就绪 · 请选择 Excel 成绩表")
        self.status_label = ttk.Label(self.main_frame, textvariable=self.status_var, style="Status.TLabel")
        self.status_label.grid(row=3, column=0, sticky="ew", pady=(8, 0))

    def set_file_path(self, file_path: str) -> None:
        self.file_path_var.set(file_path)
        self.file_path_entry.xview_moveto(1.0)
        self.root.after_idle(self.file_path_entry.xview_moveto, 1.0)

    def set_file_ready(self) -> None:
        self.calculate_button.state(["!disabled"])
        self.save_button.state(["disabled"])
        self.refresh_button.state(["disabled"])
        self._reset_comparison()

    def set_result_ready(self) -> None:
        self.save_button.state(["!disabled"])
        self.refresh_button.state(["!disabled"])
        self._reset_comparison()

    def set_comparison_ready(self) -> None:
        self.export_button.state(["!disabled"])

    def set_status(self, message: str, kind: str = "default") -> None:
        styles = {
            "default": "Status.TLabel",
            "success": "Status.Success.TLabel",
            "warning": "Status.Warning.TLabel",
            "error": "Status.Error.TLabel",
        }
        self.status_var.set(message)
        self.status_label.configure(style=styles[kind])

    def set_metrics(self, average: str, courses: str, credits: str, score_range: str) -> None:
        self.average_var.set(average)
        self.courses_var.set(courses)
        self.credits_var.set(credits)
        self.range_var.set(score_range)

    def set_analysis(self, content: str) -> None:
        self.analysis_text.configure(state="normal")
        self.analysis_text.delete("1.0", "end")
        self.analysis_text.insert("end", content)
        self.analysis_text.configure(state="disabled")
