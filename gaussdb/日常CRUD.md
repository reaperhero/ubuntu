# GaussDB 日常 CRUD 操作（gsql）

本文面向日常开发与数据操作，覆盖：连接 → 建库建表 → 增删改查 → 权限 → 调优。示例统一使用默认库 `postgres`、端口 `8000`（按实际部署调整）。实例启停、参数配置、备份恢复等运维内容见同目录《日常运维.md》。

---

## 1. 连接数据库（gsql 客户端）

### 1.1 本地连接

```bash
gsql -d postgres -p 8000
```

- `-d postgres`：目标数据库名（安装后默认生成 `postgres`）
- `-p 8000`：主节点端口
- 未指定 `-U` 时默认使用当前操作系统用户名

连接成功提示类似：`gsql ((GaussDB Kernel VxxxRxxxCxx ...)`，随后出现 `postgres=#` 提示符。

### 1.2 远程连接

```bash
gsql -h 10.180.123.163 -d postgres -U jack -p 8000 -r
```

- `-h`：主机 IP；`-U jack`：数据库用户名；`-r`：开启人性化模式（显示行号等）

### 1.3 gsql 常用参数速查

| 参数 | 作用 | 示例 |
| --- | --- | --- |
| `-d` | 指定数据库名 | `-d postgres` |
| `-U` | 指定用户名 | `-U jack` |
| `-h` | 指定主机 | `-h 10.180.123.163` |
| `-p` | 指定端口 | `-p 8000` |
| `-W` | 指定密码（会明文出现在进程列表，慎用） | `-W 'passwd'` |
| `-c` | 免交互执行单条 SQL | `gsql -d postgres -p 8000 -c "SELECT version();"` |
| `-f` | 执行 SQL 脚本文件 | `gsql -d postgres -p 8000 -f init.sql` |
| `-l` | 列出所有数据库后退出 | `gsql -l` |
| `-r` | 人性化模式 | `gsql -r` |

### 1.4 gsql 元命令（\ 开头，客户端内置）

```sql
\l                -- 列出所有数据库
\c dbname         -- 切换数据库（connect）
\dn               -- 列出 schema
\dt               -- 列出当前 schema 的所有表
\d tablename      -- 查看表结构（字段、类型、约束、索引）
\du               -- 列出用户及角色
\conninfo         -- 查看当前连接信息
\x                -- 扩展显示（行转列，结果长时好用）
\timing           -- 开关 SQL 执行耗时统计
\q                -- 退出 gsql
\?                -- 查看所有元命令帮助
```

---

## 2. 库、表、数据操作

### 2.1 创建数据库与切换

```sql
CREATE DATABASE shopdb;      -- 创建数据库
\c shopdb                   -- 切换到 shopdb
```

删除数据库（无连接占用时）：`DROP DATABASE shopdb;`

### 2.2 创建表

```sql
CREATE TABLE orders (
    order_id    BIGSERIAL PRIMARY KEY,      -- 自增主键
    customer_no VARCHAR(32)  NOT NULL,
    amount      NUMERIC(12,2) NOT NULL,
    status      VARCHAR(16)  DEFAULT 'NEW',
    created_at  TIMESTAMP    DEFAULT current_timestamp
);
```

常用数据类型：`INTEGER/BIGINT`、`NUMERIC(p,s)`（金额）、`VARCHAR(n)`、`TIMESTAMP`、`DATE`、`BOOLEAN`、`TEXT`。

自增：`BIGSERIAL/SERIAL` 自动创建序列；也可显式 `CREATE SEQUENCE seq1;` + `nextval('seq1')`。

### 2.3 增删改查（CRUD）

```sql
-- 插入
INSERT INTO orders (customer_no, amount) VALUES ('C001', 99.50), ('C002', 150.00);

-- 查询
SELECT order_id, customer_no, amount, status FROM orders WHERE amount > 100;

-- 更新
UPDATE orders SET status = 'PAID' WHERE customer_no = 'C001';

-- 删除
DELETE FROM orders WHERE status = 'NEW' AND created_at < now() - interval '30 days';
```

