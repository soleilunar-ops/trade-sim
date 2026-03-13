"""포트폴리오 PDF 생성 서비스 — WeasyPrint + matplotlib."""

import base64
import io
import math
from uuid import UUID

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from weasyprint import HTML

from app.models.task_result import TaskResult
from app.models.task import Task
from app.models.user_profile import UserProfile
from app.models.user import User


# 파트 → 레이더 축 매핑 (6축)
PART_CATEGORY_MAP = {
    "export_doc": "서류",
    "import_contract": "서류",
    "customs": "통관",
    "import_customs": "통관",
    "fta": "FTA",
    "import_logistics": "물류",
    "sales": "영업",
    "email": "영업",
    "payment": "회계",
    "import_settlement": "회계",
    "fx": "회계",
    "report": "영업",
    "issue": "영업",
    "advanced": "영업",
}

RADAR_CATEGORIES = ["통관", "FTA", "서류", "물류", "회계", "영업"]

# 한글 폰트 설정
_FONT_SET = False


def _setup_korean_font():
    global _FONT_SET
    if _FONT_SET:
        return
    # Noto Sans CJK (Docker에서 설치)
    font_paths = fm.findSystemFonts()
    noto_fonts = [f for f in font_paths if "NotoSansCJK" in f]
    if noto_fonts:
        # 시스템에 설치된 Noto Sans CJK 폰트 직접 등록
        for fp in noto_fonts:
            try:
                fm.fontManager.addfont(fp)
            except Exception:
                pass
        # JP가 기본 — KR/JP 둘 다 한글 지원
        plt.rcParams["font.family"] = "Noto Sans CJK JP"
    else:
        plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["axes.unicode_minus"] = False
    _FONT_SET = True


