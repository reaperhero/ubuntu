# RAG Chunking（分块）策略

## 1. 为什么需要分块

RAG（检索增强生成）流程中，文档必须先切成小块（Chunk）才能进入索引和检索：

- **适配模型上下文**：LLM 上下文窗口有限（常见 8K–128K tokens），无法把整篇文档塞进提示词。
- **提升检索精度**：向量检索对"语义聚焦的短片段"召回更准；块越长，块内语义越杂，嵌入向量越容易被稀释。
- **控制成本**：每次查询送入模型的 token 越少，成本越低、延迟越短。

核心权衡：**块越小 → 检索越精准，但上下文碎片化、信息可能被切断；块越大 → 上下文越完整，但语义被稀释、命中精度下降**。分块策略就是在这一对矛盾中找平衡点。

## 2. 核心概念与关键参数

| 参数 | 含义 | 常用起点 |
| --- | --- | --- |
| chunk_size | 每块最大长度 | 400–512 tokens（中文约 200–500 字 / 200–400 token） |
| overlap（重叠） | 相邻块共享的尾部内容 | 块长的 10%–20%（约 50–150 tokens） |
| 分隔符（separators） | 切分优先级 | 段落(\n\n) → 换行(\n) → 句子(。！？；) → 空格 → 字符 |
| 计量单位 | token 还是字符 | 尽量按 token；中文 1 字 ≈ 1–1.5 token |

注意事项：

- 块大小必须小于嵌入模型的输入上限（如 8192 tokens）。
- 中文没有天然空格边界，按句子/段落切分比按字符硬切更安全。
- chunk_size 与 overlap 是主要调优参数，必须结合检索评估迭代，不能凭感觉定死。

## 3. 策略全景

### 3.1 基础策略（简单、快、通用）

**固定大小分块（Fixed-Size Chunking）**
- 原理：按固定字符/token 数硬切，块与块之间可留重叠。
- 优点：实现最简单、速度快、资源占用低、适合流式处理。
- 缺点：容易在句子/段落中间切断，破坏语义；不理解标题、条款、表格、代码块；可能导致召回内容不完整。
- 适用：日志、流水记录、无结构长文本、baseline 对照。

**滑动窗口 / 重叠分块（Sliding Window）**
- 在固定分块基础上保留 10%–20% 重叠区域，缓解边界处语义断裂。

**句子 / 段落切分（Sentence / Paragraph Splitter）**
- 按标点或空行切分。句子级切分块短、信息密度高，适合精准问答；段落级更接近自然语义单元。
- LlamaIndex 的 `SentenceSplitter` 是默认按完整句子累加至目标大小的实现。

### 3.2 结构感知策略（保留文档结构）

**递归切分（Recursive Character Splitter）** —— 多数场景的默认首选
- 原理：按分隔符层级 `["\n\n", "\n", " ", ""]` 递归尝试，优先在段落边界切，段落太长则降到句子、再降到单词/字符，尽量保留自然语义边界。
- 优点：兼顾语义完整性与块大小控制，适应性强、容错率高。
- 适用：长文本技术文档、API 文档、学术论文、多层级内容。

**文档结构切分（Structure-Aware）**
- Markdown 按标题层级（# / ## / ###）、HTML 按标签、LaTeX 按章节、JSON 按字段、代码按 AST（函数/类）切分。
- NVIDIA 2024 基准：按标题层级切分召回率达 89%，远高于 256-token 固定切分的 62%。

**页面级切分（Page-Level）**
- 按 PDF 页切分，适合版面规整的扫描件/报告；NVIDIA 基准显示页面级分块优于所有固定 token 切分。

### 3.3 语义策略（质量高、成本高）

**语义切分（Semantic Chunking）**
- 原理：把文本切成句子，用嵌入模型计算相邻句子的相似度，在相似度骤降（主题变化）处断块。
- 实现：LlamaIndex `SemanticSplitterNodeParser`（`breakpoint_percentile_threshold=95`，即相似度低于 95 分位视为断点）、LangChain `SemanticChunker`。
- 优点：块内主题连贯、语义完整。
- 缺点：计算成本高、依赖断点阈值；注意 Vecta/FloTorch 2026 基准中其端到端准确率反而低于递归切分（54% vs 69%），且平均块过短（约 43 token），信息密度低。

**语义双合并（Semantic Double Merging Splitter）**
- LlamaIndex 的改进版：先语义切分，再合并相邻的相似小块，缓解"块过碎"问题。

### 3.4 智能与上下文增强策略（2024 年后热门）

