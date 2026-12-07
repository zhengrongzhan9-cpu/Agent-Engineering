# Day 06 — Tool Use & Function Calling

- 日期：2026-12-05
- 课程：DeepLearning.AI Agentic AI / Module 3 — Tool Use / Tool Syntax
- 目标：理解普通 Python 函数如何成为 LLM 可调用的工具，理解自动与手动工具调用的全过程。
- 依据：用户提供的两张课程代码截图、第三张必掌握知识点清单。本文的完整示例、标准 Schema、错误处理与实践建议是补充教学，不是截图原文。

## 1. 总体概念

普通 LLM 根据输入和已有知识生成文本；Tool-using Agent 可以请求外部程序执行计算、读取数据库或查询当前时间。LLM 负责判断、选择工具、生成参数和解释结果；Python 程序负责校验、执行、返回结果。提供工具不等于必须调用工具，也不意味着模型拥有任意运行电脑程序的权限。

```text
用户问题
  ↓
应用程序发送 messages + 工具说明给 LLM
  ↓
LLM 返回普通回答，或者工具调用请求（名称 + 参数 + ID）
  ↓（需要工具时）
应用程序校验名称、参数及权限 → 执行 Python 函数
  ↓
应用程序把工具结果和原请求关联，发送回 LLM
  ↓
LLM 继续请求工具，或生成最终回答
```

## 2. 第一张截图：Defining tools syntax（定义工具的语法）

### 2.1 左侧：普通 Python 函数

```python
from datetime import datetime

def get_current_time():
    """Returns the current time as a string"""
    return datetime.now().strftime("%H:%M:%S")
```

- `from datetime import datetime`：从 Python 标准库的 `datetime` 模块导入同名的 `datetime` 类，不需要额外安装。若使用 `import datetime`，调用时需写 `datetime.datetime.now()`。
- `def get_current_time():`：定义名为 `get_current_time` 的函数，空括号表示不接受参数；冒号和缩进划定函数体。定义时并没有执行函数体。
- `"""Returns the current time as a string"""`：Docstring（文档字符串），含义是以字符串形式返回当前时间。它是函数对象的文档信息，可用 `get_current_time.__doc__` 读取；普通 `#` 注释通常不会成为可这样读取的函数文档。AISuite 可以从签名、类型注解与 Docstring 提取工具信息。
- `datetime.now()`：取得程序运行环境的本地日期时间，返回 `datetime` 对象，不是字符串；无时区参数时默认返回不带时区信息的本地时间对象。云端执行时，可能不是用户所在地时间。
- `.strftime("%H:%M:%S")`：格式化该对象，返回字符串。`%H` 小时（24 小时制），`%M` 分钟，`%S` 秒；`%Y` 年，`%m` 月，`%d` 日。注意 `%M` 分钟与 `%m` 月份大小写不同。
- `return`：结束函数，并把结果返回给调用者；`print` 只是显示值，并不等于返回值。

拆成三行便于理解：

```python
now = datetime.now()
formatted_time = now.strftime("%H:%M:%S")
return formatted_time  # 这三行需写在函数体内
```

在函数外直接测试：

```python
result = get_current_time()
print(result)  # 例如 10:25:36，实际值随运行时间变化
print(type(result))  # <class 'str'>
print(get_current_time.__doc__)
```

### 2.2 右侧：AISuite 调用 LLM

截图原始结构：

```python
import aisuite as ai
client = ai.Client()

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages,
    tools=[get_current_time],
    max_turns=5
)
```

逐项解释：

| 代码 | 作用 |
|---|---|
| `import aisuite as ai` | 导入第三方库 AISuite，并给它取别名 `ai`。不是导入 AI 模型本身。 |
| `client = ai.Client()` | 创建一个客户端对象，用来与模型提供商通信。不是创建或训练 GPT。 |
| `client.chat.completions.create(...)` | 通过客户端的聊天补全接口发出请求，返回响应对象。可理解为 `client` → `chat` → `completions` → 调用 `create` 方法。 |
| `model="openai:gpt-4o"` | 指定提供商 OpenAI 与模型名称 GPT-4o；冒号是 AISuite 的命名约定，不是 Python 特殊语法。实际可用模型取决于 API 账户与提供商。 |
| `messages=messages` | 左边是接口的关键字参数，右边是之前定义的 Python 变量，内容通常是消息字典组成的列表。 |
| `tools=[get_current_time]` | 把可调用函数对象放进列表，交给 AISuite 作为允许使用的工具。 |
| `max_turns=5` | 设定自动多轮工具调用流程的迭代上限。不是必须调用五次函数，也不是用户聊天次数；一次模型响应可能包含多个工具请求。 |
| `response = ...` | 把 API 返回的响应对象赋给变量，之后可读取最终文本。 |

