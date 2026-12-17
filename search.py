"""
BOSS直聘「展陈设计师」招聘数据采集与薪资区间分析
依赖: pip install DrissionPage pandas
"""

import csv
import json
import re
import time
from dataclasses import dataclass, field, asdict
from typing import Any

from DrissionPage import ChromiumPage, ChromiumOptions
import pandas as pd

# ===================== 配置 =====================
KEYWORD = "展陈设计师"
CITY_CODE = "101020100"          # 101020100=上海; 101010100=北京; 101280100=广州
MAX_PAGES = 10
DETAIL_SLEEP = 3.0               # 详情请求间隔，不宜过短
COOKIE_TTL = 4                   # 每个 cookie 约可支撑 4 次详情
LIST_API = "/wapi/zpgeek/pc/recommend/job/list.json"
DETAIL_API = "/wapi/zpgeek/job/detail.json"


@dataclass
class JobRecord:
    job_id: str = ""
    title: str = ""
    company: str = ""
    salary_raw: str = ""
    salary_min: float | None = None
    salary_max: float | None = None
    experience: str = ""
    education: str = ""
    skills: list[str] = field(default_factory=list)
    industry: str = ""
    scale: str = ""
    city: str = ""
    district: str = ""
    welfare: list[str] = field(default_factory=list)
    # 详情字段
    description: str = ""          # 含项目经历 / 实战经验要求
    project_keywords: list[str] = field(default_factory=list)  # 从描述中抽出的项目/实战关键词
    boss_name: str = ""
    job_link: str = ""


