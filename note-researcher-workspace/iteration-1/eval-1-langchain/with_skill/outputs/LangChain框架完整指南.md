# LangChain 框架完整指南

> 创建时间：2026-03-15
> 最后更新：2026-03-15
> 标签：#AI框架 #LangChain #LLM #RAG #Agent

## 📌 核心概述

### 什么是 LangChain？

**LangChain** 是一个开源的编排框架，专门用于构建集成大语言模型（LLMs）与外部数据、工具、内存和工作流的应用程序。它提供了 Python 和 JavaScript/TypeScript 两种实现，旨在简化开发 LLM 驱动的应用程序，如聊天机器人、检索增强生成（RAG）系统和智能代理工作流。

**核心价值：**
- 标准化的模型接口，避免供应商锁定
- 预构建的代理架构，快速启动（10 行代码以内）
- 高度灵活的组件化设计
- 丰富的集成生态（60+ 向量数据库，多种模型提供商）

### LangChain vs LangGraph

| 特性 | LangChain | LangGraph |
|------|-----------|-----------|
| **定位** | 高级工具，快速原型开发 | 低级框架，复杂状态管理 |
| **适用场景** | 简单、线性工作流 | 复杂、有状态的多代理系统 |
| **学习曲线** | 低，适合初学者 | 高，需要图论知识 |
| **控制流** | 隐式状态处理 | 显式状态管理 |
| **典型用例** | 简单 RAG、聊天机器人 | 多代理协作、自适应工作流 |

**建议：** 初学者从 LangChain 开始，需要复杂状态管理时再转向 LangGraph。

---

## 🏗️ 核心组件架构

### 1. 提示词模板（Prompt Templates）

结构化的提示词抽象，用于组装模型输入，减少临时字符串操作。

```python
from langchain.prompts import PromptTemplate

template = """
Previous conversation:
{history}

Question: {question}
Answer:
"""

prompt = PromptTemplate(
    template=template,
    input_variables=['history', 'question']
)
```

### 2. 模型抽象（Models）

提供商无关的包装器，支持多种 LLM 和聊天模型：

**支持的模型：**
- OpenAI（GPT-4, GPT-4o-mini）
- Anthropic（Claude Sonnet, Opus）
- Google（Gemini）
- 本地模型（通过 Ollama）

```python
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

# OpenAI
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Anthropic Claude
claude = ChatAnthropic(model="claude-sonnet-4-5-20250929")

# 本地模型（Ollama）
from langchain_ollama import ChatOllama
local_llm = ChatOllama(model="llama3")
```

### 3. 链（Chains）

可组合的步骤序列，将提示词 → 模型 → 后处理器连接起来。

```python
from langchain_core.output_parsers import StrOutputParser

chain = prompt | llm | StrOutputParser()

response = chain.invoke({
    "question": "什么是 LangChain？",
    "history": ""
})
```

**LCEL（LangChain Expression Language）：**
- 使用 `|` 操作符连接组件
- 类似 Unix 管道的语法
- 支持异步和批量处理

### 4. 检索器与向量存储（Retrievers & Vector Stores）

RAG 系统的核心，支持多种向量数据库：

**支持的向量数据库：**
- Chroma（轻量级，本地开发）
- FAISS（Meta 开源，高性能）
- Pinecone（托管服务）
- Qdrant（开源，云原生）
- Milvus（分布式）
- PGVector（PostgreSQL 扩展）

```python
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings

# 创建向量存储
vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=OpenAIEmbeddings()
)

# 创建检索器
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 4}
)
```

### 5. 工具（Tools）

代理可以调用的外部函数或 API。

```python
from langchain.tools import tool

@tool
def get_weather(city: str) -> str:
    """获取指定城市的天气"""
    return f"{city} 永远是晴天！"

@tool
def calculator(expression: str) -> str:
    """执行数学计算"""
    try:
        return str(eval(expression))
    except Exception as e:
        return f"错误: {e}"

tools = [get_weather, calculator]
```

### 6. 代理（Agents）

让 LLM 决策、调用工具并迭代观察直到完成。

**代理类型：**
- **Tool Calling Agent**：支持函数/工具调用的模型（推荐）
- **ReAct Agent**：推理 + 行动模式
- **Self-Ask**：自问自答模式

```python
from langchain.agents import create_agent

agent = create_agent(
    model="claude-sonnet-4-5-20250929",
    tools=[get_weather],
    system_prompt="你是一个有用的助手"
)

response = agent.invoke("北京今天天气怎么样？")
```

### 7. 内存（Memory）

管理对话历史和持久化事实。

**内存类型：**
- `ConversationBufferMemory`：缓冲所有历史
- `ConversationBufferWindowMemory`：保留最近 k 条消息
- `ConversationSummaryMemory`：摘要历史
- `VectorStoreMemory`：长期向量存储

```python
from langchain.memory import ConversationBufferMemory

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

# 使用 SQL 持久化（生产环境推荐）
from langchain.memory import SQLChatMessageHistory
memory = SQLChatMessageHistory(
    session_id="user-123",
    connection_string="sqlite:///chat_history.db"
)
```