### 2.4 分区表（海量数据必用）

```sql
CREATE TABLE orders_part (
    order_id   BIGINT,
    created_at DATE
) PARTITION BY RANGE (created_at) (
    PARTITION p2024 VALUES LESS THAN ('2025-01-01'),
    PARTITION p2025 VALUES LESS THAN ('2026-01-01'),
    PARTITION p2026 VALUES LESS THAN ('2027-01-01')
);
```

查询自动裁剪到对应分区，删除旧数据直接 `ALTER TABLE orders_part DROP PARTITION p2024;`（秒级，优于 DELETE）。

### 2.5 索引

```sql
CREATE INDEX idx_orders_customer ON orders (customer_no);
DROP INDEX idx_orders_customer;
```

`EXPLAIN` 看到 `Seq Scan`（全表扫）且表大、查询频繁，就该建索引；`\d orders` 可确认索引是否被使用规划。

### 2.6 Schema（模式）管理

Schema 是**数据库内部的命名空间容器**，用来把表、视图、序列等对象按业务逻辑分组。类比理解：MySQL 的"database" ≈ GaussDB 的"schema"（GaussDB 里一个数据库下可以有多个 schema，默认是 `public`）。

```sql
-- 增：创建 schema
CREATE SCHEMA app;                          -- 普通创建
CREATE SCHEMA app AUTHORIZATION app_user;   -- 指定属主

-- 切换当前 schema（后续建表/查询默认落到该 schema，相当于 MySQL 的 USE）
SET search_path TO app, public;

-- 查看 schema 列表
\dn
\dn+                -- 带属主、描述等详细信息
SELECT nspname, nspowner FROM pg_namespace;

-- 删：删除 schema（RESTRICT 为默认：schema 内还有对象则拒绝）
DROP SCHEMA app;

-- 强制删除（连同 schema 内所有表/视图一起删，不可回滚，慎用）
DROP SCHEMA app CASCADE;

-- 幂等删除（不存在也不报错）
DROP SCHEMA IF EXISTS app;
```

> 逻辑说明：`RESTRICT`（默认）保证不误删——schema 非空时直接报错；`CASCADE` 会递归删除其中全部对象。建表不指定 schema 时落在 `search_path` 第一个存在的 schema（默认 `$user` 或 `public`），多业务共库时建议显式建 schema 隔离。

---

## 3. 用户 CRUD 与权限管理

### 3.1 增：创建用户

```sql
-- 基本创建（IDENTIFIED BY 与 PASSWORD 等价）
CREATE USER app_user IDENTIFIED BY 'App@12345';

-- 带属性创建（允许建库、允许建角色）
CREATE USER dev_user WITH CREATEDB CREATEROLE PASSWORD 'Dev@12345';

-- 密码设置为立即过期（下次登录强制改密）
CREATE USER tmp_user IDENTIFIED BY 'Tmp@12345' EXPIRED;

-- 创建系统管理员（慎用）
CREATE USER sa_user SYSADMIN PASSWORD 'Sa@12345';
```

> 与角色（ROLE）的区别：`CREATE USER` 默认带 LOGIN 登录权限，`CREATE ROLE` 不带——只做权限分组用 ROLE，需要登录建 USER。

### 3.2 查：查看用户

```sql
\du                -- 列出所有用户/角色及属性
\du+               -- 带详细信息（描述等）
SELECT rolname, rolsuper, rolcreatedb, rolcanlogin, rolvaliduntil
FROM pg_roles;     -- 系统表视角：权限、可登录、密码有效期
```

### 3.3 改：修改用户