def parse_salary(salary_desc: str) -> tuple[float | None, float | None]:
    """把 '8-13K' / '15-25K·14薪' / '200-300元/天' 解析为月薪区间 (K)"""
    if not salary_desc:
        return None, None
    s = salary_desc.replace("·", " ").split()[0].strip()
    # 按天/时薪，暂不纳入月薪区间分析
    if "/天" in salary_desc or "/时" in salary_desc or "元" in s and "K" not in s:
        return None, None
    m = re.search(r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*[Kk千]", s)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"(\d+(?:\.\d+)?)\s*[Kk千]", s)
    if m:
        v = float(m.group(1))
        return v, v
    return None, None


# 项目/实战经历的高频触发词（可按需扩充）
PROJECT_HINTS = [
    "项目", "实战", "落地", "独立完成", "主导", "负责过", "案例",
    "经验", "年以上", "展厅", "展馆", "博物馆", "空间", "陈列",
    "3DMAX", "CAD", "SketchUp", "PS", "施工图", "效果图",
]

def extract_project_hints(text: str) -> list[str]:
    """从岗位描述中粗筛与项目/实战相关的关键词句片段"""
    if not text:
        return []
    hits = []
    for hint in PROJECT_HINTS:
        if hint in text:
            hits.append(hint)
    # 额外抽取含有“项目”“实战”的短句（截断到 80 字以内）
    for sentence in re.split(r"[。；\n]", text):
        if ("项目" in sentence or "实战" in sentence) and len(sentence) <= 120:
            hits.append(sentence.strip())
    # 去重，保留顺序
    seen = set()
    out = []
    for h in hits:
        if h not in seen:
            seen.add(h)
            out.append(h)
    return out[:8]


class BossZhipinScraper:
    def __init__(self, headless: bool = True):
        opts = ChromiumOptions()
        opts.headless(headless)          # 首次调试可设为 False，观察页面加载
        opts.set_argument("--disable-blink-features=AutomationControlled")
        self.page = ChromiumPage(opts)
        self._cookie_used = 0
        self._cookies: str = ""

    def _refresh_cookies(self):
        """在浏览器会话中重新提取 cookie 字符串"""
        cookies = self.page.cookies()
        self._cookies = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
        self._cookie_used = 0
        print(f"[cookie] 已刷新，共 {len(cookies)} 条")

    def _ensure_cookies(self):
        if not self._cookies or self._cookie_used >= COOKIE_TTL:
            self._refresh_cookies()

    def _api_get(self, api_path: str, params: str = "") -> dict:
        """在当前浏览器上下文中 fetch 内部 API，避免 http_get 的 cookie 校验失败"""
        self._ensure_cookies()
        url = api_path + (("?" + params) if params else "")
        raw = self.page.run_js(f"""
            return fetch("{url}", {{
                headers: {{ "accept": "application/json" }},
                credentials: "include"
            }}).then(r => r.text());
        """)
        self._cookie_used += 1
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"code": -1, "msg": raw[:200]}

    def open_search_page(self):
        """打开搜索页，让浏览器完成风控初始化"""
        url = f"https://www.zhipin.com/web/geek/jobs?query={KEYWORD}&city={CITY_CODE}"
        self.page.get(url)
        time.sleep(4)   # 等待风控 JS 执行完毕
        self._refresh_cookies()

    def fetch_list_page(self, page_num: int) -> tuple[list[dict], bool]:
        """拉取一页列表，返回 (jobList, hasMore)"""
        # 关键：所有筛选参数都传，即使为空（与真实页面行为一致）
        params = (
            f"page={page_num}&pageSize=15&city={CITY_CODE}"
            f"&experience=&degree=&salary=&industry=&scale="
            f"&jobType=&encryptExpectId=&mixExpectType=&expectInfo="
            f"&query={KEYWORD}"
        )
        data = self._api_get(LIST_API, params)
        if data.get("code") != 0:
            print(f"[列表] page={page_num} 失败: {data.get('msg', 'unknown')}")
            return [], False
        zp = data.get("zpData") or {}
        jobs = zp.get("jobList") or []
        has_more = bool(zp.get("hasMore"))
        print(f"[列表] page={page_num}: {len(jobs)} 条, hasMore={has_more}")
        return jobs, has_more

    def fetch_detail(self, security_id: str) -> dict:
        """拉取职位详情，提取 postDescription / showSkills 等"""
        if not security_id:
            return {}
        data = self._api_get(
            DETAIL_API,
            f"securityId={security_id}"
        )
        if data.get("code") != 0:
            return {}
        return data.get("zpData") or {}

    def _to_record(self, raw: dict, detail: dict | None = None) -> JobRecord:
        rec = JobRecord()
        rec.job_id = raw.get("encryptJobId") or raw.get("securityId") or ""
        rec.title = raw.get("jobName", "")
        rec.company = raw.get("brandName", "")
        rec.salary_raw = raw.get("salaryDesc", "")
        rec.salary_min, rec.salary_max = parse_salary(rec.salary_raw)
        rec.experience = raw.get("jobExperience", "")
        rec.education = raw.get("jobDegree", "")
        rec.skills = raw.get("skills") or []
        rec.industry = raw.get("brandIndustry", "")
        rec.scale = raw.get("brandScaleName", "")
        rec.city = raw.get("cityName", "")
        rec.district = raw.get("areaDistrict", "")
        rec.welfare = raw.get("welfareList") or []
        rec.boss_name = raw.get("bossName", "")

        if detail:
            # 详情字段名因接口版本略有差异，做兼容
            rec.description = (
                detail.get("postDescription")
                or detail.get("jobDescription")
                or detail.get("description")
                or ""
            )
            # 详情中的技能可能比列表更完整
            extra_skills = detail.get("showSkills") or detail.get("skills") or []
            if isinstance(extra_skills, list):
                rec.skills = list(dict.fromkeys(rec.skills + extra_skills))
            rec.project_keywords = extract_project_hints(rec.description)

        rec.job_link = f"https://www.zhipin.com/job_detail/{rec.job_id}.html" if rec.job_id else ""
        return rec

    def run(self) -> list[JobRecord]:
        self.open_search_page()
        all_jobs: list[dict] = []
        for p in range(1, MAX_PAGES + 1):
            jobs, has_more = self.fetch_list_page(p)
            all_jobs.extend(jobs)
            if not has_more or not jobs:
                break
            time.sleep(2)

        records: list[JobRecord] = []
        for i, raw in enumerate(all_jobs, 1):
            detail = self.fetch_detail(raw.get("securityId", ""))
            rec = self._to_record(raw, detail)
            records.append(rec)
            print(f"  [{i}/{len(all_jobs)}] {rec.title} | {rec.salary_raw} | {rec.experience} | 技能: {','.join(rec.skills[:4])}")
            if i < len(all_jobs):
                time.sleep(DETAIL_SLEEP)

        self.page.quit()
        return records