class PDFGenerator:
    """WeasyPrint 기반 포트폴리오 PDF 생성."""

    async def generate_portfolio(
        self, db: AsyncSession, user_id: UUID, profile_id: UUID
    ) -> bytes:
        """포트폴리오 PDF 생성 → bytes 반환."""
        # 1. 사용자 + 프로필 조회
        user = await db.get(User, user_id)
        profile = await db.get(UserProfile, profile_id)
        if not user or not profile:
            raise ValueError("사용자 또는 프로필을 찾을 수 없습니다")

        # 2. task_results 조회 (해당 프로필)
        result = await db.execute(
            select(TaskResult, Task.name, Task.part)
            .join(Task, TaskResult.task_id == Task.id)
            .where(
                TaskResult.user_id == user_id,
                TaskResult.profile_id == profile_id,
                TaskResult.grade.isnot(None),
            )
            .order_by(TaskResult.created_at)
        )
        rows = result.all()

        # 3. 데이터 집계
        task_list = []
        grade_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
        category_scores: dict[str, list[float]] = {c: [] for c in RADAR_CATEGORIES}
        best_works = []

        for task_result, task_name, part in rows:
            grade = task_result.grade or "D"
            score = 0
            if task_result.score_rule and isinstance(task_result.score_rule, dict):
                score = task_result.score_rule.get("total_score", 0)

            grade_counts[grade] = grade_counts.get(grade, 0) + 1

            category = PART_CATEGORY_MAP.get(part, "영업")
            category_scores[category].append(score)

            created = task_result.created_at
            date_str = created.strftime("%m/%d") if created else ""

            task_list.append({
                "name": task_name,
                "grade": grade,
                "score": score,
                "date": date_str,
            })

            if grade == "A" and len(best_works) < 3:
                best_works.append({
                    "name": task_name,
                    "grade": grade,
                    "score": score,
                    "ai_eval": task_result.score_ai,
                })

        total_tasks = 44
        completed = len(task_list)
        avg_score = (
            sum(t["score"] for t in task_list) / completed if completed else 0
        )

        # 파트별 평균 점수
        part_scores = {}
        for cat in RADAR_CATEGORIES:
            scores = category_scores[cat]
            part_scores[cat] = sum(scores) / len(scores) if scores else 0

        # 4. 레이더 차트 생성
        chart_b64 = self._generate_radar_chart(part_scores)

        # 5. HTML 렌더링
        tier_labels = {
            "ncs": "NCS",
            "large_corp": "대기업",
            "small_corp": "중소기업",
        }
        career_labels = {
            "staff": "사원",
            "senior": "대리",
            "manager": "과장",
        }

        data = {
            "user_name": user.name,
            "profile_tier": tier_labels.get(profile.tier, profile.tier),
            "profile_career": career_labels.get(
                profile.career_level, profile.career_level
            ),
            "total_tasks": total_tasks,
            "completed": completed,
            "avg_score": round(avg_score, 1),
            "avg_grade": self._score_to_grade(avg_score),
            "grade_counts": grade_counts,
            "chart_b64": chart_b64,
            "task_list": task_list,
            "best_works": best_works,
        }
        html_str = self._render_html(data)

        # 6. PDF 변환
        return self._convert_to_pdf(html_str)

    def _score_to_grade(self, score: float) -> str:
        if score >= 90:
            return "A"
        elif score >= 75:
            return "B"
        elif score >= 60:
            return "C"
        return "D"

    def _generate_radar_chart(self, part_scores: dict) -> str:
        """matplotlib 레이더 차트 → base64 PNG."""
        _setup_korean_font()

        categories = RADAR_CATEGORIES
        values = [part_scores.get(c, 0) for c in categories]
        n = len(categories)

        angles = [i / n * 2 * math.pi for i in range(n)]
        values_plot = values + [values[0]]
        angles_plot = angles + [angles[0]]

        fig, ax = plt.subplots(figsize=(4, 4), subplot_kw=dict(polar=True))
        ax.fill(angles_plot, values_plot, color="#3B82F6", alpha=0.25)
        ax.plot(angles_plot, values_plot, color="#3B82F6", linewidth=2)
        ax.scatter(angles, values, color="#3B82F6", s=40, zorder=5)

        ax.set_xticks(angles)
        ax.set_xticklabels(categories, fontsize=11)
        ax.set_ylim(0, 100)
        ax.set_yticks([20, 40, 60, 80, 100])
        ax.set_yticklabels(["20", "40", "60", "80", "100"], fontsize=7, color="#999")
        ax.spines["polar"].set_color("#ddd")

        plt.tight_layout()

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        return base64.b64encode(buf.read()).decode("utf-8")

    def _render_html(self, data: dict) -> str:
        """HTML 문자열 생성."""
        # 태스크 행 생성
        task_rows = ""
        for i, t in enumerate(data["task_list"], 1):
            grade_class = f"grade-{t['grade'].lower()}"
            task_rows += f"""
            <tr>
                <td>{i}</td>
                <td>{t['name']}</td>
                <td><span class="grade-badge {grade_class}">{t['grade']}</span></td>
                <td>{t['score']}점</td>
                <td>{t['date']}</td>
            </tr>"""

        # 우수 결과물 섹션
        best_html = ""
        if data["best_works"]:
            best_items = ""
            for i, bw in enumerate(data["best_works"], 1):
                ai_detail = ""
                if bw.get("ai_eval") and isinstance(bw["ai_eval"], dict):
                    cats = bw["ai_eval"].get("categories", {})
                    if cats:
                        parts = []
                        for k, v in cats.items():
                            if isinstance(v, dict):
                                parts.append(f"{k} {v.get('score', '-')}/{v.get('max', 5)}")
                        if parts:
                            ai_detail = f'<p class="ai-detail">AI 평가: {", ".join(parts)}</p>'
                best_items += f"""
                <div class="best-item">
                    <h3>[{i}] {bw['name']} — {bw['grade']}등급 ({bw['score']}점)</h3>
                    {ai_detail}
                </div>"""
            best_html = f"""
            <div class="page-break"></div>
            <div class="section">
                <h2>우수 업무 결과물</h2>
                {best_items}
            </div>"""

        gc = data["grade_counts"]

        return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<style>