**智能体分块（Agentic Chunking）**
- 原理：用 LLM 充当"切分代理"，逐段阅读文档并判断"内容主题是否改变、是否应在此开新块"。
- 优点：块边界最贴合语义。
- 缺点：成本高、速度慢、结果不可复现。
- 适用：对块质量要求极高的高质量知识库。

**延迟分块（Late Chunking）—— Jina AI，2024**
- 原理：先用长上下文嵌入模型对**整个文档**做 token 级嵌入，再按分块位置对各块做 mean pooling，得到块向量。
- 关键点：块嵌入包含全文档上下文信息，解决"每个块独立嵌入导致块间上下文丢失"的问题。
- 要求：需要长上下文嵌入模型（如 jina-embeddings-v2/v3）；超长文档用 Long Late Chunking 分段处理。

**上下文检索（Contextual Retrieval）—— Anthropic，2024**
- 原理：入库前用 LLM 为每个块生成 50–100 token 的"上下文前缀"（说明该块在文档中的背景、所属章节、谈论对象），与块原文一起做嵌入和 BM25 索引。
- 效果：top-20 检索失败率降低约 35%（仅上下文嵌入）；嵌入 + BM25 混合后降低约 67%。

### 3.5 检索增强配套策略（与分块配合使用）

**父子分块 / Small-to-Big（Parent Document Retriever）**
- 原理：检索用小块（精准命中），送入 LLM 时替换为其所属的父块（上下文完整）。
- 实现：LangChain `ParentDocumentRetriever`、LlamaIndex auto-merging retriever。

**句子窗口检索（Sentence Window Retrieval）**
- 原理：按句子级小块检索，召回后扩展为该句前后 N 句的窗口再送入 LLM。

**层级 / 多粒度索引（Hierarchical Index）**
- 同一内容按两种粒度建索引（文档/章节摘要级 + 细粒度块级），检索时先粗筛再精召。

**混合分块（Hybrid）**
- 针对不同文档类型组合多种策略（如：合同按条款、代码按函数、表格整表一块），适合文档类型复杂的企业知识库。

## 4. 策略对比总表

| 策略 | 原理 | 优点 | 缺点 | 适用场景 |
| --- | --- | --- | --- | --- |
| 固定大小 | 按字符/token 数硬切 | 简单、快、可控、成本低 | 切断语义、破坏结构 | 日志、流水、baseline |
| 滑动窗口 | 固定分块 + 重叠 | 缓解边界断裂 | 仍有切分噪声 | 通用兜底 |
| 句子/段落 | 按标点/空行切 | 语义较完整、块短精准 | 块大小不均 | 精准问答、FAQ |
| 递归切分 | 分隔符层级递归 | 兼顾完整性与大小，默认首选 | 需调参、块大小不均 | 技术文档、论文、多层级内容 |
| 结构感知 | 按标题/标签/章节/AST 切 | 保留结构、召回率高 | 依赖格式标准化、需预处理 | Markdown、HTML、代码、表格 |
| 语义切分 | 句子相似度断点 | 块内主题连贯 | 成本高、依赖阈值、块易过碎 | 高精度问答（质量优先） |
| 智能体分块 | LLM 决定块边界 | 边界最贴合语义 | 成本高、慢、不可复现 | 高质量知识库 |
| 延迟分块 | 先整文嵌入再分块 | 保留全局上下文 | 需长上下文嵌入模型 | 长文档、上下文依赖强 |
| 上下文检索 | LLM 生成上下文前缀 | 检索失败率显著下降 | 每块多一次 LLM 调用 | 企业知识库、长文档 |
| 父子分块 | 小块检索 + 父块生成 | 兼顾精准与完整 | 存储翻倍、索引复杂 | 长文档、概念类问题 |
| 句子窗口 | 句子检索 + 窗口扩展 | 精准 + 上下文 | 窗口大小需调 | 精准问答、摘要 |
| 层级索引 | 双粒度索引 | 先粗后细、召回高 | 实现复杂 | 大规模文档库 |
| 混合分块 | 多策略组合 | 适配复杂文档 | 工程复杂度高 | 企业级知识库 |

## 5. 基准测试数据（供选型参考）

| 基准 | 结论 |
| --- | --- |
| Vecta/FloTorch 2026（50 篇学术论文、905,746 tokens、7 种策略、控制总上下文量而非 top-k） | 递归切分 512 tokens 端到端准确率 **69%**；固定 512 为 **67%**；语义切分仅 **54%**（平均块仅 43 token） |
| NVIDIA 2024 | 页面级分块优于所有固定 token 切分；256-token 固定切分召回率 **62%**，按标题层级切分达 **89%** |
| Chroma 研究 | 400–512 tokens 区间检索召回率 **85%–89%** |
| Anthropic（Contextual Retrieval 发布） | top-20 检索失败率：仅上下文嵌入 **-35%**；嵌入 + BM25 混合后 **-67%** |

