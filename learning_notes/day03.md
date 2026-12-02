# Day 03 — Agent Evaluation（智能体评估）

- 日期：2026-12-02
- 阶段：Agent 基础原理与设计模式
- 课程：[DeepLearning.AI — Agentic AI](https://www.deeplearning.ai/courses/agentic-ai/)
- 本日课程：Module 1 — Evaluating agentic AI (evals)
- 次日课程安排：Agentic design patterns；Reflection Design Pattern
- 学习目标：理解两类评估范围、评估方法、错误分析，以及如何设计可复用的测试集和评分规则。

> 本笔记整理自此前的课程讲解；当时课程内容依据公开英文转录稿梳理，而非直接观看视频。金融研究示例、工程指标及评分建议为学习计划的补充内容。

## 1. Agent Evaluation（智能体评估）

**English:** Evaluation (evals) is the process of measuring an agent's performance against defined criteria to guide improvement.

**中文：** 通过明确、可衡量的标准评估 Agent 的表现，并据此指导系统迭代。

Agent 的行为可能随输入、模型输出和工具返回而变化，不能只凭一次表现良好的结果判断系统可靠。评估应帮助我们发现问题、衡量改进、识别退步。

### 1.1 Iterative Development（迭代开发）

```mermaid
flowchart TD
    A[Build: 构建初始 Agent] --> B[Observe: 观察运行结果]
    B --> C[Identify Problems: 发现问题]
    C --> D[Build Evals: 建立评估]
    D --> E[Improve: 修改系统]
    E --> F[Re-evaluate: 重新评估]
    F --> B
```

- Build：先构建最小可运行系统。
- Observe：使用真实或代表性任务观察系统表现。
- Identify Problems：检查失败样本及中间结果。
- Build Evals：将问题转换成可以重复验证的标准和测试案例。
- Improve：针对性修改模型提示词、工具、组件或工作流。
- Re-evaluate：在固定测试集上重新评估，验证是否真的改进。

## 2. Evaluation Scope（评估范围）

评估范围回答的是 **What to evaluate?（评估什么？）**。

以 Financial Research Agent 为例，假设其工作流为：

```mermaid
flowchart TD
    U[User Query: 用户问题] --> P[Planning: 任务规划]
    P --> R[Retrieval: 信息检索]
    R --> X[Extraction: 数据提取]
    X --> A[Analysis: 财务分析]
    A --> W[Writing: 报告生成]
    W --> O[Final Report: 最终报告]
```

### 2.1 End-to-End Evaluation（端到端评估）

**English:** Evaluate the overall performance of an agentic workflow based on its final output.

**中文：** 根据最终输出评估整个 Agent 工作流的表现。

例如，给 Agent 一项公司研究任务，然后检查最终报告：

- 财务数字是否准确？
- 引用是否真实、可靠且足够完整？
- 是否完成用户的全部要求？
- 结论是否有证据支持？
- 整体运行时间和成本是否合理？

**核心问题：整个 Agent 做得好不好？**

优点：直接反映整体系统效果和用户体验。

局限：最终答案错误时，单靠端到端评估通常难以定位错误源头。

### 2.2 Component-Level Evaluation（组件级评估）

**English:** Evaluate the performance of an individual component within an agentic workflow.

**中文：** 单独评估工作流中某一组件或步骤的表现。

| Component | 中文 | Evaluation target（评估内容） |
|---|---|---|
| Planning | 任务规划 | 任务拆分是否合理、可执行 |
| Retrieval / Search | 信息检索 | 是否检索到正确公司的正确年度年报 |
| Extraction | 信息提取 | 是否准确提取数据、单位和时间范围 |
| Calculation | 数值计算 | 公式、输入参数和计算结果是否正确 |
| Report Generation | 报告生成 | 是否完整、准确地使用已有证据 |

**核心问题：某个步骤做得好不好？**

优点：有助于定位并针对性优化组件。

局限：所有组件分别通过测试，也不能保证组件之间的交互及最终输出一定正确。

### 2.3 两种评估方式的区别

| 对比维度 | End-to-End | Component-Level |
|---|---|---|
| 评估对象 | 整个系统 | 单独组件 |
| 评估范围 | 全局 | 局部 |
| 主要目的 | 验证整体表现 | 定位和优化问题 |
| 定位错误能力 | 相对较弱 | 相对较强 |
| 验证最终用户体验 | 可以 | 不一定 |

两者相互补充，不是互相替代。

## 3. Evaluation Methods（评估方法）

评估方法回答的是 **How to evaluate?（如何评估？）**。

### 3.1 Code-based Evaluation（基于代码的评估）

适用于具有明确判断规则的 Objective Criteria（客观标准）。

课程示例：通过程序检查客服 Agent 的回复中是否包含不应出现的竞争对手名称。

金融 Agent 示例：使用确定性代码检验增长率的计算结果是否落在允许误差范围内。

```python
expected = 20.0
actual = 20.01
passed = abs(actual - expected) <= 0.05
print(passed)  # True
```

此处数值以百分数表示，容许误差为 0.05 个百分点。数据仅为示例。

适用场景：数值比较、格式校验、必填字段检查、工具名称检查、参数检查等。应优先使用可靠的确定性规则，而非让 LLM 猜测客观事实。

### 3.2 LLM-as-a-Judge（大模型裁判）

使用 LLM 根据给定的评分标准评估输出，尤其适合难以用简单规则衡量的 Subjective Criteria（主观标准）。

```mermaid
flowchart TD
    A[Research Agent] --> B[Research Report]
    B --> C[Judge LLM]
    R[Rubric + Reference Evidence] --> C
    C --> D[Evaluation Result]
```

例如让 Judge LLM 判断：

- 论证逻辑是否清晰：PASS / FAIL
- 分析是否有证据支持：PASS / FAIL
- 风险分析是否完整：PASS / FAIL

课程提醒：LLM 直接给出 1–5 分的主观评分未必稳定。更适合先采用明确的二元判断、逐项标准，并要求给出证据。对于需要专业判断的内容，可进行人工抽查。

LLM-as-a-Judge 并不保证判断正确；它可能出现偏差或受输出措辞影响，应使用明确 rubric、参考证据与人工校验。

### 3.3 评估范围与评估方法是两个不同维度

| | Code-based | LLM-as-a-Judge |
|---|---|---|
| End-to-End | 检查最终报告的数字 | 检查报告的论证质量 |
| Component-Level | 检查计算组件的结果 | 检查规划组件的计划质量 |

以上四种组合都可以存在。人工评估也可作为参考或校验方法。

## 4. Error Analysis（错误分析）

**English:** Error analysis is the process of examining failures and intermediate outputs to identify their causes and opportunities for improvement.

**中文：** 检查失败样本与中间输出，定位错误原因并寻找改进方向。

假设真实营业收入为 4000 亿元，最终报告却输出 3000 亿元（虚构示例）：

| Component | 中间结果 | 判断 |
|---|---|---|
| Retrieval | 检索到正确年报 | 正确 |
| Extraction | 提取为 3000 亿元 | 错误源头 |
| Calculation | 基于错误数字计算 | 上游错误传播 |
| Writing | 引用错误数字 | 上游错误传播 |

应该优先修复 Extraction 组件，而不是盲目更换整个 Agent 的模型。修复后重新运行固定测试集，检查是否引入新的错误。

### 4.1 Trace（执行轨迹）

Trace 是 Agent 运行过程中记录的步骤、组件输入输出、工具调用及结果等可观察信息。

Trace 示例：组件名称、输入参数、工具输出、耗时、异常信息、最终结果。日志不应包含真实 API Key 等敏感信息。

| 概念 | 作用 |
|---|---|
| Evaluation | 发现并衡量问题 |
| Trace | 记录可观察的执行过程 |
| Error Analysis | 根据证据定位错误原因 |

## 5. Evaluation Dataset 与 Rubric

### 5.1 Evaluation Dataset（评估测试集）

用于重复评估的一组测试样本。每条样本通常包含测试输入、预期答案或完成条件、参考证据，以及评估方法或指标。

测试集应包含正常案例、边界情况和失败案例。测试集与 Agent 的业务功能不同：功能描述系统能够做什么，测试样本用于验证它能否正确完成具体任务。

### 5.2 Rubric（评分标准）

明确规定怎样算通过、怎样算失败或部分完成的规则。应避免只有“好”“一般”“差”等模糊描述。

评分标准可以由程序、人工或 LLM 裁判执行。针对 LLM 裁判，建议采用明确、可逐项判定的标准，而不是无依据的整体主观评分。

## 6. Financial Research Agent 的工程评估指标（补充）

| Metric | 中文 | 衡量内容 |
|---|---|---|
| Factual Accuracy | 事实准确性 | 信息、数据、时间和单位是否正确 |
| Task Completion Rate | 任务完成率 | 满足任务全部要求的比例 |
| Source Completeness | 来源完整性 | 是否保留足够且可追溯的证据 |
| Tool Selection | 工具选择 | 是否选用了适合的工具 |
| Tool Execution Accuracy | 工具执行准确性 | 参数和执行结果是否正确 |
| Latency | 运行延迟 | 完成任务所需时间 |
| Token Consumption | Token 消耗 | 使用的输入、输出 Token 数量 |
| API Cost | API 成本 | 一次或一组任务的调用成本 |

## 7. Trade-off（权衡）与对照实验

以下为虚构的 V1 / V2 对照实验数据，仅用于说明质量、耗时与成本的关系。

| 指标 | V1 | V2 |
|---|---:|---:|
| 事实准确率 | 70% | 90% |
| 任务完成率 | 60% | 90% |
| 来源完整率 | 50% | 80% |
| 工具使用正确率 | 80% | 90% |
| 运行时间 | 8 s | 12 s |
| Token 消耗 | 2000 | 3500 |

V2 的质量指标提高，但耗时和 Token 消耗也增加。Agent Engineering 不仅关注质量，也需要衡量改进是否值得额外的资源成本。

对照实验应尽量保持测试集、参考数据、评分标准和模型配置一致；记录不同版本的执行结果与失败案例。固定测试集的改进不等于对所有新任务都能泛化。

## 8. 知识点速记

| English | 中文与核心含义 |
|---|---|
| Evaluation | 衡量 Agent 表现 |
| End-to-End Eval | 评估整个系统 |
| Component-Level Eval | 评估单个步骤 |
| Code-based Eval | 使用代码进行确定性判断 |
| LLM-as-a-Judge | 使用 LLM 根据标准评估质量 |
| Objective Criteria | 客观判断标准 |
| Subjective Criteria | 需要主观或语义判断的标准 |
| Trace | 可观察的执行轨迹 |
| Error Analysis | 定位错误原因 |
| Dataset | 用于评估的一组测试样本 |
| Rubric | 明确的评分规则 |
| Trade-off | 质量、速度和成本之间的权衡 |

## 9. 自测题与答案

1. 检查最终研究报告是否准确属于哪种评估？
   - End-to-End Evaluation。
2. 单独检查搜索组件是否找到正确年报属于哪种评估？
   - Component-Level Evaluation。
3. 判断财务增长率是否计算正确优先用什么方法？
   - Code-based Evaluation，因为存在明确的数值标准。
4. 评价研究报告的论证逻辑是否充分适合什么方法？
   - LLM-as-a-Judge 或人工评估，依据清晰 rubric 判断。
5. 最终报告存在错误，检查中间输出定位原因叫什么？
   - Error Analysis。
6. 所有组件测试通过是否意味着整个 Agent 一定表现良好？
   - 否。组件交互与整体工作流仍可能出现问题，需要端到端评估。

## 10. 今日实践与后续衔接

- Day 3：建立 10 条测试样本、预期证据与评分标准；记录评估局限。
- Day 4：实现 Draft → Critique → Revise 的 Reflection Agent，保留中间结果。
- Day 5：使用同一测试集比较普通 LLM 与 Reflection Agent 的表现、延迟和成本。

本日测试集是初始版本，后续应根据真实失败案例扩充，并保留独立的测试样本检验泛化能力。