### 8. 可观测性（Observability）

通过 LangSmith 进行追踪、调试和监控。

```python
# 启用追踪
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your-key"

# 启用调试
from langchain.globals import set_debug
set_debug(True)
```

---

## 🚀 快速开始

### 安装

**Python：**
```bash
pip install langchain
pip install langchain-openai  # OpenAI 集成
pip install langchain-anthropic  # Anthropic 集成
pip install langchain-community  # 社区集成
```

**Node.js/TypeScript：**
```bash
npm install @langchain/core
npm install @langchain/openai
npm install @langchain/anthropic
```

### 基础配置

创建 `.env` 文件：
```env
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-langsmith-key
```

加载环境变量：
```python
from dotenv import load_dotenv
load_dotenv()
```

---

## 📚 实战示例

### 示例 1：简单 LLM 调用

```python
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
parser = StrOutputParser()

chain = llm | parser
response = chain.invoke("用一句话解释 LangChain")
print(response)
```

### 示例 2：带提示词模板的链

```python
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个专业的{role}。"),
    ("user", "{input}")
])

chain = prompt | ChatOpenAI(model="gpt-4o-mini") | StrOutputParser()

response = chain.invoke({
    "role": "程序员",
    "input": "解释什么是递归"
})
```

### 示例 3：RAG 系统完整实现

```python
from langchain.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI

# 1. 加载文档
loader = TextLoader("documents.txt")
documents = loader.load()

# 2. 分割文本
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
splits = text_splitter.split_documents(documents)

# 3. 创建向量存储
vectorstore = Chroma.from_documents(
    documents=splits,
    embedding=OpenAIEmbeddings()
)
retriever = vectorstore.as_retriever()

# 4. 创建 RAG 链
qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(model="gpt-4o-mini"),
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True
)

# 5. 查询
result = qa_chain.invoke({"query": "文档的主要内容是什么？"})
print(result['result'])
print("来源:", [doc.metadata for doc in result['source_documents']])
```

### 示例 4：带工具的 Agent

```python
from langchain.agents import create_agent
from langchain.tools import tool

@tool
def search_database(query: str) -> str:
    """搜索数据库中的信息"""
    # 实际实现中连接真实数据库
    return f"找到关于 '{query}' 的信息：这是一个示例结果"

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """发送邮件"""
    # 实际实现中调用邮件 API
    return f"邮件已发送至 {to}"

agent = create_agent(
    model="gpt-4o-mini",
    tools=[search_database, send_email],
    system_prompt="你是一个智能助手，可以帮助用户查询信息和发送邮件"
)

response = agent.invoke("帮我搜索 LangChain 的最新信息并发送给 user@example.com")
```

### 示例 5：带记忆的对话

```python
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain_core.output_parsers import StrOutputParser

# 创建提示词模板
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个友好的助手。"),
    MessagesPlaceholder(variable_name="history"),
    ("user", "{input}")
])

# 创建内存
memory = ConversationBufferMemory(return_messages=True)

# 创建链
chain = prompt | ChatOpenAI(model="gpt-4o-mini") | StrOutputParser()

# 对话循环
while True:
    user_input = input("你: ")
    if user_input.lower() in ['exit', 'quit']:
        break

    # 获取历史
    history = memory.load_memory_variables({})["history"]

    # 调用链
    response = chain.invoke({"input": user_input, "history": history})
    print(f"AI: {response}")

    # 保存到内存
    memory.save_context({"input": user_input}, {"output": response})
```

---

## 🔧 生产环境最佳实践

### 1. 安全与密钥管理

**环境变量配置：**
```python
import os
from dotenv import load_dotenv

load_dotenv()

# 验证必需的密钥
required_keys = ['OPENAI_API_KEY', 'ANTHROPIC_API_KEY']
missing_keys = [k for k in required_keys if not os.getenv(k)]
if missing_keys:
    raise ValueError(f"缺少必需的密钥: {missing_keys}")
```

**使用密钥管理服务：**
- AWS Secrets Manager
- HashiCorp Vault
- Google Secret Manager

### 2. 输入验证与安全

```python
from pydantic import BaseModel, validator

class UserInput(BaseModel):
    query: str

    @validator('query')
    def validate_query(cls, v):
        if len(v) > 1000:
            raise ValueError("输入过长")
        # 检查潜在的注入攻击
        dangerous_patterns = ['DROP TABLE', 'DELETE FROM', '<script>']
        if any(pattern in v.upper() for pattern in dangerous_patterns):
            raise ValueError("检测到潜在恶意输入")
        return v
```

### 3. 错误处理

```python
from langchain_core.exceptions import LangChainException
import logging

logger = logging.getLogger(__name__)

def safe_chain_invoke(chain, input_data, max_retries=3):
    for attempt in range(max_retries):
        try:
            return chain.invoke(input_data)
        except LangChainException as e:
            logger.error(f"尝试 {attempt + 1} 失败: {e}")
            if attempt == max_retries - 1:
                raise
    return None
```

### 4. 成本优化

