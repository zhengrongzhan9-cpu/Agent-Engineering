"""Day 5 单次生成，使用 Day 4 的初稿指令。"""
from reflection_q01 import DRAFT


def baseline(step):
    return step("draft", DRAFT)
