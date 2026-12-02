# Day 01｜Agent 基础与开发环境
日期：2026-11-30

## 我今天搭好的环境
- 项目目录：E:\agent
- Python 版本：python 3.12.12
- 当前终端使用的 Python 路径：E:\agent\.venv\bin\python.exe
- Git 版本：git version 2.56.0.windows.1

## 用自己的话解释
- LLM（大语言模型）：根据文字总结财报变化
- Workflow（工作流）：预先规定步骤，程序按照步骤执行
- Agent（智能体）：给目标，自行决定顺序和工具使用，最后写结论

## 一个例子
任务：从一份公司年报里找到营业收入，并给出页码。
如果第一次检索没有找到，固定工作流会怎么做？Agent 可以怎么做？
固定工作流可以规定第一次检索没有找到的方法
agent可以根据第一次返回的内容，改搜，或在证据不足时结束

## 今天的复盘
- 我遇到的问题：
- 我是怎么验证它解决了的：

## venv作用
给项目单独放一套python依赖，方便控制装了哪些包，什么版本
## git
在本地记录文件的历史版本，每个项目的提交记录保存在.git文件里面
git init -b main
    把当前文件夹创建成git仓库
    -b main 指定初始分支名为main
git config --local user.email""
    以后在这个仓库提交时用这个邮件署名
    --local表示只对当前仓库有效
    配置写在.git\config
## python指令
python --version查看版本
python -m venv .venv
    -m：让python运行一个模块
    venv：python自带的用来创建虚拟环境的模块
    .venv：给环境文件夹取的名字
.\.venv\bin\Activate.ps1 激活环境
    .\表示从当前目录开始寻找
    后面是路径
    Activate.ps1是激活脚本
python -c "import sys; print(sys.executable)"
    -c表示执行引号里的代码
    sys.executable会打印正在运行的解释器的完整路径
python -m pip freeze | Out-File -Encoding utf8 requirements.txt
    python -m pip 调用当前 Python 对应的包管理工具。
    freeze 列出环境中已安装的包及版本，例如 requests==2.x.x 这样的格式。
    | 把左边的输出交给右边。
    Out-File -Encoding utf8 requirements.txt 把结果以 UTF-8 编码写入 requirements.txt
