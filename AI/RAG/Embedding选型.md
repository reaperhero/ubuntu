# Embedding 模型选型（RAG 向量化）

## 1. Embedding 在 RAG 中的角色

Embedding（文本向量化）模型把文本映射为高维向量，是 RAG 检索环节的地基：**向量质量直接决定召回率，召回率决定最终回答质量**。相比 Chunking（分块）解决"切得准不准"，Embedding 选型解决"向量像不像、检索准不准"。

选型时没有"唯一最好"的模型，只有"最匹配你的数据与约束"的方案——语言、文档长度、存储成本、部署方式、预算共同决定选择。

## 2. 选型核心维度

| 维度 | 关注点 | 影响 |
| --- | --- | --- |
| 语言支持 | 中文 / 英文 / 多语言 | 中文场景看 C-MTEB，多语言看 MTEB multilingual、MIRACL |
| 上下文长度 | 8K / 32K / 更长 | 长文档（合同、论文）必须选 8K+ 的模型 |
| 嵌入维度 | 384–4096 维 | 维度越高精度越好，但存储/检索成本越高；MRL 可动态降维 |
| 检索类型 | 稠密 / 稀疏 / 多向量 | 稠密适合语义检索；稀疏（如 BM25）适合关键词；可混合 |
| 部署方式 | API vs 本地部署 | 隐私合规、数据出境、成本、吞吐量 |
| 效果基准 | MTEB / C-MTEB / BEIR | 同基准内对比才有意义，最终以自有数据集实测为准 |
| 成本 | API 按 token / 自托管 GPU | 千万级向量时维度与量化直接影响存储成本 |
| 生态集成 | LangChain / LlamaIndex / 向量库 | 是否开箱即用，能否配 MRL、量化、重排 |

## 3. 主流模型全景

### 3.1 API 商用模型（接入简单、服务稳定）

| 模型 | 厂商 | 关键规格 | 特点 |
| --- | --- | --- | --- |
| text-embedding-3-small / 3-large | OpenAI | 1536 维 / 最高 3072 维（可截断） | 生产默认选择，接入简单、服务稳定，先把 RAG 跑起来的首选 |
| embed-v4 | Cohere | 维度可配置 | 企业级、长文档 RAG，多语言支持好 |
| voyage-3 / voyage-3-large | Voyage AI（已被 MongoDB 收购） | 约 1024 维、约 32K 上下文 | 检索质量领先；有 code / legal / finance 领域变体 |
| Gemini Embedding / Gemini Embedding 2 | Google | 最高 3072 维 | 多语言与长文档；Gemini Embedding 2 支持多模态检索 |
| text-embedding-v3 / v4 | 阿里云百炼（DashScope） | v4：2048/1536/1024(默认)/768/512/256/128/64 维，8,192 tokens | 中文首选 API；v4 属于 Qwen3-Embedding 系列，支持 100+ 语言、维度可调 |

### 3.2 开源可本地部署（隐私可控、长期成本低）

| 模型 | 厂商 | 关键规格 | 特点 |
| --- | --- | --- | --- |
| Qwen3-Embedding-0.6B / 4B / 8B | 阿里 Qwen | 32K 上下文；1024 / 2560 / 4096 维；MRL 动态降维；Apache 2.0 | 8B 版登顶 MTEB 多语言榜（70.58 分）；0.6B 是性价比之王；开源多语言首选 |
| BGE-M3 | 智源 BAAI | 1024 维、8,192 上下文、100+ 语言、MIT | 稠密 + 稀疏 + 多向量三合一（可配混合检索）；中文 RAG 开源 baseline |
| Jina Embeddings v3 / v4 / v5 | Jina AI | v4 多模态多语言；v5 text-small 0.6B | v4 长文档检索领先；v5 长文本 + 多语言，nano 版仅 239M |
| gte-Qwen2-7B-instruct / gte-multilingual | 阿里 | 7B 级 | 中文 C-MTEB 长期名列前茅（曾居第二） |
| multilingual-e5-large-instruct | Microsoft | 0.6B | 多语言指令微调经典方案 |
| Nomic embed-text-v1.5 | Nomic | 768 维（可截断） | 低预算可选 |
| all-MiniLM-L6-v2 | sentence-transformers | 384 维 | 快速原型验证用，不适合生产 |
| M3E / text2vec | 开源社区 | 中文优化 | 轻量中文场景可用 |