**关键：函数名与函数调用的区别。**

```python
f = get_current_time   # 保存函数对象，不立即执行
result = f()           # 此时才执行并返回字符串

print(callable(f))       # True
print(callable(result))  # False
```

- `tools=[get_current_time]` 正确：框架之后可以调用它。
- `tools=[get_current_time()]` 错误：提前执行函数，列表里变成了时间字符串，不再是函数对象。
- Python 函数也是对象，可以存入变量、列表或字典，也可作为参数传给其他函数。

### 2.3 补齐截图省略的 messages 和输出

```python
messages = [
    {"role": "system", "content": "Use the time tool when asked for the current time."},
    {"role": "user", "content": "What time is it now?"}
]
```

外层 `[]` 是列表，内层 `{}` 是字典；`role` 表明消息的来源，`content` 是文本。`system` 是应用设置的指导，`user` 是用户输入，`assistant` 是模型响应；工具结果在 Chat Completions 接口中可使用 `tool` 角色。

在调用后可读取最终文本：

```python
print(response.choices[0].message.content)
```

`choices` 是候选结果列表，`[0]` 取第一个候选，`.message` 取消息对象，`.content` 取文本。中间的模型工具请求可能没有最终文本，但自动循环正常结束时通常得到最终答复；需处理异常或未完成的情况。

### 2.4 自动模式实际发生了什么

AISuite 读取函数签名和文档，构建工具定义；向模型发送消息和工具定义；模型返回工具请求；AISuite 在运行程序的环境执行对应函数，把结果放回消息历史，再请求模型。循环到模型给出最终回答或达到轮次限制。模型不是直接执行本机函数，也不需要收到完整 Python 源代码。框架仍需要配置有效的 API 凭据，实际请求可能产生费用。

## 3. 第二张截图：Behind the scenes (functions with parameters)

### 3.1 课程原始函数

```python
from datetime import datetime
from zoneinfo import ZoneInfo

def get_current_time(timezone):
    """Returns current time for the given time zone"""
    timezone = ZoneInfo(timezone)
    return datetime.now(timezone).strftime("%H:%M:%S")
```

与上一版相比，这次需要参数 `timezone`，用于指定目标时区，而不是只读取本机时区。

- `from zoneinfo import ZoneInfo`：从 Python 标准库 `zoneinfo` 导入 `ZoneInfo` 类，它支持 IANA 时区数据库中的时区规则。
- `def get_current_time(timezone):`：定义一个必传参数。调用时传入字符串，例如 `get_current_time("Asia/Kuala_Lumpur")`。定义参数并不自动限制类型，错误输入仍需检查。
- `timezone = ZoneInfo(timezone)`：先读取右边旧变量里的字符串，创建时区对象，再将新对象赋给同名变量。这里不是改变原字符串，而是让局部变量指向新对象。更清楚的写法是 `tz = ZoneInfo(timezone)`。
- `datetime.now(timezone)`：取得同一个当前时刻在指定时区的当地日期时间；不会修改电脑系统时区。时区数据库会处理当地规则，包括适用时的夏令时。
- `.strftime(...)`：再格式化为字符串并返回。

常见 IANA 时区名称：`Asia/Kuala_Lumpur`（马来西亚）、`Asia/Shanghai`（中国）、`America/New_York`（纽约）、`Pacific/Auckland`（奥克兰）、`UTC`。

```python
print(get_current_time("Asia/Kuala_Lumpur"))
print(get_current_time("America/New_York"))
```

Windows 上如果找不到 IANA 时区数据，在项目虚拟环境安装 `tzdata`：`python -m pip install tzdata`。不存在的时区名称可能引发 `ZoneInfoNotFoundError`，应处理而非编造时间。

### 3.2 改进版：类型注解、参数说明与校验

```python
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

def get_current_time(timezone: str) -> str:
    """Return the current local time for a specified IANA time zone.

    Args:
        timezone: IANA time zone name, e.g. Asia/Kuala_Lumpur.
    """
    if not isinstance(timezone, str) or not timezone.strip():
        raise ValueError("timezone must be a non-empty string")
    try:
        tz = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("Invalid or unavailable IANA time zone") from exc
    return datetime.now(tz).strftime("%H:%M:%S")
```