> 口径说明：各基准的指标（端到端准确率 / 召回率 / 失败率）定义不同，**不可跨基准直接横比**；同一基准内部的相对排序才有参考意义。

## 6. 选型指南

### 决策流程

1. 文档是否有明确结构（标题/章节/条款/代码/表格）？→ 有：优先结构感知切分；无：进入下一步。
2. 对成本是否敏感？→ 是：递归切分起步（性价比最高）；否：可考虑语义切分/智能体分块。
3. 是否长文档、上下文依赖强？→ 是：延迟分块、上下文检索或父子分块。
4. 是否需要"精准 + 上下文"兼顾？→ 父子分块、句子窗口检索。

### 按文档类型推荐

| 文档类型 | 推荐策略 |
| --- | --- |
| 合同 / 政策 / 条款 | 结构感知（按条款）+ 元数据 |
| FAQ / 问答库 | 句子 / 段落切分 |
| 技术文档 / API 文档 | 递归切分 + 标题路径元数据 |
| 代码仓库 | 按函数/类（AST）切分 |
| Excel / 表格 | 整表或按行组块，保留表头 |
| 日志 / 流水 | 固定大小 + 时间戳元数据 |
| 长报告 / 论文 | 递归或结构感知 + 父子分块 / 上下文检索 |

## 7. 工程实践建议

1. **起点参数**：chunk_size = 400–512 tokens，overlap = 10%–20%（约 50–150 tokens）。
2. **中文处理**：按句/段落切分，避免在词中间切断；中文 1 字约 1–1.5 token，需用实际分词器校验块长。
3. **元数据**：为每块附加标题路径、来源、页码、章节信息——检索时可做元数据过滤，生成时可用于标注来源。
4. **块大小原则**：问题越具体、块越小；概念性/流程性问题需要更大的上下文（Claude 官方实践建议 500–1200 tokens、重叠 10%–15%）。
5. **必须评估迭代**：用真实 query 集评测——指标如 Recall@k、MRR、RAGAS（context precision/recall、faithfulness、answer relevancy），不要凭感觉调参。
6. **与检索端联动**：分块策略要和嵌入模型、检索方式（向量/BM25/混合）、重排器一起整体调优，单点优化意义有限。

## 8. 代码示例

### LangChain 递归切分

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=512,   # 块大小（字符数）
    chunk_overlap=80, # 重叠约 15%
    separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""],
)
chunks = splitter.split_text(long_document)
```

### LlamaIndex 语义切分

```python
from llama_index.core.node_parser import SemanticSplitterNodeParser
from llama_index.embeddings.openai import OpenAIEmbedding

splitter = SemanticSplitterNodeParser(
    buffer_size=1,
    breakpoint_percentile_threshold=95,  # 句子相似度低于 95 分位视为主题变化
    embed_model=OpenAIEmbedding(),
)
nodes = splitter.get_nodes_from_documents([document])
```

### 父子分块（LangChain）

```python
from langchain.retrievers import ParentDocumentRetriever
from langchain_text_splitters import RecursiveCharacterTextSplitter

parent_splitter = RecursiveCharacterTextSplitter(chunk_size=2000)
child_splitter  = RecursiveCharacterTextSplitter(chunk_size=400)
retriever = ParentDocumentRetriever(
    vectorstore=vectorstore,
    docstore=docstore,
    child_splitter=child_splitter,
    parent_splitter=parent_splitter,
)
```

## 9. 参考来源

- Vecta/FloTorch 2026 分块基准（50 篇论文、7 策略对比）：
  - https://juejin.cn/post/7635702552886575155
  - https://www.rulesell.com/topic/rag-chunking
  - https://www.premai.io/blog/rag-chunking-strategies-the-2026-benchmark-guide/
- NVIDIA 2024 基准（页面级 vs 标题层级 vs 固定 token）：https://post.m.smzdm.com/p/a26z3n3p/
- Anthropic Contextual Retrieval（2024-09）：https://www.anthropic.com/news/contextual-retrieval
- Jina AI Late Chunking 论文（Günther et al., 2024）：https://arxiv.org/abs/2409.04701
- LangChain 官方文档（RecursiveCharacterTextSplitter / ParentDocumentRetriever）：https://python.langchain.com
- LlamaIndex 官方文档（NodeParser / SemanticSplitterNodeParser / auto-merging）：https://docs.llamaindex.ai
