#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把构建结果推到企业微信群机器人（webhook 从环境变量 WECOM_WEBHOOK 读）"""
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

WEBHOOK = os.environ.get("WECOM_WEBHOOK", "").strip()
if not WEBHOOK:
    print("WECOM_WEBHOOK 为空：跳过通知")
    sys.exit(0)

result = os.environ.get("BUILD_RESULT", "UNKNOWN")
job = os.environ.get("JOB_NAME", "?")
num = os.environ.get("BUILD_NUMBER", "?")
args = os.environ.get("PYTEST_ARGS", "").strip() or "（留空 = 全量 19 条）"
url = os.environ.get("BUILD_URL", "")

def junit_summary(path="week06/project1/reports/junit.xml"):
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return "（没有 junit.xml）"
    suite = root.find("testsuite") if root.tag == "testsuites" else root
    if suite is None:
        return "（junit.xml 为空）"
    return "%s 条用例，失败 %s 条" % (
        suite.attrib.get("tests", "?"),
        suite.attrib.get("failures", "?"),
    )

lines = [
    "【%s】%s #%s" % (result, job, num),
    "参数 PYTEST_ARGS：%s" % args,
    "构建链接：%s" % url,
    "测试报告：%s" % junit_summary(),
]
payload = {"msgtype": "text", "text": {"content": "\n".join(lines)}}
req = urllib.request.Request(
    WEBHOOK,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        body = resp.read().decode("utf-8", "replace")
        print("notify:", resp.status, body)
        if '"errcode":0' not in body.replace(" ", ""):
            sys.exit(1)
except Exception as e:  # noqa: BLE001
    print("notify failed:", repr(e))
    sys.exit(1)