`timezone: str` 表示期望输入字符串，`-> str` 表示期望返回字符串；它们是类型注解，并不自动在运行时阻止错误类型。`isinstance` 检查类型，`strip` 去掉首尾空白用于判断是否为空。`raise` 主动报告错误；`try/except` 捕获可预见的异常。上层执行器可以将错误转为结构化工具结果。

### 3.3 JSON Schema（JSON 参数规范）

课件右侧用不同颜色标出函数名、功能描述和参数描述。它说明 AISuite 会将函数信息转换成模型能够理解的结构。截图里的参数区是简化教学展示，不宜直接作为完整 OpenAI Chat Completions 工具定义复制。

下面是补全后的标准 Chat Completions 风格示例（Python 列表与字典，可序列化为 JSON）：

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns current time for the given time zone",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA time zone, e.g. Asia/Kuala_Lumpur"
                    }
                },
                "required": ["timezone"],
                "additionalProperties": False
            }
        }
    }
]
```

| 字段 | 意义 |
|---|---|
| 外层列表 | 可以提供多个工具 |
| `type: function` | 这是函数工具 |
| `function` | 包含函数元数据的字典 |
| `name` | 可被请求调用的名称 |
| `description` | 什么时候使用这个工具、能完成什么 |
| `parameters` | 输入参数的 JSON Schema |
| `type: object` | 参数整体是一个 JSON 对象（Python 中对应字典） |
| `properties` | 定义允许的参数及各自规则 |
| `timezone` | 参数的名字，与实际 Python 函数参数对应 |
| `type: string` | timezone 应为字符串 |
| `required` | 调用必须包含 timezone |
| `additionalProperties: False` | 不允许未声明的额外字段（JSON 文本里是小写 false） |

JSON 是跨语言的数据文本格式，JSON Schema 是描述和验证 JSON 数据结构的规则。例：`{"timezone": "Asia/Kuala_Lumpur"}` 是实际参数数据；Schema 是规定该数据如何构成的规则。两者不是同一个东西。Schema 只描述如何调用，不是函数实现，也不能单独执行函数。

Python 中可通过 `json.dumps()` 把字典转换为 JSON 字符串，通过 `json.loads()` 把 JSON 字符串转换为 Python 对象：

```python
import json
raw = '{"timezone": "Asia/Kuala_Lumpur"}'
args = json.loads(raw)
print(type(args))  # dict
print(args["timezone"])
print(get_current_time(**args))
```

`**args` 将字典拆成关键字参数，等价于 `get_current_time(timezone="Asia/Kuala_Lumpur")`。它并非把整个字典传给 timezone。

常用 Schema 类型：`string` 字符串、`integer` 整数、`number` 数值、`boolean` 布尔、`array` 数组、`object` 对象、`null` 空值；`enum` 可限制候选值，例如 `"enum": ["add", "subtract", "multiply", "divide"]`。

## 4. 八个必掌握知识点

### 4.1 Tool Use（工具使用）

**English:** Tool use enables an LLM-based system to access external data or perform operations through provided tools.

中文：通过外部工具扩展 LLM 的能力。例如查询时钟、数据库、计算器、搜索服务。LLM 适合语言理解、选择与解释；工具适合确定性计算、真实数据获取或实际操作。不是所有问题都需要工具。

### 4.2 Function Calling（函数调用）

**English:** Function calling allows a model to request a specific function with structured arguments.

中文：模型生成结构化调用请求，程序负责真正调用函数。以查询马来西亚时间为例，模型可能返回（示意 Chat Completions 工具请求）：

```json
{"id":"call_1","type":"function","function":{"name":"get_current_time","arguments":"{\"timezone\":\"Asia/Kuala_Lumpur\"}"}}
```

`arguments` 在这个接口中通常是 JSON 编码的字符串，需 `json.loads` 后使用。`id` 将这次请求与之后的工具结果配对。请求并不是 Python 函数运行结果。

### 4.3 Tool Definition（工具定义）

**English:** A tool definition describes a tool's name, purpose and input requirements.

中文：向模型说明工具名称、用途、参数类型等信息，类似菜单。真实实现是厨房，菜单不是厨房。自动模式由框架读取函数定义生成说明；手动模式由开发者提供工具 Schema。

### 4.4 JSON Schema（JSON 参数规范）

**English:** JSON Schema specifies the structure and constraints of JSON data.

中文：规定参数有哪些、是什么类型、是否必须、允许哪些值。它帮助模型产生结构化参数，也支持应用层进行验证。它不会保证所有业务逻辑合法或结果真实。例如 `timezone` 是字符串并不代表时区真实存在。

### 4.5 Tool Selection（工具选择）

**English:** The model selects an appropriate tool, or decides to answer without one, according to the task and available tool descriptions.

中文：模型根据用户意图及工具描述判断是否调用、调用哪个工具、填什么参数。比如“现在纽约几点”选时间工具；“123×456”可选计算器；“什么是 Agent”可以直接回答。选择可能错误，应通过测试和清晰的描述改善。

### 4.6 Tool Execution（工具执行）

**English:** The host application validates the request and executes the selected tool.

中文：应用根据工具名称查找注册好的函数，解析并校验参数，然后运行。示例：

```python
registry = {"get_current_time": get_current_time}
name = "get_current_time"
args = {"timezone": "Asia/Kuala_Lumpur"}
if name not in registry:
    raise ValueError("Unknown tool")