**策略：**
- 模型分层：廉价模型检索/摘要，高端模型最终合成
- 响应缓存：对相同输入缓存结果
- Token 限制：设置提示词和响应的最大长度

```python
from langchain.callbacks import get_openai_callback

# 追踪 token 使用和成本
with get_openai_callback() as cb:
    response = chain.invoke(input_data)
    print(f"总 Token: {cb.total_tokens}")
    print(f"总成本: ${cb.total_cost:.4f}")
```

### 5. 性能优化

**并行化嵌入生成：**
```python
from ray.data import Dataset

# 使用 Ray Data 并行处理大规模文档
docs = Dataset.from_text_files("s3://bucket/documents/*")
embeddings = docs.map_batches(
    embed_batch,
    batch_size=100,
    num_gpus=4
)
```

### 6. 可观测性

**LangSmith 追踪：**
```python
# 自动追踪所有链调用
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "my-app"

# 添加自定义元数据
chain.invoke(
    input_data,
    config={"metadata": {"user_id": "123", "session_id": "abc"}}
)
```

### 7. 部署架构

**推荐架构：**
1. **容器化**：使用 Docker 封装应用
2. **编排**：Kubernetes + HPA（水平自动伸缩）
3. **CI/CD**：自动化测试和部署
4. **监控**：LangSmith + Prometheus/Grafana

---

## 🎓 学习路径

### 初级（1-2 周）
1. 完成 [LangChain Academy](https://docs.langchain.com/oss/python/learn) 基础教程
2. 实践：简单 LLM 调用、提示词模板
3. 理解核心组件：Models, Prompts, Chains

### 中级（2-4 周）
1. 构建 RAG 系统
2. 实现带记忆的对话
3. 学习工具定义和 Agent 使用
4. 资源：Codecademy Agent 教程

### 高级（1-2 月）
1. 多代理系统（LangGraph）
2. 生产部署最佳实践
3. 性能优化和成本控制
4. 安全与合规

### 推荐资源

**官方文档：**
- [LangChain Python 文档](https://docs.langchain.com/oss/python/learn)
- [LangChain JavaScript 文档](https://docs.langchain.com/oss/javascript/learn)
- [API 参考](https://reference.langchain.com/)

**社区资源：**
- [LangChain GitHub](https://github.com/langchain-ai/langchain)
- [agents-from-scratch](https://github.com/langchain-ai/agents-from-scratch-ts)
- [社区示例仓库](https://github.com/adilshamim8/GenAI-Roadmap-with-Notes-Using-LangChain)

---

## ⚠️ 常见陷阱与限制

### 已知问题

1. **抽象层限制**：高级抽象可能限制底层定制
2. **内存积累**：长期运行需要清理过期上下文
3. **安全漏洞**：历史上存在 SSRF 和提示注入漏洞

### 版本更新

**重要变化（v1.x）：**
- Python 3.10+ 要求（不再支持 3.9）
- 消息对象 API 变化
- `create_react_agent` 已弃用，使用 `create_agent`
- 旧功能移至 `langchain-classic` 包

**迁移指南：**
- [LangChain v1 迁移](https://docs.langchain.com/oss/python/migrate/langchain-v1)
- [LangGraph v1 迁移](https://docs.langchain.com/oss/python/migrate/langgraph-v1)

---

## 🔗 生态系统对比

| 框架 | 优势 | 劣势 | 适用场景 |
|------|------|------|----------|
| **LangChain** | 生态丰富，快速原型 | 抽象层复杂 | 通用 LLM 应用 |
| **LlamaIndex** | 检索优化，索引强大 | Agent 功能弱 | 专注 RAG 应用 |
| **Haystack** | 企业级，文档完善 | 社区较小 | 生产环境 |
| **Semantic Kernel** | Microsoft 生态集成 | 学习曲线陡 | Azure 用户 |

---

## 📌 总结

**LangChain 的核心优势：**
1. 快速开发：10 行代码构建 Agent
2. 丰富集成：60+ 向量库，多种模型
3. 标准化接口：避免供应商锁定
4. 生产就绪：LangSmith 可观测性

**何时选择 LangChain：**
- 需要快速原型验证
- 构建标准 RAG 或聊天应用
- 团队熟悉 Python/JavaScript
- 需要丰富的第三方集成

**何时考虑其他方案：**
- 需要极致性能优化
- 复杂的多代理协作（考虑 LangGraph）
- 专注检索场景（考虑 LlamaIndex）

---

## 📚 参考资料

1. [IBM LangChain 主题](https://www.ibm.com/think/topics/langchain)
2. [LangChain 官方文档](https://docs.langchain.com/)
3. [JetBrains LangChain 教程 2026](https://blog.jetbrains.com/pycharm/2026/02/langchain-tutorial-2026/)
4. [CodeMag RAG 实战指南](https://www.codemag.com/Article/2501051/)
5. [Medium 自定义 Agent 教程](https://medium.com/@preeti.rana.ai/langchain-under-the-hood-custom-agents-and-memory-in-rag-systems-3af6230e1e39)

---

**标签：** #AI框架 #LangChain #LLM #RAG #Agent #Python #开发指南
