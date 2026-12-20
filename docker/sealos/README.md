Searched web: "sealos 命令使用"

Sealos 是一个基于 Kubernetes 的云操作系统发行版，它的核心理念是将 Kubernetes 及其上的应用打包成“集群镜像”（Cluster Image），让你能像使用 Docker 运行单个容器一样，去运行和管理整个 Kubernetes 集群。

以下是 `sealos` 命令的常用功能和使用方法分类说明：

### 1. 快速安装集群 (Cluster Installation)
最常用的场景是快速拉起一个 K8s 集群。
```bash
# 运行一个 K8s 集群，包含单节点 Master
sealos run labring/kubernetes:v1.25.0

# 运行一个高可用集群，指定多个 Master 和 Worker 节点以及 SSH 密码
sealos run labring/kubernetes:v1.25.0 \
     --masters 192.168.0.2,192.168.0.3,192.168.0.4 \
     --nodes 192.168.0.5,192.168.0.6,192.168.0.7 -p [your-ssh-password]
```
除了 K8s 基础镜像，你还可以连同应用一起安装：
```bash
# 同时安装 K8s、Helm 以及 Calico
sealos run labring/kubernetes:v1.25.0 labring/helm:v3.8.2 labring/calico:v3.24.1
```

### 2. 节点管理 (Node Management)
在集群运行后，你可能需要动态增加或删除节点。
```bash
# 增加 Worker 节点
sealos add --nodes 192.168.0.8,192.168.0.9

# 增加 Master 节点
sealos add --masters 192.168.0.10

# 删除节点
sealos delete --nodes 192.168.0.8
sealos delete --masters 192.168.0.10
```

### 3. 集群镜像管理 (Image Management)
Sealos 的命令设计非常贴近 Docker，以下命令用于管理集群镜像：
```bash
# 列出本地镜像
sealos images

# 拉取集群镜像到本地
sealos pull labring/kubernetes:v1.25.0

# 删除本地镜像
sealos rmi labring/kubernetes:v1.25.0

# 查看镜像的元数据信息
sealos inspect labring/kubernetes:v1.25.0

# 基于 Kubefile（类似 Dockerfile）构建自定义集群镜像
sealos build -t my-custom-k8s:v1.0 .
```

### 4. 远程命令与运维 (Remote & Utils)
Sealos 内置了方便的工具在集群节点间执行命令或传文件。
```bash
# 在所有集群节点上执行 shell 命令
sealos exec "cat /etc/hosts"

# 将本地文件复制到所有节点
sealos scp local-file.txt /remote/path

# 重置/清理集群（极其危险，会删除整个 K8s 集群及数据）
sealos reset
```

### 5. 配置文件驱动 (Clusterfile)
对于复杂的集群配置，可以使用 YAML 文件（即 `Clusterfile`）来定义和部署。
```bash
# 通过 Clusterfile 创建或更新集群
sealos apply -f Clusterfile
```

### 获取更多帮助
如果在输入命令时遇到疑惑，Sealos 提供了完善的帮助文档：
```bash
# 查看全局帮助
sealos --help

# 查看特定命令的帮助，例如 run 命令的可用参数
sealos run --help
```

**快速上手建议**：如果你只是想快速体验一下，准备一台干净的 Linux 服务器，执行 `sealos run labring/kubernetes:v1.25.0`（可替换为需要的版本号），几分钟后你就会得到一个单节点的 Kubernetes 集群了。

### 基础登录命令

```bash
sealos login -u <username> -p <password> <registry-url>
```

**参数说明：**
*   `-u` 或 `--username`: 私有仓库的用户名
*   `-p` 或 `--password`: 私有仓库的密码
*   `<registry-url>`: 私有仓库的地址（例如 `registry.cn-hangzhou.aliyuncs.com` 或你自建的 `192.168.1.100:5000`）

**示例：**
```bash
sealos login -u admin -p my_secure_password harbor.mycompany.com
```

---

### Sealos Hub (私有云环境) 特殊登录

如果你是通过 Sealos 搭建了 K8s 集群，并且安装了内置的私有仓库（Sealos Hub），默认的登录方式如下：

```bash
# 默认用户名为 admin，默认密码为 passw0rd
sealos login -u admin -p passw0rd <第一个Master节点的IP>:5000
```
*(注意：如果你在运行时修改了默认密码，请使用你设置的密码)*

### 注意事项：非 HTTPS 仓库 (Insecure Registry)
如果你的私有仓库没有配置 HTTPS 证书（仅支持 HTTP），直接 `login` 可能会报错 `server gave HTTP response to HTTPS client`。
由于 Sealos 在底层兼容 / 使用了 Docker 或 Containerd 等容器运行时引擎，遇到这种情况你需要：

1. **如果是 Docker 引擎**：编辑 `/etc/docker/daemon.json`，添加 `insecure-registries` 配置：
   ```json
   {
     "insecure-registries": ["192.168.1.100:5000"]
   }
   ```
   然后重启 Docker (`systemctl restart docker`)。
2. **如果是 Containerd 引擎**：Sealos 会尝试自动处理，或者你可以修改 `/etc/containerd/config.toml` 文件绕过证书验证。



sealos login -u ****** -p ****** registry.cn-hangzhou.aliyuncs.com

sealos pull registry.cn-hangzhou.aliyuncs.com/easymanager/node-feature-discovery:v0.16.3