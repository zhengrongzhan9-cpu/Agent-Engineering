# Day 05 — Feedback Mechanism & Controlled Experiments

**日期：2026-12-04 | Agent Engineering 47-Day Study Plan**

## 0. 今日课程与核心结论

DeepLearning.AI — Agentic AI，Module 2: Reflection Design Pattern。根据当前课程页面和官方课程顺序，今日两个视频推定为：

- Evaluating the impact of reflection（评估反思的效果，8 分钟）
- Using external feedback（使用外部反馈，4 分钟）

**核心问题：Reflection 增加了调用次数、延迟与成本，是否真正提高了回答质量？外部反馈能否进一步改善效果？**

来源说明：官方课程目录可核实上述标题，但课程视频原页未能读取完整字幕。以下课程要点参考公开学员笔记交叉整理；工程示例、公式和 Day 5 实验方案为学习延伸，不是视频逐字记录。

## 1. 两个视频的课程要点

### Video 1 — Evaluating the impact of reflection

- 对客观任务，可准备具有正确答案的测试集，计算直接生成与反思生成的正确率。
- 对主观任务，例如评价图表，应将质量拆为明确、可检查的标准；直接要求模型在两个图表中选出更好的一个，可能受到顺序偏差（position bias）影响。
- 使用 rubric（评分量规）将多个具体判断汇总为得分；改变反思提示词后重新评估，而非凭感觉选择方案。
- 公开学员笔记记录了课程中的 SQL 生成示例：直接生成正确率 87%，加入反思后 95%，增加 8 个百分点。这是特定示例，不代表所有任务都能提高 8 个百分点。

### Video 2 — Using external feedback

- 仅让模型反复审查自己，并不一定能够发现原有错误；外部信息能够为修订提供新的证据。
- 反馈来源可以是代码执行错误、规则匹配、事实检索、字数统计等。
- 课程笔记中列出的典型趋势是：仅优化直接生成的提示词可能逐渐遇到瓶颈；加入反思、再加入外部反馈，可能获得更高的质量上限。这是设计思路，不是普遍保证。

## 2. External Feedback — 外部反馈

**English:** External feedback provides information from outside the model's current output to guide verification and revision.

**中文：** 从模型之外获取实际信息，帮助模型发现问题并修正答案。

常见来源：

| 来源 | 能检查什么 |
| --- | --- |
| Python 程序 | 运算、格式、字数、单元测试 |
| SQL 执行器 | 语法错误、实际查询结果 |
| 检索系统 / 数据库 | 事实、日期、原始证据 |
| 人工审核 | 复杂业务要求、专业判断 |

**工程示例：** 新能源公司研究 Agent 写出某公司营收为 500 亿元。单纯要求模型反思，可能仍然重复这个数字；如果查询对应年度年报，发现实际数据不同，就可把年报中的数据、单位、页码传给模型修订。这里的 500 亿元仅为假设，不是真实公司数据。

外部反馈的价值来自可用的新证据，而不只是让模型多回答一次。外部工具也可能提供错误、过时或不完整的数据，因此仍需检查来源和适用范围。

## 3. Self-Reflection — 自我反思

**English:** Self-reflection asks an LLM to review its own draft, identify weaknesses, and revise the output.

**中文：** 让 LLM 审查自己的初稿，识别缺陷并进行修订。

```text
Question → Draft → Critique → Revise → Final Answer
```

- Draft：生成初稿。
- Critique：指出具体错误、遗漏以及改进方向。
- Revise：根据批评修订答案，同时保留原本正确的部分。

例如初稿漏掉研究公司的风险因素，Critique 发现遗漏，Revise 补上风险分析。

**局限：** 模型可能无法识别自己的事实错误，可能产生虚假的批评，甚至将正确内容改错。自我反思不等于事实核验，也不意味着模型参数发生训练更新。

| 对比 | Self-Reflection | External Feedback |
| --- | --- | --- |
| 反馈依据 | 模型对已有内容的审查 | 程序结果、外部数据、人工等 |
| 优势 | 容易实现，适合发现逻辑与表达问题 | 可引入新证据，验证客观约束 |
| 局限 | 可能重复原有错误 | 依赖反馈质量，存在额外开销 |

二者不是互斥关系，可以把外部反馈交给反思模型综合判断。

## 4. Validator — 验证器

**English:** A validator checks an output against explicit requirements and returns a validation result.

**中文：** 验证器根据预先设定的要求检查输出，并返回通过状态、错误或证据。