### 3.3 多模态 Embedding（2026 新趋势）

| 模型 | 特点 |
| --- | --- |
| Qwen3-VL-Embedding-2B | 阿里开源，跨模态检索第一（0.945），文本/图像/视频统一向量 |
| Voyage Multimodal 3.5 | MRL 压缩表现最佳（0.880） |
| jina-embeddings-v4 | 多模态 + 多语言 + 长文档通用 |
| Gemini Embedding 2 | 商业 API 中的多模态检索方案 |

## 4. 关键参数对比（同口径摘录）

| 模型 | 类型 | 上下文 | 默认维度 | MTEB 多语言 | 开源许可 |
| --- | --- | --- | --- | --- | --- |
| Qwen3-Embedding-8B | 开源 | 32K | 4096 | **70.58（第一）** | Apache 2.0 |
| Qwen3-Embedding-0.6B | 开源 | 32K | 1024 | 接近 8B 水平 | Apache 2.0 |
| Jina Embeddings v4 | 开源 | 长文本领先 | — | ~65 | Apache 2.0 |
| BGE-M3 | 开源 | 8,192 | 1024 | ~63.5 | MIT |
| text-embedding-3-large | API | 8K | 最高 3072 | ~62（英文为主） | 闭源 |
| multilingual-e5-large-instruct | 开源 | — | — | 65.5 | MIT |

> 口径说明：MTEB 榜单实时变动（如 QZhou-Embedding 于 2025-08 曾登顶双榜），本表为公开数据摘录，选型前应以榜单最新版本为准。

## 5. 基准与榜单（怎么看）

- **MTEB**：英文通用文本嵌入基准（分类、聚类、检索、STS 等任务综合分）。
- **C-MTEB**：中文版，中文场景选型必须参考。Qwen3-Embedding-8B 曾以 73.84 分居 C-MTEB 榜首。
- **BEIR / MIRACL**：零样本检索与多语言检索基准。
- **CCKM**（Milvus 团队）：跨模态、跨语言、关键信息检索、维度压缩能力专项。

原则：**同基准内比较**；榜单分数 ≠ 你的业务效果，最终用领域自有数据 + 真实 query 评测。

## 6. 选型决策流程

1. **语言**：纯中文 → 重点看 C-MTEB（BGE-M3、Qwen3、阿里 API）；多语言 → Qwen3-8B、Jina、voyage-multilingual。
2. **部署**：能否接受数据出域、有无 GPU → 有隐私/合规要求选开源本地（BGE-M3、Qwen3、Jina）；求快求稳选 API。
3. **文档长度**：长文档（合同、论文、代码库）→ 必须 8K+（BGE-M3 8192、Qwen3 32K、Jina v4/v5）。
4. **维度与存储**：千万级向量 → 用 MRL 压到 512–1024 维（Qwen3、text-embedding-v4 均支持）；精度优先 → 保留高维。
5. **检索方式**：语义为主选稠密；关键词命中重要 → 稠密 + 稀疏（BM25）混合，BGE-M3 三合一最省事。
6. **实测验证**：用领域数据跑 Recall@k / nDCG，与重排器（reranker）协同调优。

## 7. 按场景推荐

