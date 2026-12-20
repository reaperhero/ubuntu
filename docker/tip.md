
常见问题


- 拉不动镜像

```
    "registry-mirrors": [
        "https://do.nark.eu.org",
        "https://dc.j8.work",
        "https://docker.m.daocloud.io",
        "https://dockerproxy.com",
        "https://docker.mirrors.ustc.edu.cn",
        "https://docker.nju.edu.cn"
    ]
```




尝试 1：使用 1ms 镜像源
docker pull docker.1ms.run/moby/buildkit:buildx-stable-1
如果成功拉下来了，执行重命名：
docker tag docker.1ms.run/moby/buildkit:buildx-stable-1 moby/buildkit:buildx-stable-1


尝试 2：使用 1Panel 镜像源
docker pull docker.1panel.live/moby/buildkit:buildx-stable-1
如果成功拉下来了，执行重命名：
docker tag docker.1panel.live/moby/buildkit:buildx-stable-1 moby/buildkit:buildx-stable-1


尝试 3：使用 DaoCloud 镜像源
docker pull docker.m.daocloud.io/moby/buildkit:buildx-stable-1
如果成功拉下来了，执行重命名：
docker tag docker.m.daocloud.io/moby/buildkit:buildx-stable-1 moby/buildkit:buildx-stable-1