工程示例：检查公司研究报告是否具备必要字段。

```python
def validate_report(report):
    required = ["company", "revenue", "year", "sources"]
    missing = [key for key in required if key not in report]
    return {"passed": not missing, "missing_fields": missing}

report = {"company": "Example", "revenue": 500, "year": 2025}
print(validate_report(report))
# {'passed': False, 'missing_fields': ['sources']}
```

这个验证器只能判断字段是否存在，不能证明营收真实，也不能保证来源可靠。若需要核验事实，应增加独立的数据查询或人工核查。

**Validator 与 Evaluator 的区别（工程术语）：** Validator 通常判断是否满足约束；Evaluator 通常衡量质量、打分或比较系统。两者职责可重叠。验证器结果可作为外部反馈，驱动下一轮修订；最终评估则判断修订是否真的改善结果。

## 5. Iterative Refinement — 迭代改进

**English:** Iterative refinement repeatedly evaluates and revises an output until a stopping condition is met.

**中文：** 不断检查、修订输出，直到满足停止条件。

```text
Input → Draft → Validator / External Feedback
                     ↓
                   Critique
                     ↓
                   Revise
                     ↓
              Check stopping condition
                ├─ Pass → Final output
                └─ Fail → Next iteration
```

建议停止条件：达到验证要求、达到最大迭代轮数、质量不再改善、耗尽预算或时间。若没有通过检查却达到上限，应记录未解决的问题，而不是声称成功。

单轮 Draft + Critique + Revise 通常为 3 次 LLM 调用；如果每轮都有 Critique + Revise，且初稿只生成一次，r 轮反思就是 `1 + 2*r` 次调用（不含工具与额外评估）。

**注意：** 增加迭代轮数不保证质量单调上升。实践中可保存每版答案与反馈，避免丢失正确版本。

## 6. Baseline — 基准组

**English:** A baseline is a reference system used to measure the effect of a proposed improvement.

**中文：** 用作比较参照的系统，用于判断新方法是否真正有效。

Day 5 的基准组是普通 LLM 直接生成答案。实验组是 Day 4 的 Reflection Agent。

```text
A: Question → Direct generation → Answer
B: Question → Draft → Critique → Revise → Answer
```

可额外设计 C 组（Reflection + External Feedback），用来单独测量外部反馈的贡献，但今天原计划只要求 A/B 两组。

没有 Baseline，即使 Reflection 得分很高，也无法知道是否比直接生成更好。

## 7. Controlled Experiment — 对照实验

**English:** A controlled experiment compares systems while keeping relevant conditions consistent to isolate the effect of the tested change.

**中文：** 尽量保持其他条件一致，只改变需要研究的因素，从而判断该因素的影响。

### Day 5 实验设计（工程延伸）

| 变量 | 设置 |
| --- | --- |
| 自变量 Independent variable | 是否使用 Reflection |
| 因变量 Dependent variables | 质量得分、延迟、Token、API 成本 |
| 控制变量 Control variables | 模型版本、测试问题、初稿提示词、可用资料、采样设置、评分标准 |

- 直接复用 Day 3 的 10 条测试问题和 rubric；复用 Day 4 的 Reflection Agent。
- 两组使用一致的初稿条件；可以直接让 A 组使用 B 组的初稿，形成配对比较。A 组成本只计初稿，B 组计完整工作流。
- 保持外部信息的可用性一致，否则无法区分收益来自反思还是新证据。若专门测试外部反馈，另设 C 组。
- 保留原始输出、反思意见、最终输出与评分依据。可行时让评分者不知道答案来自哪组；主观评价可拆为明确的 yes/no 检查或沿用既有 rubric。
- 沿用 Day 3 的评分权重和 N/A 规则，不因实验结果而临时修改标准；工具未使用不必然等于工具使用错误。
- 10 道题只属于小规模探索实验；如需更可靠结论，应扩大测试集并考虑重复运行，报告波动。

### 评估方法

客观评价（Objective Evaluation）：已知正确答案、单元测试、执行结果等。主观评价（Subjective Evaluation）：依据 rubric 评估表达、完整性、易读性等；可使用人工或 LLM-as-a-Judge（以模型充当评审）。模型评分可能存在顺序、措辞或自我偏好，应使用明确标准，并抽查评分依据。

### 指标计算

设两组各有 n=10 道题，A_i、B_i 为同一题的综合得分：

