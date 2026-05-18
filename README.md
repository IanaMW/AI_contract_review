# AI Contract Review

本项目是一个长文本合同审查 MVP，围绕“本地知识库 + RAG 审查 + 长文本切片审查 + 结果聚合”搭建工程骨架。

当前实现默认使用本地 JSON 向量库。审查模型支持两种方式：未配置 API Key 时使用启发式本地模型；配置 `.env` 后使用 DashScope/OpenAI-compatible 接口。

## 核心能力

- 合同解析：支持 `txt`、`md`、`docx`、`pdf`
- 长文本切片：优先按中文合同条款编号切片，无法识别时按长度切片
- 本地知识库：导入知识文档后写入本地 JSON 向量索引
- RAG 审查：按合同片段召回审查知识后生成风险项
- 切片审查：逐片段扫描风险后聚合
- 混合审查：先发现疑似风险，再召回知识进行二次审查
- 报告生成：输出结构化 JSON 和 Markdown 审查报告

## 项目结构

```text
app/                         # FastAPI 入口、配置、服务编排
contract_review/
	aggregation/               # 风险去重与报告生成
	chunking/                  # 长文本合同切片
	document_parser/           # PDF/DOCX/TXT/MD 解析
	domain/                    # 合同、知识、风险、报告领域模型
	knowledge_base/            # 知识导入、检索、本地向量库
	llm/                       # Embedding 和审查模型适配层
	review_engines/            # RAG、切片、混合审查引擎
data/                        # 本地合同、知识索引、报告输出目录
tests/                       # 基础测试
```

## 安装与运行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

在项目根目录创建 `.env`，该文件已被 `.gitignore` 忽略，不会提交到 Git：

```bash
LLM_PROVIDER=dashscope
DASHSCOPE_API_KEY="你的 DashScope API Key"
LLM_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
LLM_MODEL="qwen3.6-plus"
LLM_TEMPERATURE=0.6
LLM_TOP_P=0.95
LLM_ENABLE_THINKING=false
```

```bash
uvicorn app.main:app --reload
```

也可以参考 `.env.example` 管理配置。不要把真实 API Key 写入代码或提交到 Git。

启动后访问：

```text
http://127.0.0.1:8000/docs
```

## API

```text
GET  /health
POST /knowledge/import
POST /contracts/upload
POST /review/rag
POST /review/chunk
POST /review/hybrid
GET  /reports/{report_id}
```

审查接口既可以传 `contract_path`，也可以直接传 `contract_text`：

```json
{
	"contract_text": "第一条 付款\n甲方应在收到发票后付款。第二条 争议解决\n双方协商解决争议。",
	"contract_type": "采购合同",
	"review_dimensions": ["付款", "争议解决", "违约责任"]
}
```

## 后续扩展点

1. 将 `LocalJsonVectorStore` 替换为 Chroma、FAISS、Milvus、Qdrant 或 pgvector。
2. 增加合同类型识别、主体/金额/期限等关键事实抽取。
3. 增加跨片段一致性审查，例如金额冲突、期限冲突、争议条款冲突。
4. 增加 DOCX/PDF 报告导出和前端审查页面。
