from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from statistics import variance
from typing import Any

import pandas as pd

SEMESTER_COL = "学年学期"
COURSE_NAME_COL = "课程名"
SCORE_COL = "总成绩"
CREDIT_COL = "学分"
COURSE_CATEGORY_COL = "课程类别"
COURSE_NATURE_COL = "课程性质"
PUBLIC_ELECTIVE_COL = "校公选课类别"
EXAM_TYPE_COL = "考试类型"
VALID_COL = "是否有效"

DEFAULT_GRADE_MAPPING: dict[str, float] = {
    "优秀": 95.0,
    "良好": 85.0,
    "中等": 75.0,
    "及格": 65.0,
    "不及格": 0.0,
}

COL_SEMESTER = "__semester"
COL_ORIGINAL_SCORE = "__original_score"
COL_CONVERTED_SCORE = "__converted_score"
COL_CREDIT = "__credit"
COL_IS_EXCLUDED = "__is_excluded"
COL_IS_VALID = "__is_valid"
COL_SHOULD_INCLUDE = "__should_include"


@dataclass
class SemesterStats:
    semester: str
    average: float
    total_courses: int
    included_courses: int
    excluded_courses: int
    total_credits: float
    max_score: float
    max_score_course: str
    min_score: float
    min_score_course: str
    courses: list[dict[str, Any]]
    calculation_time: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _clean_text_series(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.strip()


def _convert_numeric_exam_score(score: float) -> float:
    if score >= 90:
        return 95.0
    if score >= 80:
        return 85.0
    if score >= 70:
        return 75.0
    if score >= 60:
        return 65.0
    return 0.0


def _convert_scores_vectorized(
    raw_scores: pd.Series,
    exam_types: pd.Series,
    grade_mapping: dict[str, float],
) -> pd.Series:
    exam_type_clean = _clean_text_series(exam_types)
    raw_numeric = pd.to_numeric(raw_scores, errors="coerce")
    raw_text_mapped = _clean_text_series(raw_scores).map(grade_mapping)
    base_score = raw_numeric.where(raw_numeric.notna(), raw_text_mapped)

    is_exam_check = exam_type_clean.eq("考查")
    converted = base_score.copy()

    check_mask = is_exam_check & base_score.notna()
    if check_mask.any():
        check_values = base_score.loc[check_mask]
        converted.loc[check_mask] = check_values.map(_convert_numeric_exam_score)

    return pd.to_numeric(converted, errors="coerce")


def _build_excluded_mask(df: pd.DataFrame) -> pd.Series:
    category = _clean_text_series(df[COURSE_CATEGORY_COL])
    nature = _clean_text_series(df[COURSE_NATURE_COL])
    public_elective = _clean_text_series(df[PUBLIC_ELECTIVE_COL])

    has_public_elective_tag = public_elective.ne("") & public_elective.ne("nan")
    category_excluded = category.str.contains("选修|公选", regex=True)
    nature_excluded = nature.eq("选修")

    return has_public_elective_tag | category_excluded | nature_excluded


def prepare_dataframe(
    df: pd.DataFrame,
    grade_mapping: dict[str, float] | None = None,
) -> pd.DataFrame:
    if grade_mapping is None:
        grade_mapping = DEFAULT_GRADE_MAPPING

    work = df.copy()

    required_with_default = {
        COURSE_NAME_COL: "未知课程",
        SCORE_COL: "",
        CREDIT_COL: 0.0,
        COURSE_CATEGORY_COL: "",
        COURSE_NATURE_COL: "",
        PUBLIC_ELECTIVE_COL: "",
        EXAM_TYPE_COL: "",
        VALID_COL: "",
    }
    for column_name, default_value in required_with_default.items():
        if column_name not in work.columns:
            work[column_name] = default_value

    if SEMESTER_COL in work.columns:
        semester_clean = _clean_text_series(work[SEMESTER_COL]).replace("", "未标注学期")
    else:
        semester_clean = pd.Series(["当前文件"] * len(work), index=work.index)

    course_name = _clean_text_series(work[COURSE_NAME_COL]).replace("", "未知课程")
    credits = pd.to_numeric(work[CREDIT_COL], errors="coerce").fillna(0.0)
    converted_scores = _convert_scores_vectorized(work[SCORE_COL], work[EXAM_TYPE_COL], grade_mapping)

    valid_series = _clean_text_series(work[VALID_COL]).eq("是")
    excluded_series = _build_excluded_mask(work)
    include_series = valid_series & (~excluded_series) & converted_scores.notna() & credits.gt(0.0)

    work[COL_SEMESTER] = semester_clean
    work[COURSE_NAME_COL] = course_name
    work[COL_ORIGINAL_SCORE] = work[SCORE_COL]
    work[COL_CONVERTED_SCORE] = converted_scores
    work[COL_CREDIT] = credits
    work[COL_IS_VALID] = valid_series
    work[COL_IS_EXCLUDED] = excluded_series
    work[COL_SHOULD_INCLUDE] = include_series
    return work


def get_semester_names(prepared_df: pd.DataFrame) -> list[str]:
    semesters = prepared_df[COL_SEMESTER].dropna().astype(str).unique().tolist()
    semesters = [semester for semester in semesters if semester.strip()]
    semesters.sort()
    return semesters


def _course_rows(df: pd.DataFrame) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        original_score = row[COL_ORIGINAL_SCORE]
        converted_score = row[COL_CONVERTED_SCORE]
        rows.append(
            {
                "course_name": row[COURSE_NAME_COL],
                "original_score": "" if pd.isna(original_score) else original_score,
                "converted_score": "" if pd.isna(converted_score) else float(converted_score),
                "credit": float(row[COL_CREDIT]),
                "course_category": row[COURSE_CATEGORY_COL],
                "exam_type": row[EXAM_TYPE_COL],
                "should_include": bool(row[COL_SHOULD_INCLUDE]),
                "is_excluded": bool(row[COL_IS_EXCLUDED]),
                "is_valid": bool(row[COL_IS_VALID]),
                "semester": row[COL_SEMESTER],
            }
        )
    return rows


def calculate_semester_stats(prepared_df: pd.DataFrame, semester_name: str) -> SemesterStats:
    scope = prepared_df[prepared_df[COL_SEMESTER].astype(str) == semester_name]
    included = scope[scope[COL_SHOULD_INCLUDE]]

    total_courses = int(len(scope))
    included_courses = int(len(included))
    excluded_courses = total_courses - included_courses
    total_credits = float(included[COL_CREDIT].sum())

    if total_credits > 0:
        average = float((included[COL_CONVERTED_SCORE] * included[COL_CREDIT]).sum() / total_credits)
    else:
        average = 0.0

    if included.empty:
        max_score = 0.0
        min_score = 0.0
        max_score_course = "-"
        min_score_course = "-"
    else:
        max_idx = included[COL_CONVERTED_SCORE].idxmax()
        min_idx = included[COL_CONVERTED_SCORE].idxmin()
        max_row = included.loc[max_idx]
        min_row = included.loc[min_idx]
        max_score = float(max_row[COL_CONVERTED_SCORE])
        min_score = float(min_row[COL_CONVERTED_SCORE])
        max_score_course = str(max_row[COURSE_NAME_COL])
        min_score_course = str(min_row[COURSE_NAME_COL])

    return SemesterStats(
        semester=semester_name,
        average=round(average, 2),
        total_courses=total_courses,
        included_courses=included_courses,
        excluded_courses=excluded_courses,
        total_credits=total_credits,
        max_score=max_score,
        max_score_course=max_score_course,
        min_score=min_score,
        min_score_course=min_score_course,
        courses=_course_rows(scope),
        calculation_time=_now_str(),
    )


def calculate_all_semesters(prepared_df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for semester in get_semester_names(prepared_df):
        result[semester] = calculate_semester_stats(prepared_df, semester).to_dict()
    return result


def calculate_total_stats(prepared_df: pd.DataFrame) -> dict[str, Any]:
    included = prepared_df[prepared_df[COL_SHOULD_INCLUDE]].copy()
    course_rows = prepared_df.copy()
    course_rows[COURSE_NAME_COL] = (
        "[" + course_rows[COL_SEMESTER].astype(str) + "] " + course_rows[COURSE_NAME_COL].astype(str)
    )

    total_courses = int(len(prepared_df))
    included_courses = int(len(included))
    excluded_courses = total_courses - included_courses
    total_credits = float(included[COL_CREDIT].sum())
    weighted_sum = float((included[COL_CONVERTED_SCORE] * included[COL_CREDIT]).sum())
    average = weighted_sum / total_credits if total_credits > 0 else 0.0

    if included.empty:
        max_score = 0.0
        min_score = 0.0
        max_score_course = "-"
        min_score_course = "-"
    else:
        max_idx = included[COL_CONVERTED_SCORE].idxmax()
        min_idx = included[COL_CONVERTED_SCORE].idxmin()
        max_row = included.loc[max_idx]
        min_row = included.loc[min_idx]
        max_score = float(max_row[COL_CONVERTED_SCORE])
        min_score = float(min_row[COL_CONVERTED_SCORE])
        max_score_course = f"[{max_row[COL_SEMESTER]}] {max_row[COURSE_NAME_COL]}"
        min_score_course = f"[{min_row[COL_SEMESTER]}] {min_row[COURSE_NAME_COL]}"

    return SemesterStats(
        semester="全部学期",
        average=round(average, 2),
        total_courses=total_courses,
        included_courses=included_courses,
        excluded_courses=excluded_courses,
        total_credits=total_credits,
        max_score=max_score,
        max_score_course=max_score_course,
        min_score=min_score,
        min_score_course=min_score_course,
        courses=_course_rows(course_rows),
        calculation_time=_now_str(),
    ).to_dict()


def generate_analysis(
    semester_stats: dict[str, dict[str, Any]],
    total_stats: dict[str, Any],
) -> str:
    if not semester_stats:
        return "暂无数据\n"

    semesters = sorted(semester_stats.keys())
    # 无计入课程时均分字段也为 0.0，按计入学分筛选以保留真实零分。
    averages = {
        s: float(semester_stats[s]["average"])
        for s in semesters
        if semester_stats[s]["total_credits"] > 0
    }
    valid_semesters = list(averages)
    has_credits = total_stats["total_credits"] > 0
    total_average = f"{total_stats['average']:.2f} 分" if has_credits else "无计入课程"

    lines: list[str] = []
    lines.append("                    多学期成绩趋势分析报告\n")
    lines.append("【📊 总均分概览】")
    lines.append(f"  • 总加权平均分：{total_average}")
    lines.append(
        "  • 总计入课程："
        f"{total_stats['included_courses']} 门（{total_stats['total_courses']} 门总课程）"
    )
    lines.append(f"  • 总修读学分：{total_stats['total_credits']:.2f} 学分")
    if has_credits:
        lines.append(
            f"  • 当前范围最高分：{total_stats['max_score_course']}（{total_stats['max_score']:.2f} 分）"
        )
        lines.append(
            f"  • 当前范围最低分：{total_stats['min_score_course']}（{total_stats['min_score']:.2f} 分）"
        )
    lines.append("")
    lines.append("【一、平均分趋势】")

    for index, semester in enumerate(valid_semesters):
        score = averages[semester]
        if index == 0:
            trend = "（基准学期）"
        else:
            previous = valid_semesters[index - 1]
            delta = score - averages[previous]
            if delta > 0:
                trend = f"（↑ 较 {previous} 提升 {delta:.2f} 分）"
            elif delta < 0:
                trend = f"（↓ 较 {previous} 下降 {abs(delta):.2f} 分）"
            else:
                trend = f"（→ 与 {previous} 持平）"
        lines.append(f"  {semester}: {score:.2f} 分 {trend}")

    overall_delta = None
    if len(averages) > 1:
        first, last = valid_semesters[0], valid_semesters[-1]
        overall_delta = averages[last] - averages[first]
        if overall_delta > 0:
            change = f"上升了 {overall_delta:.2f} 分"
        elif overall_delta < 0:
            change = f"下降了 {abs(overall_delta):.2f} 分"
        else:
            change = "持平"
        lines.append(f"\n  ▶ 整体趋势：从 {first} 到 {last}，平均分{change}")
    elif averages:
        lines.append("\n  ▶ 整体趋势：样本学期不足，无法比较")
    else:
        lines.append("  无计入课程，无法分析趋势")

    lines.append("\n【二、学分修读情况】")
    lines.append(
        f"  累计修读学分：{total_stats['total_credits']:.2f} 学分（{total_stats['included_courses']} 门课程）"
    )

    lines.append("\n【三、各学期最高/最低分课程】")
    for semester in semesters:
        data = semester_stats[semester]
        if semester not in averages:
            lines.append(f"  {semester}: 无计入课程")
            continue
        lines.append(f"  {semester}:")
        lines.append(f"    最高分：{data['max_score_course']}（{data['max_score']:.2f} 分）")
        lines.append(f"    最低分：{data['min_score_course']}（{data['min_score']:.2f} 分）")

    lines.append("\n【四、总结与建议】")
    lines.append(f"  • 总加权均分：{total_average}")
    if overall_delta is not None:
        best_semester = max(averages, key=averages.__getitem__)
        weak_semester = min(averages, key=averages.__getitem__)
        lines.append(f"  • 表现最佳学期：{best_semester}")
        lines.append(f"  • 需要关注学期：{weak_semester}")

        score_var = variance(averages.values())
        if score_var <= 2:
            stability_text = "非常稳定"
        elif score_var <= 8:
            stability_text = "较为稳定"
        else:
            stability_text = "波动较大"
        lines.append(f"  • 成绩稳定性：{stability_text}（方差：{score_var:.2f}）")

        lines.append("\n  💡 建议：")
        if overall_delta >= 3:
            lines.append("      • 成绩持续进步，继续保持当前学习节奏。")
        elif overall_delta > 0:
            lines.append("      • 成绩稳中有升，建议保持优势课程并补齐短板。")
        elif overall_delta <= -3:
            lines.append("      • 成绩出现明显下滑，建议重点复盘课程投入与时间分配。")
        else:
            lines.append("      • 成绩小幅波动，建议继续保持稳定学习状态。")
    lines.append(f"\n报告生成时间：{_now_str()}")
    return "\n".join(lines)