# ===================== 薪资区间分析 =====================
def analyze_salary(records: list[JobRecord]) -> pd.DataFrame:
    rows = []
    for r in records:
        if r.salary_min is None or r.salary_max is None:
            continue
        rows.append({
            "工作年限": r.experience or "未标注",
            "薪资下限(K)": r.salary_min,
            "薪资上限(K)": r.salary_max,
            "薪资中值(K)": round((r.salary_min + r.salary_max) / 2, 1),
            "技能要求": " / ".join(r.skills[:6]),
            "业务方向": r.industry,
        })
    df = pd.DataFrame(rows)
    if df.empty:
        print("没有可分析的薪资数据（可能全部为日薪/面议）。")
        return df

    print("\n========== 按工作年限的薪资区间 ==========")
    order = ["1年以内", "1-3年", "3-5年", "5-10年", "10年以上", "未标注"]
    present = [o for o in order if o in df["工作年限"].unique()]
    agg = df.groupby("工作年限").agg(
        岗位数=("薪资中值(K)", "count"),
        薪资下限均值=("薪资下限(K)", "mean"),
        薪资上限均值=("薪资上限(K)", "mean"),
        薪资中值均值=("薪资中值(K)", "mean"),
    ).round(1)
    agg = agg.reindex([o for o in order if o in agg.index])
    print(agg.to_string())

    print("\n========== 薪资区间分布（按中值分箱） ==========")
    df["区间"] = pd.cut(
        df["薪资中值(K)"],
        bins=[0, 8, 12, 16, 20, 30, 100],
        labels=["<8K", "8-12K", "12-16K", "16-20K", "20-30K", ">30K"],
        right=False,
    )
    dist = df["区间"].value_counts().sort_index()
    for label, count in dist.items():
        bar = "█" * int(count / max(dist.max(), 1) * 30)
        print(f"  {str(label):>7s} | {bar} {count}")

    print("\n========== 高频技能要求（Top 15） ==========")
    from collections import Counter
    skill_counter = Counter()
    for r in records:
        skill_counter.update(r.skills)
    for skill, cnt in skill_counter.most_common(15):
        print(f"  {skill:20s} {cnt:>3d} 次")

    print("\n========== 业务方向分布（行业） ==========")
    for ind, cnt in Counter(r.industry for r in records if r.industry).most_common(10):
        print(f"  {ind:25s} {cnt:>3d} 个岗位")

    return agg


def export(records: list[JobRecord], prefix: str = "zhanchang_designer"):
    # CSV（适合 Excel 查看）
    csv_path = f"{prefix}_jobs.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(records[0]).keys()))
        writer.writeheader()
        for r in records:
            row = asdict(r)
            row["skills"] = " | ".join(row["skills"])
            row["welfare"] = " | ".join(row["welfare"])
            row["project_keywords"] = " | ".join(row["project_keywords"])
            writer.writerow(row)
    print(f"\n[导出] CSV -> {csv_path}")

    # JSON（保留完整结构）
    json_path = f"{prefix}_jobs.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump([asdict(r) for r in records], f, ensure_ascii=False, indent=2)
    print(f"[导出] JSON -> {json_path}")


# ===================== 入口 =====================
if __name__ == "__main__":
    scraper = BossZhipinScraper(headless=True)
    records = scraper.run()

    if not records:
        print("未抓到任何岗位，请检查关键词、城市代码或登录态。")
        raise SystemExit(1)

    analyze_salary(records)
    export(records, prefix=f"boss_{KEYWORD}")