"""Q01 两轮反思。默认逐步与聊天模型交互，--api 可自动调用模型。"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
EVALUATION = ROOT / "evaluation"
API_FIELDS = ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY")


def load_api_config(path):
    """从项目 .env 读取 API 配置，优先使用终端已有的值。"""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, separator, value = line.partition("=")
        name = name.strip()
        if separator and name in API_FIELDS:
            value = value.strip()
            if len(value) >= 2 and value[0] in ("'", '"') and value[-1] == value[0]:
                value = value[1:-1]
            os.environ.setdefault(name, value)


def ask_chat(prompt):
    print(prompt, flush=True)
    print("粘贴模型回复，最后另起一行输入 END。", flush=True)
    lines = []
    while True:
        line = input()
        if line == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def api_response(prompt):
    base = os.environ["LLM_BASE_URL"].rstrip("/")
    body = {"model": os.environ["LLM_MODEL"],
            "messages": [{"role": "user", "content": prompt}]}
    request = Request(
        base + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + os.environ["LLM_API_KEY"]},
    )
    with urlopen(request, timeout=90) as response:
        return json.load(response)


def ask_api(prompt):
    return api_response(prompt)["choices"][0]["message"]["content"].strip()


def make_context(question, evidence):
    return f"问题：{question}\n可用证据：\n{evidence}\n"


DRAFT = "根据材料用中文简洁回答问题。"


def run(ask):
    cases = json.loads((EVALUATION / "test_dataset.json").read_text(encoding="utf-8-sig"))
    question = next(case["question"] for case in cases if case["id"] == "Q01")
    evidence = (EVALUATION / "evidence" / "Q01.md").read_text(encoding="utf-8")
    context = make_context(question, evidence)
    folder = ROOT / "reflection_runs" / datetime.now().strftime("Q01_%Y%m%d_%H%M%S_%f")
    folder.mkdir(parents=True)
    print(f"本次记录：{folder}", flush=True)

    def step(name, instruction):
        prompt = context + "\n" + instruction
        (folder / f"{name}_prompt.txt").write_text(prompt, encoding="utf-8")
        answer = ask(prompt)
        if not answer:
            raise ValueError(f"{name} 回复为空")
        (folder / f"{name}.md").write_text(answer + "\n", encoding="utf-8")
        return answer

    print("终稿：", reflect(step))


def reflect(step):
    current = step("draft", DRAFT)
    for number in (1, 2):
        feedback = step(f"critique_{number}",
                        f"当前稿：\n{current}\n核对年份、合并口径、数字、单位和可追溯出处。"
                        "指出具体问题及修改建议。已满足的要求无需改动。")
        current = step(f"revision_{number}",
                       f"当前稿：\n{current}\n审阅意见：\n{feedback}\n"
                       "根据原始证据修订，保留已正确的信息。若无需修改可原样返回。仅输出答案。")
    return current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", action="store_true", help="使用兼容 Chat Completions 的服务")
    args = parser.parse_args()
    if args.api:
        config_path = ROOT.parent / ".env"
        load_api_config(config_path)
        missing = [key for key in API_FIELDS if not os.environ.get(key)]
        if missing:
            parser.error(f"请在 {config_path} 或终端环境中设置 {', '.join(missing)}")
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    run(ask_api if args.api else ask_chat)