result = registry[name](**args)
```

`registry[name]` 取得函数对象，`(**args)` 调用该函数。不要把 LLM 输出直接交给 `eval` 或 `exec`；只允许注册过的工具。

### 4.7 Tool Output（工具输出）

**English:** Tool output is the execution result sent back to the model for subsequent reasoning or response generation.

中文：工具执行结果还需要传回模型。比如 Python 得到 `10:25:36`，应用以 Chat Completions 格式追加工具消息：

```python
{"role": "tool", "tool_call_id": "call_1", "content": "10:25:36"}
```

这是假设工具请求 ID 为 call_1 的示例。历史中必须先保留包含该请求的 assistant 消息，然后附加匹配 ID 的 tool 消息，再请求模型。模型可以据此回答“马来西亚当地时间是 10:25:36”。时间仅为示例。

### 4.8 Argument Validation（参数校验）

**English:** Argument validation checks that tool inputs comply with structural, semantic and security requirements before execution.

中文：校验工具名称是否注册、JSON 是否合法、参数是否齐全、类型是否正确、值是否有意义、操作是否获得授权。应先验证再执行，错误以可理解结果返回。

| 输入 | 结果 |
|---|---|
| `{"timezone":"Asia/Kuala_Lumpur"}` | 正常调用（时区数据可用时） |
| `{}` | 缺少必填参数 |
| `{"timezone":123}` | 类型错误 |
| `{"timezone":"Mars/Olympus"}` | 字符串类型正确，但时区不存在 |
| `{"timezone":"UTC","extra":1}` | 未声明参数，应拒绝 |

Schema 有助于约束结构，但不能代替应用程序的校验。对发邮件、删除文件、支付等有副作用的工具还应进行权限、用户确认、日志与安全限制。外部工具返回的文本也属于不可信数据。

## 5. 自动工具调用和手动工具调用

| 对比 | AISuite 自动 | 手动 Chat Completions |
|---|---|---|
| 工具定义 | 传入函数对象，由框架构建说明 | 开发者提供 Schema |
| 执行循环 | `max_turns` 启用自动处理 | 自己处理 tool_calls 并再次请求 |
| 校验、权限、日志 | 需要结合框架能力和函数自身规则 | 可直接控制每一步 |
| 学习意义 | 快速理解工具型 Agent | 理解底层协议和执行机制 |

手动调用的核心流程（示意伪代码，不是完整 API 脚本）：

```python
# 1. 请求模型，提供 messages 与 tools（Schema）
# 2. 取得 assistant 消息，将其加入 messages
# 3. 对 message.tool_calls 中的每个请求：
#    - 取 call.function.name 和 call.function.arguments
#    - json.loads、检查工具名及参数
#    - 执行 registry[name](**args)
#    - 把结果序列化为字符串，以 role=tool 和 call.id 追加消息
# 4. 再次请求模型，直到最终回答或达到上限
```

OpenAI Chat Completions 与 Responses API 的工具结构/结果消息格式不同。本文以截图的 Chat Completions 风格为主，不要混用两者字段。

## 6. 完整 AISuite 学习示例

在现有 `E:\agent` 虚拟环境中安装依赖（如已安装则不必重复）：

```powershell
python -m pip install "aisuite[openai]" tzdata
```

`python -m pip` 确保使用当前 Python 解释器对应的包管理器；AISuite 是第三方库，tzdata 提供时区数据库。在配置 API 凭据前，不要将密钥写进代码或提交 GitHub；如果项目使用 `.env`，需由应用显式加载（如 python-dotenv 的 load_dotenv），或提前把密钥配置为环境变量。已有其他供应商 API 时，可根据其 AISuite 兼容性调整 model 和凭据，无需为了本例额外付费开通新账户。

```python
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import aisuite as ai