- A 组平均分 = sum(A_i) / n
- B 组平均分 = sum(B_i) / n
- 平均质量增益 = sum(B_i - A_i) / n = B 组平均分 - A 组平均分
- 提升题数 = B_i > A_i 的数量；退步题数 = B_i < A_i 的数量；持平题数 = B_i == A_i 的数量
- 若以通过率衡量，准确率 = 正确题数 / 总题数 × 100%

例：A 平均 70/100，B 平均 82/100，绝对增益是 12 分（若解释为百分制百分比，则为 12 个百分点）；相对增益是 12/70 ≈ 17.14%。这仅是计算示例，并非今天的实测结果。

## 8. Cost–Quality Trade-off — 成本与质量权衡

**English:** A cost–quality trade-off balances output improvements against the time and resources required to obtain them.

**中文：** 不仅考虑回答质量是否提高，还要判断提高质量所消耗的额外时间和资源是否值得。

| 指标 | 计算方式 |
| --- | --- |
| Latency 延迟 | 任务结束时间 − 开始时间 |
| Token Usage | 每次模型调用输入、输出 Token 分别加总 |
| API Cost | 输入 Token × 对应单价 + 输出 Token × 对应单价，逐次调用求和 |
| Additional Cost | B 平均成本 − A 平均成本 |
| Quality Gain | B 平均分 − A 平均分 |

如果模型按每百万 Token 计费，先将对应 Token 数除以 1,000,000 再乘价格；如有缓存、工具费用或不同模型费率，也应分别计入。没有真实计量时标记为估算，不要把假设数据当实际成本。

以下仅为假设数据：

| 指标 | A: Baseline | B: Reflection |
| --- | ---: | ---: |
| 平均质量（满分100） | 70 | 82 |
| 平均延迟 | 2 s | 7 s |
| 每题平均成本 | $0.002 | $0.006 |

质量提高 12 分，但耗时变为 3.5 倍，成本变为 3 倍。额外支出 $0.004 是否值得，需要结合实际业务的错误代价、响应时间和预算决定；不能只看得分。

优化方向：简单任务直接生成，复杂任务选择性反思；优先使用便宜且可靠的程序验证；限制反思轮数；对高风险或未通过验证的结果进行进一步核查。

## 9. Day 5 实践产出与验收

建议保存以下文件（沿用已有目录，不覆盖现有代码）：

- `learning_notes/day05.md`：本笔记。
- `baseline.py`：直接生成基准组（也可集成到已有脚本）。
- `run_experiment.py`：批量运行 10 组 A/B 对照。
- `experiment_results.json`：原始回答、反馈、耗时、Token 等。
- `evaluation_results.csv`：逐题评分和差异。
- `experiment_report.md`：均值、成本、成功/失败案例及结论。

实验记录建议包含：question_id, baseline_answer, reflection_answer, baseline_score, reflection_score, baseline_latency, reflection_latency, input_tokens, output_tokens, cost, critique, evaluation_evidence。分组分别保存运行数据。

验收清单：

- [ ] 完成两组共 10 对回答的生成与记录
- [ ] 使用 Day 3 的统一 rubric 评分
- [ ] 汇总质量增益、耗时和成本
- [ ] 分析至少一个成功案例和一个失败/无收益案例（如未观察到，明确说明）
- [ ] 写出有数据支持的结论与局限
- [ ] 检查无真实 API Key 后提交 GitHub

## 10. 今日速记

- Reflection 负责检查和改进；External Feedback 提供新的证据；Validator 负责检查具体约束。
- Iteration 需要停止条件，不是无限次反思。
- Baseline + Controlled Experiment 用来识别改进是否有效。
- Evaluation 衡量效果；Cost–Quality Trade-off 决定是否值得部署。
- 判断 Agent 性能应基于实际评估，而非仅凭回答看起来更好。

## 参考资料

1. [DeepLearning.AI 官方课程目录](https://www.deeplearning.ai/courses/agentic-ai)
2. [Using external feedback — 课程页面](https://learn.deeplearning.ai/courses/agentic-ai/lesson/txqmf0/using-external-feedback)（完整视频字幕未能访问）
3. [公开学员课程笔记 — ChetnaAgarwal/Agentic-AI](https://github.com/ChetnaAgarwal/Agentic-AI)（用于交叉核对视频摘要，非官方逐字稿）
4. [公开学员课程笔记 — AI Horizon Network](https://www.aihorizonnetwork.com/blog/agentic-ai-course-notes)（用于交叉核对课程示例，非官方逐字稿）
