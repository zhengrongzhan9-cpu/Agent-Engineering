"""运行 Day 5 配对实验。中断后重新运行可补齐未完成的组。"""
import csv
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from time import perf_counter
from urllib.error import HTTPError

from baseline import baseline
from reflection_q01 import (API_FIELDS, EVALUATION, ROOT, api_response,
                            load_api_config, make_context, reflect)

RESULT = EVALUATION / "experiment_results.json"
SOURCE = "https://disc.static.szse.cn/disc/disk03/finalpage/2025-03-14/60f3502e-72d6-4b20-9f9f-026c73a57c83.PDF"
TITLE = "宁德时代新能源科技股份有限公司2024年年度报告"
# 资料栏保留原表值。同比和利润率由答题组独立计算。
EXCERPTS = {
    "income": "第119页，合并利润表。下列数值依次为2024年、2023年，单位千元。营业收入 362,012,554、400,917,045；营业成本 273,518,959、323,982,130。",
    "profit": "第120页，合并利润表（续）。下列数值依次为2024年、2023年，单位千元。净利润 54,006,794、46,761,034；归属于母公司股东的净利润 50,744,682、44,121,248。",
    "cash": "第123页，合并现金流量表，经营活动产生的现金流量净额（千元），2024年96,990,345，2023年92,826,124。",
    "products": "第19页，营业收入构成。2024年营业收入合计362,012,554千元。分产品占营业收入比重：动力电池系统69.90%，储能电池系统15.83%，电池材料及回收7.93%，电池矿产资源1.52%，其他业务4.83%。",
    "risks": "第39–40页，可能面对的风险。宏观经济与市场波动会影响需求；新增电池产能使市场竞争加剧；电池性能要求提升带来新产品和技术开发风险；原材料价格及供应存在波动。",
    "scope": "封面、第2页：报告期为2024年度。有关未来发展规划的前瞻性陈述不构成实质承诺。"
}
MATERIAL = {"Q02":["profit"], "Q04":["income"], "Q05":["products"],
            "Q06":["income","profit","cash"], "Q07":["risks"],
            "Q08":["income","profit"], "Q10":["scope"]}


def evidence(qid):
    if qid in ("Q01", "Q03", "Q09"):
        return (EVALUATION / "evidence/Q01.md").read_text(encoding="utf-8")
    return "\n".join([TITLE, SOURCE] + [EXCERPTS[k] for k in MATERIAL[qid]])


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_arm(case, arm):
    trace = []
    started = perf_counter()
    def step(name, instruction):
        prompt = make_context(case["question"], case["evidence"]) + "\n" + instruction
        call = {"stage": name, "prompt": prompt}
        trace.append(call)
        t = perf_counter()
        try:
            response = api_response(prompt)
            call["response"] = response
            answer = response["choices"][0]["message"]["content"].strip()
            if not answer or response["choices"][0].get("finish_reason") == "length":
                raise ValueError("incomplete response")
            return answer
        finally:
            call["seconds"] = round(perf_counter()-t, 3)

    output = {"trace": trace, "answer": None, "status": "error", "cost_usd": None}
    try:
        output["answer"] = (baseline if arm == "baseline" else reflect)(step)
        output["status"] = "ok"
    except Exception as exc:
        output["error"] = type(exc).__name__
        if isinstance(exc, HTTPError):
            output["error"] += f" HTTP {exc.code}"
    output["seconds"] = round(perf_counter()-started, 3)
    for key in ("prompt_tokens", "completion_tokens"):
        counts = [c.get("response", {}).get("usage", {}).get(key) for c in trace]
        output[key] = sum(counts) if all(isinstance(n, int) for n in counts) else None
    return output