def get_current_time(timezone: str) -> str:
    """Return the current local time in an IANA time zone.

    Args:
        timezone: IANA time zone name, e.g. Asia/Kuala_Lumpur.
    """
    if not isinstance(timezone, str) or not timezone.strip():
        return "Error: timezone must be a non-empty string."
    try:
        tz = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        return "Error: invalid or unavailable time zone."
    return datetime.now(tz).strftime("%H:%M:%S")


if __name__ == "__main__":
    client = ai.Client()
    messages = [
        {"role": "system", "content": "Use the time tool for current-time questions. Do not invent time or hide tool errors."},
        {"role": "user", "content": "What time is it in Kuala Lumpur now?"}
    ]
    response = client.chat.completions.create(
        model="openai:gpt-4o",
        messages=messages,
        tools=[get_current_time],
        max_turns=5
    )
    print(response.choices[0].message.content)
```

`if __name__ == "__main__":` 使脚本被直接运行时才执行 API 调用，被其他模块 import 时只定义函数等内容，不会自动发起 API 请求。以上为教学示例，未实际请求 API；需安装兼容版本、配置凭据且模型支持工具调用。

## 7. 今天的实践与验收

按 Day06 任务规划，进一步编写 calculator（四则运算）和 company_lookup（本地模拟公司信息），将工具实现、Schema、调用流程、测试及结果分开组织。

- `tools.py`：真实 Python 函数；处理除零、公司未找到等问题。
- `tool_schemas.py`：参数结构；自动模式可先理解生成方式，手动模式自行定义。
- `tool_agent.py`：与 LLM 交互、执行、反馈和终止。
- `test_tools.py`：至少验证正常、错误、无工具需求三类情况。
- `tool_test_results.json`：记录问题、预期工具、实际工具、参数、结果和是否通过；未运行的测试不要伪造结果。
- `learning_notes/day06.md`：本文件。

测试问题：123 × 456（计算器，结果 56088）；100 ÷ 0（错误处理）；查询 NVIDIA（本地公司数据）；不存在的公司（明确未找到）；什么是人工智能（通常直接回答）。

## 8. 自测题（附答案）

1. 为什么 tools 中使用 `get_current_time` 而不是 `get_current_time()`？答：前者是函数对象，后者是执行后的返回值。
2. LLM 会在自己的模型服务器执行我的 Python 函数吗？答：通常不会；应用或框架在其运行环境执行，模型生成调用请求。
3. Docstring 有什么用途？答：描述函数用途和参数，框架可提取为工具说明。
4. `timezone = ZoneInfo(timezone)` 为什么能运行？答：先求右侧表达式，再把新对象赋给左侧变量。
5. JSON 和 JSON Schema 的区别？答：前者是数据格式，后者规定数据结构及约束。
6. `max_turns=5` 是否意味着每次必须调用五次？答：不是，是自动循环的上限。
7. `timezone: str` 是否能阻止传入整数？答：不能，普通 Python 类型注解不自动进行运行时校验。
8. 工具输出为什么要返回 LLM？答：模型需要拿到实际结果才能据此生成回答或继续调用工具。
9. `get_current_time(**args)` 是什么意思？答：把字典的键值拆成函数的关键字参数。
10. 模型提供的参数符合 Schema 就一定安全吗？答：不一定，仍需验证业务规则、权限与副作用等。

## 9. 今日速记

- Tool = 可执行的能力；Tool definition = 告诉模型怎样使用它的说明。
- LLM = 决策者；Python/运行时 = 执行者；AISuite = 连接和协调它们的框架。
- Function calling = 模型请求调用，不是模型直接运行 Python。
- JSON Schema = 参数规则；Arguments = 实际参数；Tool output = 实际执行结果。
- 工具调用是双向、多阶段流程；需校验、异常处理与轮次限制。

## 参考资料

- 课程截图：DeepLearning.AI Agentic AI — Tool Syntax（用户提供）。https://learn.deeplearning.ai/courses/agentic-ai/lesson/154qpw/tool-syntax
- AISuite 官方工具调用文档：https://www.tryaisuite.com/docs/tool-calling
- AISuite 官方 agents quickstart：https://github.com/andrewyng/aisuite/blob/main/docs/agents-quickstart.md
- OpenAI Function Calling 指南：https://developers.openai.com/api/docs/guides/function-calling
- OpenAI Chat Completions API：https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
