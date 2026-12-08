# Day 08 — Planning, ReAct & Agent Loop

> 学习计划日期：2026-12-07  
> 课程：DeepLearning.AI — Agentic AI  
> 本笔记整理自上一轮课程讲解及用户提供的课程截图，并补充项目实践知识。示例代码与模拟数据用于教学，并非官方课程逐字稿或真实商业数据。

## 1. 学习目标与课程

- [Planning workflows](https://learn.deeplearning.ai/courses/agentic-ai/lesson/jcl177/planning-workflows)：理解自主规划工作流。
- [Creating and executing LLM plans](https://learn.deeplearning.ai/courses/agentic-ai/lesson/wr78er/creating-and-executing-llm-plans)：理解计划的生成、表达与执行。
- [Planning with code execution](https://learn.deeplearning.ai/courses/agentic-ai/lesson/egr0a8/planning-with-code-execution)：理解如何用代码表达复杂计划。
- [Function calling（补充阅读）](https://developers.openai.com/api/docs/guides/function-calling)：理解工具调用及结果回传。

## 2. Planning（自主规划）

**Planning is the process of determining the steps needed to accomplish a task.**

规划是根据用户的目标，决定完成任务所需的步骤、工具、执行顺序和依赖关系。

| 设计模式 | 核心问题 |
| --- | --- |
| Reflection（反思） | 如何检查并改进已有输出？ |
| Tool Use（工具使用） | 如何调用外部能力？ |
| Planning（规划） | 应该执行哪些操作、以什么顺序执行？ |
| Multi-Agent（多智能体） | 如何让多个 Agent 协作？ |

### 2.1 Fixed Workflow 与 Planning Workflow

固定工作流由开发者预先指定步骤。例如：

```python
# 示意代码，函数需自行定义
get_revenue()
get_net_profit()
calculate_margin()
generate_report()
```

自主规划工作流则由 LLM 根据用户任务选择所需步骤。例如，用户只查询营收时不必计算利润率；要求比较盈利能力时才需要查询利润、营收并计算。

```mermaid
flowchart TD
    A[用户请求] --> B[LLM Planner]
    C[工具描述与任务约束] --> B
    B --> D[生成计划]
    D --> E[Executor 执行计划]
    E --> F[工具执行结果]
    F --> G[生成最终答案]
```

本质：将部分工作流程决策权从开发者转移给 LLM，而不是取消开发者对权限、工具、验证规则和终止条件的控制。

## 3. Customer Service Agent（客服 Agent）案例

### 3.1 用户需求

> Do you have any round sunglasses in stock that are under $100?

用户需要同时满足三个条件：圆形、有库存、价格严格低于 100 美元。LLM 不能凭空知道实时商品信息，必须通过工具获得数据。

### 3.2 System Prompt 与工具描述

课程截图中的系统提示词主要要求模型根据可用工具返回逐步计划：

```text
You have access to the following tools:
{description of tools}
Return a step-by-step plan to carry out the user's request.
```

| 工具 | 作用 |
| --- | --- |
| `get_item_descriptions` | 获取商品描述 |
| `check_inventory` | 检查库存 |
| `get_item_price` | 获取价格 |
| `check_past_transactions` | 查询历史交易 |
| `process_item_return` | 处理退货 |
| `process_item_sale` | 处理销售 |

工具描述告诉模型每个工具能做什么。工具参数的结构和限制可由 Tool Schema 定义。仅提供工具描述不会实际执行工具。

### 3.3 Planning Stage（规划阶段）

1. 使用 `get_item_descriptions` 找到圆形太阳镜。
2. 使用 `check_inventory` 找到有库存的候选商品。
3. 使用 `get_item_price` 筛选价格低于 100 美元的商品。

此时只是生成计划，尚未查询数据。LLM 不需要使用所有工具；销售、退货等工具与当前需求无关。

### 3.4 Execution Stage（执行阶段）

以下数据为教学模拟：

| ID | 商品 | 形状 | 库存 | 价格（美元） |
| --- | --- | --- | ---: | ---: |
| A | Classic | 圆形 | 10 | 80 |
| B | Luxury | 圆形 | 5 | 150 |
| C | Sport | 方形 | 8 | 60 |
| D | Vintage | 圆形 | 0 | 90 |
| E | Retro | 圆形 | 3 | 95 |

第一步按形状筛选，得到 `["A", "B", "D", "E"]`。

第二步将第一步的结果和当前任务一起传给模型或执行器，查询库存，得到 `["A", "B", "E"]`。

第三步查询这些商品的价格，筛选得到 `["A", "E"]`。

最终回答：Classic（80 美元）和 Retro（95 美元）。

```mermaid
flowchart TD
    A[Step 1 指令] --> B[LLM / Executor]
    B --> C[查询商品描述]
    C --> D[候选 A B D E]
    D --> E[Step 2 指令 + 上一步结果]
    E --> F[LLM / Executor]
    F --> G[检查库存]
    G --> H[候选 A B E]
    H --> I[Step 3 指令 + 上一步结果]
    I --> J[LLM / Executor]
    J --> K[查询并筛选价格]
    K --> L[候选 A E]
    L --> M[最终答案]
```

### 3.5 为什么执行步骤中还可能调用 LLM？

模型可以理解前一步输出、选择下一步工具、构造调用参数并解释结果。若参数映射和筛选规则均已明确，也可以让 Python 直接处理，不需要每一步重新请求 LLM。

中间结果必须由程序保存并传递；模型不会自动获得外部函数返回的数据。

## 4. Creating and Executing LLM Plans（创建与执行 LLM 计划）

### 4.1 Text Plan（文本计划）

```text
First, find round sunglasses.
Then, check their inventory.
Finally, check their prices.
```

自然语言方便人类阅读，但程序难以稳定提取步骤编号、函数名称、参数及依赖关系。

### 4.2 JSON Plan（结构化计划）

可以要求模型输出明确的结构。以下为教学设计，并非官方固定格式：

```json
[
  {
    "step": 1,
    "description": "Find round sunglasses",
    "tool": "get_item_descriptions",
    "arguments": {"shape": "round"}
  },
  {
    "step": 2,
    "description": "Check inventory and keep in-stock items",
    "tool": "check_inventory",
    "arguments": {"item_ids": "$step1.output"}
  },
  {
    "step": 3,
    "description": "Get prices and keep items under $100",
    "tool": "get_item_price",
    "arguments": {"item_ids": "$step2.output"}
  }
]
```

- `step`：步骤编号。
- `description`：任务描述。
- `tool`：工具名称。
- `arguments`：工具参数。
- `$step1.output`：自定义结果引用占位符，不是 JSON 原生语法，需要执行器解析。

注意：上面的计划是示意。若库存、价格工具仅返回原始数据而不执行筛选，执行器必须增加明确的筛选逻辑；仅仅读取 `description` 不会自动完成筛选。

```python
import json

# llm_output 为模型实际返回的 JSON 字符串
plan = json.loads(llm_output)

for step in plan:
    print(step["step"])
    print(step["tool"])
    print(step["arguments"])
```

`json.loads()` 将 JSON 字符串转换为 Python 对象（此处为包含字典的列表），但不负责执行工具。真实执行器还需解析结果引用、校验结构和参数、检查依赖、调用工具并保存结果。

### 4.3 Planner-Executor Architecture（规划器—执行器架构）

| 模块 | 职责 |
| --- | --- |
| Planner | 理解目标并生成计划 |
| Parser / Validator | 解析计划，验证格式、工具与参数 |
| Executor | 按计划执行工具，管理依赖和结果 |
| Answer Generator | 根据实际结果生成回答 |

规划器可能生成错误、缺失或不合理的步骤，因此执行器不能无条件信任计划。需要处理参数错误、工具失败和任务无法完成的情况。

## 5. Planning with Code Execution（代码式规划）

### 5.1 为什么需要 Code Plan？

假设用户询问哪一个月的热巧克力销量最高。若只提供 `filter_rows` 和 `sum_rows` 等简单工具，一种逐月实现需要 12 次筛选和 12 次求和，再比较结果。复杂任务可能需要很多调用，或者需要开发者不断增加新工具。

代码式规划让模型生成可以执行的程序，使用循环、条件、变量、函数及允许的库表达整个计划。

### 5.2 示例：销售数据分析

```python
import pandas as pd

df = pd.read_csv("sales.csv")
df["date"] = pd.to_datetime(df["date"])

hot_chocolate = df[df["product"] == "Hot Chocolate"]

monthly_sales = hot_chocolate.groupby(
    hot_chocolate["date"].dt.to_period("M")
)["quantity"].sum()

if monthly_sales.empty:
    print("No Hot Chocolate sales found")
else:
    print(monthly_sales.idxmax())
```

假设 `sales.csv` 存在，包含 `date`、`product`、`quantity` 字段，并具备有效日期和销量数据。这个例子按年月统计，避免不同年份的同一月份被混合。

| 语句 | 作用 |
| --- | --- |
| `read_csv()` | 读取 CSV 数据 |
| `to_datetime()` | 转换日期格式 |
| `df[...]` | 筛选指定商品 |
| `groupby()` | 按年月分组 |
| `sum()` | 计算每月销量 |
| `idxmax()` | 返回最大销量对应的年月 |

目前不要求熟练掌握 Pandas 语法，重点是理解代码本身可以表达可执行计划。

### 5.3 代码执行流程

```mermaid
flowchart TD
    A[User Request] --> B[LLM 生成代码]
    B --> C[受限的代码执行环境]
    C --> D[运行结果或错误]
    D --> E[LLM 解释结果或修正计划]
    E --> F[Final Answer]
```

LLM 生成代码，外部 Python 解释器执行代码，执行结果再回传模型。代码执行也可以作为一种工具提供给 Agent。

### 5.4 为什么代码式规划更灵活？

- `for`：表达重复操作。
- `if`：表达条件分支。
- 变量：保存中间结果。
- 函数：封装复用逻辑。
- `try/except`：处理异常。
- NumPy、Pandas 等允许的库：提供通用计算和数据处理能力。

更灵活不代表一定更准确或更安全。固定、简单且权限敏感的操作通常更适合专用工具。

### 5.5 Sandbox（沙盒）

生成代码可能含有错误、死循环、未授权文件访问或数据库修改操作。真实系统应限制网络、文件、权限、运行时间及资源使用，避免直接以完整权限执行模型生成的任意代码。

**`.venv` 不是 Sandbox。** `.venv` 主要隔离 Python 依赖和解释器环境，不限制代码访问本机文件。

### 5.6 三种计划形式比较

| 特征 | Text Plan | JSON Plan | Code Plan |
| --- | --- | --- | --- |
| 表达形式 | 自然语言 | 结构化数据 | 可执行代码 |
| 解析 | 不易稳定解析 | 易于程序解析和验证 | 由解释器执行 |
| 控制流 | 需要额外理解 | 需要执行器支持 | 原生支持循环、条件 |
| 灵活性 | 表达灵活 | 取决于执行器设计 | 高 |
| 安全性 | 取决于执行权限 | 可结合工具白名单和校验 | 需要严格隔离 |

## 6. ReAct（Reasoning + Acting）

ReAct 强调交替进行推理、行动和观察，使下一步决策可以根据真实的执行结果调整。

- Reasoning：根据目标和当前信息决定下一步操作。
- Action：请求并执行工具。
- Observation：获取工具返回的真实结果。
- Repeat：根据观察结果决定继续、调整还是结束。

例如，第一步发现没有任何圆形太阳镜时，就不必继续查询库存和价格。

Planning 强调制定计划，ReAct 强调根据观察结果持续决策。预先规划和动态调整可以结合，不是互斥关系。

## 7. Agent Loop（Agent 执行循环）

Agent Loop 是负责多轮模型调用、工具执行、结果回传和终止判断的程序机制。

```mermaid
flowchart TD
    U[用户任务] --> L[调用 LLM]
    L --> Q{是否需要工具?}
    Q -->|否| A[返回最终答案]
    Q -->|是| V[校验工具名与参数]
    V --> T[执行工具]
    T --> O[记录工具结果]
    O --> M[追加调用消息与工具结果]
    M --> S{达到最大轮数?}
    S -->|否| L
    S -->|是| X[终止并报告未完成状态]
```

### 7.1 Message History（消息历史）

程序应保留用户任务、模型发出的工具调用及对应的工具结果。通常工具调用有唯一 ID，用来关联工具结果；具体字段取决于模型 API。

例如：用户问题 → assistant 工具调用 → tool 返回结果 → assistant 下一次工具调用 → tool 返回结果 → assistant 最终答案。

### 7.2 Termination Condition（终止条件）与 Max Steps（最大轮数）

- 正常结束：模型不再请求工具并返回最终回答；程序应根据任务要求判断结果是否完整。
- 达到最大轮数：强制停止，明确说明任务未正常完成。
- 工具或模型失败：返回可理解的错误，必要时进行有限重试。

最大轮数限制模型决策循环次数；如果每轮允许多次工具调用，实际调用次数可能更多，应视需要另设工具调用上限。

### 7.3 核心伪代码

```python
# 教学伪代码：不是可直接运行的 SDK 实现
messages = initialize_messages(user_request)

for step in range(max_steps):
    response = call_llm(messages, tools=TOOLS)
    append_assistant_message(messages, response)

    if not response.tool_calls:
        return response.content

    for tool_call in response.tool_calls:
        result = execute_tool(
            tool_call.name,
            tool_call.arguments
        )
        append_tool_result(messages, tool_call.id, result)

return "Stopped: maximum number of steps reached"
```

`call_llm()`、`initialize_messages()` 等均为示意接口，需要按照实际 API 实现。必须同时追加模型的工具调用消息与对应工具结果；不能仅追加孤立的工具结果。现有 `execute_tool()` 的参数形式应以项目代码为准。

### 7.4 概念区分

| 概念 | 本质 |
| --- | --- |
| Planning | 决定整体任务步骤的策略 |
| ReAct | 根据观察不断决定行动的策略 |
| Agent Loop | 支持多轮决策与执行的程序结构 |
| Tool Calling | 模型请求外部工具、程序执行并回传结果的机制 |
| Code Execution | 通过解释器运行代码的外部能力 |

## 8. 项目实践：Agent Loop V1

项目目录：`E:\agent`。以下为基于此前已知项目结构的建议，不代表已读取或验证当前本地文件。

```text
E:\agent\
  tools.py                 # 已有：工具函数
  tool_schemas.py          # 已有：工具描述和参数结构
  tool_calling.py          # 已有：验证及执行工具
  agent_loop.py            # 今日新增：多轮调度
  agent_loop_trace.json    # 今日新增：真实运行记录
  learning_notes\
    day08.md               # 今日笔记与执行时序图
```

### 8.1 任务要求

1. 检查并复用现有 `calculator`、`company_lookup`、`TOOLS`、`execute_tool()`，不重复创建同名模块。
2. 确认公司查询工具是否能返回完成财报任务所需的数据，以及计算器支持的参数格式；若不支持，先明确最小修改范围或改用兼容的测试问题。
3. 在 `agent_loop.py` 实现模型调用、工具调用判断、工具执行、消息回传、最大轮数及终止处理。
4. 记录每轮的工具名称、参数、结果及状态，运行后写入 `agent_loop_trace.json`。不记录 API 密钥，不要求保存模型的私有推理过程。
5. 先使用现有模型接口；如果尚未接入真实 LLM，可先用 mock 测试循环逻辑，但应明确标注，不能把 mock 结果当作真实模型自主选择的证据。

### 8.2 主测试：财报分析 Agent

用户任务：查询苹果公司的营业收入和净利润，并计算净利润率。

假设工具返回营业收入 4000 亿、净利润 1000 亿（纯模拟数据，单位一致）：

```text
净利润率 = 净利润 / 营业收入 × 100% = 25%
```

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent Loop
    participant L as LLM
    participant T as Tool Executor
    U->>A: 查询营收、净利润及利润率
    A->>L: 用户任务 + 工具描述
    L->>A: company_lookup 工具调用
    A->>T: 校验并执行查询
    T-->>A: 模拟营收4000、净利润1000
    A->>L: 调用历史 + 查询结果
    L->>A: calculator 工具调用
    A->>T: 执行计算 1000/4000*100
    T-->>A: 25
    A->>L: 调用历史 + 计算结果
    L-->>A: 最终回答
    A-->>U: 净利润率25%（模拟）
```

### 8.3 验收测试

| 测试 | 预期行为 |
| --- | --- |
| 财报利润率 | 至少完成一次查询及依赖查询结果的计算，给出正确答案 |
| 简单计算 | 仅需计算器，不必查询公司 |
| 无需工具的常识任务 | 不强制调用工具，直接返回回答 |
| 不存在的公司或工具失败 | 明确报告缺失或错误，不编造数据 |
| 最大轮数测试 | 到达上限后退出，不无限循环 |

以上为建议的测试要求，不是已运行的结果。根据实际工具的数据和参数调整测试输入。

### 8.4 Trace 文件的建议格式

```json
{
  "task": "Calculate the net profit margin",
  "mode": "mock_example",
  "status": "completed",
  "steps": [
    {
      "round": 1,
      "tool": "company_lookup",
      "arguments": {"company": "Apple"},
      "result": {"revenue": 4000, "net_profit": 1000}
    },
    {
      "round": 2,
      "tool": "calculator",
      "arguments": {"expression": "1000 / 4000 * 100"},
      "result": 25
    }
  ],
  "final_answer": "The simulated net profit margin is 25%."
}
```

此 JSON 仅用于说明结构，参数名可能与现有工具不一致。实际文件必须由程序运行生成，不能直接复制示例冒充运行记录。

### 8.5 今日完成标准

- [x] 完成理论学习并整理本笔记（基于已汇报的视频学习进度）。
- [ ] 复用并核对已有工具调用模块。
- [ ] 完成 `agent_loop.py`，支持多轮工具调用与结果回传。
- [ ] 通过正常、无需工具、错误、最大轮数等测试。
- [ ] 生成真实执行记录 `agent_loop_trace.json`。
- [ ] 将代码、执行记录和笔记提交 GitHub；不提交 `.env`、API Key 或虚拟环境。

## 9. 自测

1. Tool Use 和 Planning 有什么区别？
2. LLM 生成计划是否表示工具已执行？
3. 为什么结构化计划方便程序执行？
4. 如何将前一步结果传给下一步？
5. 为什么 Code Plan 可以表达更复杂的流程？
6. 谁真正执行模型生成的 Python 代码？
7. 为什么 `.venv` 不是安全沙盒？
8. ReAct 和 Agent Loop 有什么区别？
9. 为什么需要最大轮数限制？

参考答案：

1. Tool Use 解决如何调用工具，Planning 解决调用哪些工具及其顺序。
2. 否，规划和执行是不同阶段。
3. 明确的结构便于提取、验证步骤及参数，但仍需要执行器实现实际语义。
4. 程序保存调用及结果，将其作为参数或消息上下文回传。
5. 代码原生支持循环、条件、变量和函数等结构。
6. 外部 Python 解释器或代码执行工具。
7. `.venv` 只隔离依赖，不负责限制系统资源访问。
8. ReAct 是决策策略，Agent Loop 是多轮执行机制。
9. 防止无限循环、失控调用以及成本持续增长。

## 10. 核心总结

LLM 负责决策，工具负责执行，Agent Loop 负责协调多轮交互；Planning 使系统可以根据任务动态制定执行流程，而 ReAct 使系统根据实际观察结果持续调整行动。代码执行提高了表达复杂操作的能力，但需要安全隔离与验证。
