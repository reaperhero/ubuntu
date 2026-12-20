# Milvus Standalone (Docker) 运行指南

本文档记录了在本地通过 Docker 运行 Milvus Standalone 版本的相关步骤和注意事项。

## 1. 运行环境依赖

- Docker
- Docker Compose

## 2. 快速启动

当前 `milvus` 目录下的 `docker-compose.yml` 已经调整为一套可直接联动启动的组合：

- Milvus `v2.6.18`
- Attu `v2.6.5`

如果你需要重新启动，直接使用当前目录中的 compose 文件即可。

### 启动 Milvus 服务
```bash
# 在含有 docker-compose.yml 的目录下执行
sudo docker compose up -d
```
启动后，Docker 会自动拉取所需的镜像并运行三个核心容器：
1. **milvus-etcd**：用于存储 Milvus 的元数据。
2. **milvus-minio**：作为对象存储，用于存储日志和索引文件。
3. **milvus-standalone**：Milvus 的核心服务组件。
4. **attu**：Milvus 的可视化管理界面，用于查看集合、索引、数据和执行检索。

## 3. 验证与查看状态

检查容器的运行状态：
```bash
sudo docker compose ps
```
如果一切正常，你应该能看到四个容器都处于 `Up`（运行中）状态。

## Attu 访问方式

启动完成后，可通过下面地址访问 Attu：

```text
http://localhost:3000
```

在 Attu 中新增连接时，填写以下信息即可连接当前 compose 中的 Milvus：

- Host: `standalone`
- Port: `19530`

如果你是在宿主机浏览器中访问 Attu，上面的 `standalone:19530` 是 Attu 容器内部访问 Milvus 的地址，不是宿主机地址。

## 4. 连接与使用

Milvus Standalone 默认会在宿主机的 **19530** 端口提供 gRPC 服务，**9091** 端口提供 Metrics/Health check 接口。
你可以使用 [PyMilvus](https://milvus.io/docs/install-pymilvus.md) (Python SDK) 连接并进行数据操作：

```python
from pymilvus import connections

# 连接到本地的 Milvus 服务
connections.connect(
  alias="default",
  host='localhost',
  port='19530'
)
print("成功连接到 Milvus!")
```

## 5. 停止与清理

如果你想要停止服务但保留数据：
```bash
sudo docker compose down
```

如果你想要停止服务并**彻底删除所有数据**（清理挂载的数据卷）：
```bash
sudo docker compose down -v
```

> **注意**：数据会默认持久化在当前目录的 `volumes` 文件夹下，请勿随意删除该文件夹以防数据丢失。

## 6. Milvus 数据库常用操作

下面示例使用 `PyMilvus`，适合日常验证集合、插入向量、创建索引和相似度检索。

### 安装与连接

```bash
pip install pymilvus
```

```python
from pymilvus import connections

connections.connect(
  alias="default",
  host="localhost",
  port="19530"
)
```

### 查看数据库和集合

```python
from pymilvus import utility

# 查看所有集合
print(utility.list_collections())

# 判断集合是否存在
print(utility.has_collection("quick_setup"))
```

### 创建集合

```python
from pymilvus import Collection, CollectionSchema, DataType, FieldSchema

fields = [
  FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
  FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=4),
]
schema = CollectionSchema(fields, description="示例集合")

collection = Collection(name="quick_setup", schema=schema)
```

### 插入数据

```python
data = [
  [1, 2, 3],
  [
    [0.1, 0.2, 0.3, 0.4],
    [0.2, 0.1, 0.4, 0.3],
    [0.9, 0.8, 0.7, 0.6],
  ],
]

collection.insert(data)
collection.flush()
```

### 创建索引

```python
index_params = {
  "index_type": "IVF_FLAT",
  "metric_type": "L2",
  "params": {"nlist": 128}
}

collection.create_index(
  field_name="vector",
  index_params=index_params
)
```

### 加载集合

```python
collection.load()
```

### 向量检索

```python
search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
query_vectors = [[0.1, 0.2, 0.3, 0.4]]

results = collection.search(
  data=query_vectors,
  anns_field="vector",
  param=search_params,
  limit=2,
  output_fields=["id"]
)

for hits in results:
  for hit in hits:
    print(hit.id, hit.distance)
```

### 标量查询

```python
results = collection.query(
  expr="id in [1, 2]",
  output_fields=["id"]
)
print(results)
```

### 删除数据

```python
collection.delete("id in [1]")
collection.flush()
```

### 查看集合信息

```python
print(collection.num_entities)   # 实体数量
print(collection.indexes)        # 索引信息
print(collection.schema)         # Schema 信息
```

### 释放与删除集合

```python
collection.release()
collection.drop()
```

## 7. Docker 运维常用命令

以下命令默认都在当前 `milvus` 目录下执行。

```bash
# 后台启动
sudo docker compose up -d

# 查看服务状态
sudo docker compose ps

# 查看全部服务日志
sudo docker compose logs -f

# 重启全部服务
sudo docker compose restart

# 停止并移除容器
sudo docker compose down

# 停止并移除容器、网络、数据卷
sudo docker compose down -v
```
