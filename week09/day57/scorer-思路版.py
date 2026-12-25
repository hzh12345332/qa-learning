#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""项目 3 评分器 —— 最小闭环（先让 7 条样例能走通）Day 57 自己照骨架逐步拼出来的 v0 存档（不参与运行）；运行版在 ai-testcase-lab/src/scorer.py（思路版=commit 243a8f0）"""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = {"validity": 0.4, "executable": 0.3, "coverage": 0.3}
ACTION_RE = re.compile(r"点击|输入|提交|调用|调\s|打开|访问|请求|发送|选择|进入|删除|取消|修改|上传|\b(GET|POST|PUT|DELETE|PATCH)\b")
EXPECT_RE = re.compile(r"\b[1-5]\d\d\b|「[^」]+」|返回|含|变成|显示|出现|等于|列表")
PRECOND_RE = re.compile(r"已|存在|有一场|账号|token|进入|登录|注册")
CHANNEL_RE = re.compile(r"网站内|站内信|短信|邮件|App|推送")
PATH_RE = re.compile(r"(?<![A-Za-z0-9_])/[A-Za-z][A-Za-z0-9_\-/]*")
SIM_THRESHOLD = 0.85  # 待实验（12/28–29）：先沿用 scoring.md 的值
BOUNDARY_RE = re.compile(r"重复|为空|非法|无效|过期|取消|并发|越权|重名|失败|重试|负数|不存在|已过|关闭|边界|超时|权限")


def load_requirements():
    reqs = {}
    for line in (ROOT / "data" / "requirements.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        reqs[r["id"]] = r
    return reqs

def norm(s):
    return re.sub(r"[\s，。；：、（）()「」“”\"'/,.;:!?\-]", "", s)

def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)}

def case_text(case):
    return " ".join(str(case.get(k, "")) for k in ("precondition", "steps", "expected"))

def similarity(a, b):
    """相似度 v0：用例正文（前置+步骤+预期）的字符 2-gram Jaccard。"""
    A, B = bigrams(case_text(a)), bigrams(case_text(b))
    return len(A & B) / len(A | B) if A | B else 0.0

def validity(case, req):
    """维度一 有效性：找得到功能吗？有没有需求没写的细节？"""
    text = req["text"]
    joined = case_text(case)
    paths = PATH_RE.findall(joined)
    for p in paths:
        if p not in text:
            return 0, "路径 %s 不在需求里（捏造）" % p
    if not paths:
        cjk = "".join(c for c in norm(joined) if "\u4e00" <= c <= "\u9fff")
        pairs = {cjk[i:i + 2] for i in range(len(cjk) - 1)}
        if not any(p in text for p in pairs):
            return 0, "用例内容在需求文本里找不到（疑似捏造）"
    details = re.findall(r"「[^」]+」|\d+", case["expected"]) + CHANNEL_RE.findall(case["expected"])
    values = [d.strip("「」") for d in details]
    missing = [d for d in values if d not in text]
    if details and not missing:
        return 5, "预期里的细节都能在需求里找到"
    if missing:
        return 4, "补了需求没写的细节：%s" % "、".join(missing)
    return 4, "预期只有方向，没写需求里的具体细节"

def executable(case):
    """维度二 可执行性：三要素齐吗？步骤是动作吗？前置/预期具体吗？"""
    pre, steps, exp = case["precondition"].strip(), case["steps"].strip(), case["expected"].strip()
    if not steps or not exp:
        return 0, "缺步骤或预期"
    if not ACTION_RE.search(steps):
        return 0, "步骤里没有可执行动作"
    pre_ok = bool(PRECOND_RE.search(pre)) and len(norm(pre)) >= 6
    step_ok = bool(re.search(r"「[^」]+」|[A-Za-z/]+", steps)) or len(norm(steps)) >= 8
    exp_ok = bool(EXPECT_RE.search(exp))
    if pre_ok and exp_ok:
        return (5 if step_ok else 4), "三要素齐全、预期可判定"
    if pre_ok:
        return 3, "预期只有方向，判不了过/不过"
    if exp_ok:
        return 2, "前置条件缺关键项"
    return 1, "前置和预期都得猜"

def coverage(case, existing):
    """维度三 覆盖贡献：先查重；再看场景标签；再看新边界。"""
    if not existing:
        return 5, False, "该需求无既有用例"
    sims = [(e["case_id"], similarity(case, e)) for e in existing]
    top_id, top_sim = max(sims, key=lambda x: x[1])
    if top_sim > SIM_THRESHOLD:
        return 0, True, "查重命中：与 %s 相似度 %.2f" % (top_id, top_sim)
    covered = set()
    for e in existing:
        covered |= set(e.get("scenario_tags", []))
    new_tags = set(case.get("scenario_tags", [])) - covered
    if new_tags:
        return 5, False, "新场景：%s" % "、".join(sorted(new_tags))
    if BOUNDARY_RE.search(case_text(case)):
        return 3, False, "同场景但带新边界/异常"
    return 2, False, "同场景、无新边界/异常"

def verdict(scores, total, dedupe_hit):
    """scoring.md §4/§5：查重命中 → 一票否决 → 总分阈值 → 覆盖贡献封顶。"""
    if dedupe_hit:
        return "弃用"                      # 查重命中：不进总分
    if scores["validity"] == 0 or scores["executable"] == 0:
        return "弃用"                      # 一票否决
    if total >= 3.5:
        v = "可直接采用"
    elif total >= 2.0:
        v = "修改后采用"
    else:
        v = "弃用"
    if scores["coverage"] <= 2 and v == "可直接采用":
        v = "修改后采用"                   # 覆盖贡献 ≤2：封顶
    return v


def score_case(case, req, existing):
    v, rv = validity(case, req)
    e, re_ = executable(case)
    c, dedupe_hit, rc = coverage(case, existing)
    scores = {"validity": v, "executable": e, "coverage": c}
    total = None if dedupe_hit else round(sum(scores[k] * WEIGHTS[k] for k in WEIGHTS), 1)
    return {"case_id": case["case_id"], "req_id": case["req_id"], "scores": scores,
            "total": total, "verdict": verdict(scores, total, dedupe_hit),
            "dedupe_hit": dedupe_hit,
            "reasons": {"validity": rv, "executable": re_, "coverage": rc}}


def main():
    cases = json.loads((ROOT / "review" / "calibration-cases.json").read_text(encoding="utf-8"))
    reqs = load_requirements()
    done = []
    for c in cases:
        existing = [x for x in done if x["req_id"] == c["req_id"]]
        res = score_case(c, reqs[c["req_id"]], existing)
        print(res["case_id"], res["scores"], res["total"], res["verdict"])
        done.append(c)


if __name__ == "__main__":
    main()