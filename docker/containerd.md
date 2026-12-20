# containerd 教程

containerd 是一个符合 OCI 标准的容器运行时，负责镜像拉取、存储、容器生命周期和运行任务管理。Docker 也可以使用 containerd；Kubernetes 则可通过 CRI 插件直接使用它。

本文以 Ubuntu 为例。命令需要 root 权限，或在命令前加 `sudo`。

## 1. 安装并启动

Ubuntu 软件源提供了 `containerd`：

```bash
sudo apt update
sudo apt install -y containerd
sudo systemctl enable --now containerd
sudo systemctl status containerd --no-pager
containerd --version
```

若安装完成后服务未能启动，先查看日志：

```bash
journalctl -u containerd -n 100 --no-pager
```

默认 Unix Socket 是：

```text
/run/containerd/containerd.sock
```

## 2. 生成并调整配置

containerd 的主配置文件是 `/etc/containerd/config.toml`。安装后建议显式生成一份默认配置，方便后续维护：

```bash
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml >/dev/null
```

如果 containerd 用于 Kubernetes，kubelet 与运行时应统一使用 systemd cgroup 驱动。编辑 `/etc/containerd/config.toml`，将 runc 配置中的 `SystemdCgroup` 改为 `true`：

```toml
[plugins.'io.containerd.grpc.v1.cri'.containerd.runtimes.runc.options]
  SystemdCgroup = true
```

不同 containerd 版本的插件配置层级可能不同。修改前可先确认版本和有效配置：

```bash
containerd --version
sudo containerd config dump
```

修改后重启并检查 CRI 插件：

```bash
sudo systemctl restart containerd
sudo ctr plugins ls | grep -E 'io.containerd.grpc.v1.cri|TYPE'
```

CRI 插件状态应为 `ok`。若没有 `ok`，查看服务日志并确认配置 TOML 语法正确。

## 3. 常用客户端：ctr、nerdctl、crictl

`containerd` 本身是后台服务，日常操作通常使用客户端：

| 工具 | 适用场景 | 特点 |
| --- | --- | --- |
| `ctr` | 排错、验证 containerd | 官方低层客户端，参数较多 |
| `nerdctl` | 日常手工管理容器 | Docker 风格命令，需另行安装 |
| `crictl` | Kubernetes 节点排错 | 通过 CRI 查看 Pod 和容器 |

下面的示例使用 `ctr`，其默认 namespace 是 `default`。Kubernetes 创建的容器通常在 `k8s.io` namespace，因此排查节点问题时必须带上 `-n k8s.io`。

```bash
# 查看 namespace
sudo ctr namespaces list

# 查看 Kubernetes 运行时中的镜像和容器
sudo ctr -n k8s.io images list
sudo ctr -n k8s.io containers list
sudo ctr -n k8s.io tasks list
```

## 4. 使用 ctr 拉取、运行与清理容器

拉取镜像时建议指定平台，避免在多架构机器上拉到错误镜像：

```bash
sudo ctr images pull --platform linux/amd64 docker.io/library/nginx:alpine
sudo ctr images list
```

启动交互式 BusyBox 容器：

```bash
sudo ctr run --rm -t docker.io/library/busybox:latest demo-busybox sh
```

其中第一个名称是镜像引用，`demo-busybox` 是容器 ID。`--rm` 会在退出后移除 task 和 container。

启动一个后台 Nginx task：

```bash
sudo ctr run -d docker.io/library/nginx:alpine demo-nginx
sudo ctr tasks list
sudo ctr tasks kill demo-nginx
sudo ctr tasks delete demo-nginx
sudo ctr containers delete demo-nginx
```

containerd 将“容器定义”和实际运行的“task”分开管理。因此停止后台容器时，通常依次执行 `tasks kill`、`tasks delete`、`containers delete`。

清理不再使用的镜像：

```bash
sudo ctr images remove docker.io/library/nginx:alpine
```

## 5. 使用 nerdctl（更接近 Docker）

`nerdctl` 是 containerd 的 Docker 风格命令行工具。安装完成后可使用下面的方式管理容器：

```bash
sudo nerdctl pull nginx:alpine
sudo nerdctl run -d --name web -p 8080:80 nginx:alpine
sudo nerdctl ps
curl http://127.0.0.1:8080
sudo nerdctl logs web
sudo nerdctl rm -f web
```

Rootless 模式、Compose 和 BuildKit 等功能请以 nerdctl 所用版本的官方文档为准；生产环境需同时评估镜像仓库、网络插件、存储驱动和权限策略。

## 6. 配置私有仓库或镜像加速

containerd 的 CRI 镜像仓库配置位于 `/etc/containerd/certs.d`。以下示例为 `registry.example.com` 指定一个镜像源：

```bash
sudo mkdir -p /etc/containerd/certs.d/registry.example.com
sudo tee /etc/containerd/certs.d/registry.example.com/hosts.toml >/dev/null <<'EOF'
server = "https://registry.example.com"

[host."https://mirror.example.com"]
  capabilities = ["pull", "resolve"]
EOF
sudo systemctl restart containerd
```

将示例地址替换为实际仓库或受信任的镜像站。若使用私有 CA，请在对应目录中放置 CA 证书，并按仓库要求配置认证；不要为了绕过证书错误而在生产环境关闭 TLS 校验。

## 7. Kubernetes 对接与排错

在 kubeadm 初始化或加入节点前，确认：

```bash
sudo systemctl is-active containerd
sudo ctr plugins ls | grep 'io.containerd.grpc.v1.cri'
```

kubelet 常用的运行时 endpoint：

```text
unix:///run/containerd/containerd.sock
```

通过 `crictl` 查看 Kubernetes 工作负载：

```bash
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock ps -a
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock images
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock pods
```

常见问题：

1. `ctr images list` 没有看到 Kubernetes 镜像：检查 namespace，使用 `sudo ctr -n k8s.io images list`。
2. kubelet 报 cgroup 驱动不一致：确认 kubelet 和 containerd 都使用 `systemd`，并重启 containerd 与 kubelet。
3. 拉取镜像超时：检查节点 DNS、代理、仓库连通性和 `/etc/containerd/certs.d` 配置。
4. CRI 插件未启动：查看 `journalctl -u containerd`，重点检查 `/etc/containerd/config.toml` 是否存在版本不兼容或语法错误。

## 8. 卸载前的注意事项

containerd 数据默认位于 `/var/lib/containerd`，运行时状态位于 `/run/containerd`。在 Kubernetes 节点上删除这些目录会破坏本机镜像缓存和容器状态；确认节点已排空、业务已迁移后再处理。

```bash
sudo systemctl disable --now containerd
sudo apt remove containerd
```

卸载软件包不会必然删除所有运行时数据。是否清理 `/var/lib/containerd` 应根据节点用途和数据保留要求单独决定。