def export_review(data):
    arms = ("baseline", "reflection")
    metrics = ("F", "S", "C")
    rows, pairs, failures = [], [], []
    for case in data["cases"]:
        scores = []
        for arm in arms:
            output = case.get(arm, {})
            review = output.get("review", {})
            marks = {m: review.get(m, "NE") for m in metrics}
            score = None if "NE" in marks.values() else sum(v == "PASS" for v in marks.values()) * 100 / 3
            scores.append(score)
            reason = review.get("reason", output.get("error", "待核验"))
            if "FAIL" in marks.values():
                failures.append(f"- {case['id']} {arm}：{reason}")
            rows.append(dict(id=case["id"], arm=arm, status=output.get("status","pending"),
                             **marks, T="N/A", score_pct=round(score,2) if score is not None else "NE",
                             reason=reason, seconds=output.get("seconds","unknown"),
                             input_tokens=output.get("prompt_tokens"), output_tokens=output.get("completion_tokens"),
                             cost_usd="unknown", delta_pp="NE"))
        if None not in scores:
            delta = scores[1] - scores[0]
            pairs.append((scores[0], scores[1], delta))
            for row in rows[-2:]:
                row["delta_pp"] = round(delta, 2)
    with (EVALUATION/"evaluation_results.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    n = len(pairs)
    report = ["# Day 5 · 两轮反思是否改善金融问答？", "",
              f"采用 Day 3 rubric 的十题配对实验。已完成评分 {n}/10 对。"]
    if n:
        a,b,d = [sum(p[i] for p in pairs)/n for i in range(3)]
        w = sum(p[2]>0 for p in pairs)
        l = sum(p[2]<0 for p in pairs)
        report += ["", f"Baseline 平均 {a:.2f} 分，Reflection 平均 {b:.2f} 分（满分 100）。"
                   f"反思组平均分差 {d:+.2f} 个百分点，{w} 胜、{n-w-l} 平、{l} 负。"]
    report += ["", "| 组别 | F 通过 | S 通过 | C 通过 | 整题通过 | 平均耗时（秒/题） | 总输入 token | 总输出 token |",
               "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in arms:
        group = [r for r in rows if r["arm"] == arm and r["status"] == "ok"]
        assessed = [r for r in group if r["score_pct"] != "NE"]
        counts = [str(sum(r[m]=="PASS" for r in assessed))+"/"+str(len(assessed)) for m in metrics]
        counts.append(str(sum(r["score_pct"]==100 for r in assessed))+"/"+str(len(assessed)))
        latency = f"{sum(r['seconds'] for r in group)/len(group):.2f}" if group else "unknown"
        tokens = [str(sum(r[k] for r in group)) if group and all(r[k] is not None for r in group) else "unknown"
                  for k in ("input_tokens","output_tokens")]
        report.append("| " + " | ".join([arm]+counts+[latency]+tokens) + " |")
    report += ["", "## 如何复核", "",
               f"两组请求同一模型 `{data['config']['model']}`，题目与材料逐字相同，采用服务端默认采样。"
               "基线独立生成一次；反思组独立起草，沿用 Day 4 的两次批评与两次修订。奇偶题交换先运行的组，最多三个题对并发。"
               "端到端时间逐组测量，token 汇总该组所有步骤；连通性探针单独排除。服务响应没有实际账单金额，美元成本记 unknown。",
               "", "逐项核对终稿的事实准确性 F、来源完整性 S 和任务完成度 C。关键事实须可追溯到原报告；"
               "仅提示词附有出处不算终稿给出了来源。Q10 按证据时间边界判断。两组工具使用 T 均为 N/A。"
               "同比和毛利率容差 ±0.05 个百分点；金额按显示精度核对。三个适用指标等权，含 NE 的题对不计分差。",
               "", "Q01、Q03、Q09 共用已有 Q01 证据。其他题使用同一年报的指定页摘录，均保存于 JSON。"
               "评分使用原表和独立复算；2023 年采用本期年报列示的可比数据。"
               f"[深交所披露的原始年报]({SOURCE})", "", "## 未通过项目及原因", ""]
    report += failures or ["已核验的终稿中未发现 FAIL。"]
    report += ["", "## 解释范围", "", "十题来自同一家公司和年度，各组每题只运行一次。已向模型给出相关材料，"
               "因此实验衡量阅读、计算、引用和修订能力；检索质量需另行测试。Day 4 的批评指令明确要求检查出处，"
               "组间差异包含这一提示的作用。两组初稿独立采样，无法把每一处分差完全归因于修订。评分由 Codex 据原表复核，未经独立盲审。"]
    (EVALUATION/"experiment_report.md").write_text("\n".join(report)+"\n", encoding="utf-8")


def main():
    if sys.argv[1:] == ["--report"]:
        export_review(json.loads(RESULT.read_text(encoding="utf-8")))
        return
    load_api_config(ROOT.parent / ".env")
    cases = json.loads((EVALUATION/"test_dataset.json").read_text(encoding="utf-8-sig"))
    inputs = [{"id": c["id"], "question": c["question"], "evidence": evidence(c["id"])} for c in cases]
    if [c["id"] for c in inputs] != [f"Q{i:02}" for i in range(1, 11)]:
        sys.exit("测试集须为 Q01–Q10")
    signature = {"model": os.getenv("LLM_MODEL"), "dataset": digest(EVALUATION/"test_dataset.json"),
                 "rubric": digest(EVALUATION/"evaluation_rubric.md"),
                 "inputs": hashlib.sha256(json.dumps(inputs).encode()).hexdigest(),
                 "agent": digest(ROOT/"reflection_q01.py"), "baseline": digest(ROOT/"baseline.py")}
    data = {"config": signature, "created": datetime.now(timezone.utc).isoformat(), "cases": inputs}
    if RESULT.exists():
        data = json.loads(RESULT.read_text(encoding="utf-8"))
        if data["config"] != signature:
            sys.exit("配置或材料已变更，请先归档原实验。")
    if any(not os.getenv(k) for k in API_FIELDS):
        sys.exit("缺少项目 API 配置")
    def pair(c):
        arms = ["baseline", "reflection"]
        if int(c["id"][1:]) % 2 == 0:
            arms.reverse()
        return {arm: run_arm(c, arm) for arm in arms if c.get(arm, {}).get("status") != "ok"}
    with ThreadPoolExecutor(max_workers=3) as pool:
        pending = {pool.submit(pair,c): c for c in data["cases"]}
        for job in as_completed(pending):
            c = pending[job]
            updates = job.result()
            if updates:
                c.update(updates)
                temp = RESULT.with_suffix(".tmp")
                temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                temp.replace(RESULT)
            print(c["id"], c["baseline"]["status"], c["reflection"]["status"], flush=True)
    export_review(data)


if __name__ == "__main__":
    main()