| 场景 | 首选 | 备选 |
| --- | --- | --- |
| 中文企业知识库（要本地部署） | BGE-M3（三合一、8K） | Qwen3-Embedding-0.6B |
| 中文 API（不想自建） | 阿里 text-embedding-v4 | 智谱 embedding-3、OpenAI 3-large |
| 多语言检索 | Qwen3-Embedding-8B（MTEB 第一） | Jina v4/v5、voyage-multilingual-2 |
| 长文档（论文/合同/代码） | Qwen3（32K）、Jina v4/v5 | Gemini Embedding、Cohere embed-v4 |
| 检索质量极致（预算充足） | voyage-3-large | Cohere embed-v4 |
| 快速原型 / Demo | all-MiniLM-L6-v2 | text-embedding-3-small |
| 图文混合知识库 | Qwen3-VL-Embedding-2B | jina-embeddings-v4、Gemini Embedding 2 |
| 高吞吐低延迟 | Jina v5 nano / Qwen3-0.6B（小模型） | Nomic embed-text-v1.5 |

## 8. 工程实践建议

1. **维度选择**：向量库规模 < 100 万可用 1024 维；千万级用 512–1024 维（MRL）省存储；精度敏感场景用高维 + 重排器兜底。
2. **务必配重排器（Reranker）**：Embedding 负责粗召回（top-50/100），reranker 精排（top-5/10），两者配合是生产级 RAG 的标准组合。
3. **量化部署**：开源模型可用 int8/GGUF 量化降低显存；量化会轻微掉点，需实测（Qwen3 系列内置量化感知训练）。
4. **中文注意**：中文 token 切分与英文不同，检查模型对中文长句的分词表现；用 C-MTEB + 领域数据双验证。
5. **嵌入与分块联动**：分块大小、重叠、元数据与 Embedding 一起调优（见《Chunking策略.md》）；块过长会稀释向量语义。
6. **成本核算**：API 按 token 计费（随模型与规模差异大）；自托管算 GPU 摊销 + 电费，千万级向量还需算存储成本。
7. **保持更新**：Embedding 榜单迭代快（Qwen3、Jina v5、QZhou 等频繁更替），每季度复查一次选型是否仍最优。

## 9. 代码示例

### OpenAI API

```python
from openai import OpenAI

client = OpenAI()
resp = client.embeddings.create(
    model="text-embedding-3-large",
    input=["需要向量化的文本"],
    dimensions=1024,  # MRL：可在 256–3072 间动态降维
)
vector = resp.data[0].embedding
```

### 阿里云百炼（DashScope，OpenAI 兼容接口）

```python
from openai import OpenAI

client = OpenAI(api_key="DASHSCOPE_API_KEY", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")
resp = client.embeddings.create(
    model="text-embedding-v4",
    input=["需要向量化的文本"],
    dimensions=1024,  # v4 支持 64–2048 维
)
vector = resp.data[0].embedding
```

### 开源本地（FlagEmbedding 加载 BGE-M3）

```python
from FlagEmbedding import BGEM3FlagModel

model = BGEM3FlagModel("BAAI/bge-m3", use_fp16=True)
output = model.encode(["需要向量化的文本"])
dense = output["dense_vecs"]          # 稠密向量（语义检索）
sparse = output["lexical_weights"]    # 稀疏表示（关键词检索，可配 BM25 混合）
```

### 开源本地（sentence-transformers 加载 Qwen3-Embedding）

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("Qwen/Qwen3-Embedding-0.6B")
vector = model.encode("需要向量化的文本")  # 默认 1024 维，可通过 prompt 切换指令模式
```

## 10. 参考来源

- Qwen3 Embedding 官方博客（MTEB 多语言第一 70.58、C-MTEB 73.84）：https://qwen.ai/blog?id=qwen3-embedding
- Qwen3 Embedding 论文（arXiv 2506.05176）：https://arxiv.org/abs/2506.05176
- 阿里云百炼 Embedding 接口（text-embedding-v3/v4 维度与上下文）：https://help.aliyun.com/zh/model-studio/embedding
- jina-embeddings-v4 论文（arXiv 2506.18902）：https://arxiv.org/abs/2506.18902
- Zilliz《2026 Embedding 模型选型指南》：https://zilliz.com.cn/blog/2026-embedding-model-selection-qwen3-colpali-rag
- 2026 Embedding 模型对比综述：https://link.sc/blog/best-embedding-models-2026
- MTEB 官方榜单：https://huggingface.co/spaces/mteb/leaderboard