```sql
-- 改密码
ALTER USER app_user IDENTIFIED BY 'New@67890';

-- 锁定/解锁账户（锁定后无法登录）
ALTER USER app_user ACCOUNT LOCK;
ALTER USER app_user ACCOUNT UNLOCK;

-- 修改属性（允许/禁止建库、建角色）
ALTER USER app_user CREATEDB;
ALTER USER app_user NOCREATEDB NOCREATEROLE;

-- 设置密码有效期（NULL 表示永不过期）
ALTER USER app_user VALID UNTIL '2027-12-31';
```

### 3.4 删：删除用户

```sql
-- 直接删除（RESTRICT 为默认：用户名下还有对象则拒绝）
DROP USER app_user;

-- 强制删除（连同该用户拥有的对象一起删，不可回滚，慎用）
DROP USER app_user CASCADE;

-- 幂等删除（不存在也不报错）
DROP USER IF EXISTS app_user;
```

> 删除前确认该用户没有业务在连；`CASCADE` 会连带删掉其拥有的表/索引等对象，先 `SELECT * FROM pg_roles WHERE rolname='...'` 确认对象归属再动手。

### 3.5 授权与回收

```sql
-- 授权（仅授予所需最小权限）
GRANT CONNECT ON DATABASE shopdb TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;

-- 收回权限
REVOKE DELETE ON ALL TABLES IN SCHEMA public FROM app_user;

-- 查看用户权限
\dp                  -- 查看表的权限分配
SELECT * FROM information_schema.table_privileges WHERE grantee = 'app_user';
```

---

## 4. SQL 调优命令行三板斧

```sql
-- 1. 看执行计划
EXPLAIN SELECT * FROM orders WHERE customer_no = 'C001';

-- 2. 看真实执行计划 + 耗时
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_no = 'C001';

-- 3. 打开计时，对比优化前后
\timing
SELECT count(*) FROM orders WHERE status = 'PAID';
```

排查顺序：先 `EXPLAIN` 看是否 `Seq Scan` 全表扫 → 建索引 → 再看是否走 `Index Scan`；数据量大再考虑分区表、`VACUUM FULL`（回收膨胀）与参数（work_mem、shared_buffers，参数调整见《日常运维.md》）。

---

## 5. CRUD 命令速查表（速记版）

| 场景 | 命令 |
| --- | --- |
| 连接 | `gsql -d postgres -p 8000` |
| 免交互执行 | `gsql -d postgres -p 8000 -c "SQL"` |
| 执行脚本 | `gsql -d postgres -p 8000 -f init.sql` |
| 看库/表/结构 | `\l` / `\dt` / `\d orders` |
| 建库/切库 | `CREATE DATABASE shopdb;` / `\c shopdb` |
| 建/切 schema | `CREATE SCHEMA app;` / `SET search_path TO app;` |
| 删 schema | `DROP SCHEMA [IF EXISTS] app [CASCADE];` |
| 插入 | `INSERT INTO t (a,b) VALUES (1,'x');` |
| 查询 | `SELECT ... WHERE ...;` |
| 更新 | `UPDATE t SET a=1 WHERE ...;` |
| 删除 | `DELETE FROM t WHERE ...;` |
| 建索引 | `CREATE INDEX idx_x ON t (col);` |
| 授权 | `GRANT SELECT ON ALL TABLES IN SCHEMA public TO user;` |
| 建用户 | `CREATE USER app IDENTIFIED BY '密码';` |
| 查用户 | `\du` / `SELECT * FROM pg_roles;` |
| 改密码/锁账户 | `ALTER USER app IDENTIFIED BY '新密码';` / `ACCOUNT LOCK` |
| 删用户 | `DROP USER [IF EXISTS] app [CASCADE];` |
| 执行计划 | `EXPLAIN ANALYZE SELECT ...;` |
| 退出 | `\q` |

---

## 参考文档

- openGauss gsql 使用文档：https://docs.opengauss.org/zh/docs/5.0.0/docs/ToolandCommandReference/gsql.html
- 华为云 GaussDB 工具参考（集中式）：https://support.huaweicloud.com/tg-gaussdb-cent-v2/