@page {{
    size: A4;
    margin: 2cm;
}}
body {{
    font-family: 'Noto Sans CJK KR', 'Noto Sans KR', sans-serif;
    color: #1a1a1a;
    line-height: 1.6;
    font-size: 11pt;
}}
.header {{
    text-align: center;
    margin-bottom: 30px;
    padding-bottom: 20px;
    border-bottom: 3px solid #3B82F6;
}}
.header h1 {{
    font-size: 22pt;
    color: #1E3A5F;
    margin: 0 0 5px 0;
}}
.header .subtitle {{
    color: #666;
    font-size: 10pt;
}}
.profile-box {{
    display: flex;
    justify-content: space-between;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 15px 20px;
    margin-bottom: 25px;
}}
.profile-box .item {{
    text-align: center;
}}
.profile-box .label {{
    font-size: 9pt;
    color: #64748B;
    display: block;
}}
.profile-box .value {{
    font-size: 14pt;
    font-weight: 700;
    color: #1E3A5F;
}}
.chart-section {{
    text-align: center;
    margin: 20px 0;
}}
.chart-section img {{
    max-width: 320px;
}}
.section {{
    margin-top: 25px;
}}
.section h2 {{
    font-size: 14pt;
    color: #1E3A5F;
    border-bottom: 2px solid #3B82F6;
    padding-bottom: 5px;
    margin-bottom: 15px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 10pt;
}}
th {{
    background: #1E3A5F;
    color: white;
    padding: 8px 10px;
    text-align: left;
}}
td {{
    padding: 6px 10px;
    border-bottom: 1px solid #E2E8F0;
}}
tr:nth-child(even) {{
    background: #F8FAFC;
}}
.grade-badge {{
    display: inline-block;
    width: 24px;
    height: 24px;
    line-height: 24px;
    text-align: center;
    border-radius: 4px;
    font-weight: 700;
    font-size: 10pt;
    color: white;
}}
.grade-a {{ background: #22C55E; }}
.grade-b {{ background: #3B82F6; }}
.grade-c {{ background: #F59E0B; }}
.grade-d {{ background: #EF4444; }}
.grade-summary {{
    display: flex;
    gap: 15px;
    margin-top: 15px;
    justify-content: center;
}}
.grade-summary .gs-item {{
    text-align: center;
    padding: 8px 20px;
    border-radius: 6px;
    background: #F1F5F9;
}}
.gs-item .gs-label {{
    font-size: 9pt;
    color: #666;
}}
.gs-item .gs-count {{
    font-size: 16pt;
    font-weight: 700;
}}
.page-break {{
    page-break-before: always;
}}
.best-item {{
    background: #F0FDF4;
    border: 1px solid #BBF7D0;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 12px;
}}
.best-item h3 {{
    margin: 0 0 5px 0;
    font-size: 11pt;
    color: #166534;
}}
.ai-detail {{
    margin: 5px 0 0 0;
    font-size: 9pt;
    color: #4B5563;
}}
.footer {{
    text-align: center;
    font-size: 8pt;
    color: #94A3B8;
    margin-top: 40px;
    padding-top: 10px;
    border-top: 1px solid #E2E8F0;
}}
</style>
</head>
<body>

<div class="header">
    <h1>무역 실무 포트폴리오</h1>
    <div class="subtitle">Trade Practice Portfolio</div>
</div>

<div class="profile-box">
    <div class="item">
        <span class="label">이름</span>
        <span class="value">{data['user_name']}</span>
    </div>
    <div class="item">
        <span class="label">프로필</span>
        <span class="value">{data['profile_tier']} × {data['profile_career']}</span>
    </div>
    <div class="item">
        <span class="label">수행 태스크</span>
        <span class="value">{data['completed']} / {data['total_tasks']}</span>
    </div>
    <div class="item">
        <span class="label">평균 점수</span>
        <span class="value">{data['avg_score']}점 ({data['avg_grade']})</span>
    </div>
</div>

<div class="chart-section">
    <h2 style="text-align:center; border:none;">역량 분포</h2>
    <img src="data:image/png;base64,{data['chart_b64']}" alt="역량 레이더 차트">
</div>

<div class="page-break"></div>

<div class="section">
    <h2>수행 업무 상세</h2>
    <table>
        <thead>
            <tr>
                <th>No</th>
                <th>태스크명</th>
                <th>등급</th>
                <th>점수</th>
                <th>수행일</th>
            </tr>
        </thead>
        <tbody>
            {task_rows}
        </tbody>
    </table>

    <div class="grade-summary">
        <div class="gs-item">
            <span class="gs-label">A등급</span>
            <div class="gs-count" style="color:#22C55E">{gc.get('A', 0)}</div>
        </div>
        <div class="gs-item">
            <span class="gs-label">B등급</span>
            <div class="gs-count" style="color:#3B82F6">{gc.get('B', 0)}</div>
        </div>
        <div class="gs-item">
            <span class="gs-label">C등급</span>
            <div class="gs-count" style="color:#F59E0B">{gc.get('C', 0)}</div>
        </div>
        <div class="gs-item">
            <span class="gs-label">D등급</span>
            <div class="gs-count" style="color:#EF4444">{gc.get('D', 0)}</div>
        </div>
    </div>
</div>

{best_html}

<div class="footer">
    무역 실무 시뮬레이터 — Trade Practice Simulator
</div>

</body>
</html>"""

    def _convert_to_pdf(self, html_str: str) -> bytes:
        """WeasyPrint로 HTML → PDF 변환."""
        return HTML(string=html_str).write_pdf()
