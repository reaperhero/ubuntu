# Maven 常用命令

本文档整理 Java 项目中常见的 Maven 命令，适合作为日常开发速查。

## 1. 查看 Maven 版本

```bash
mvn -v
```

## 2. 清理项目

删除 `target` 目录：

```bash
mvn clean
```

## 3. 编译项目

只编译源码，不执行测试：

```bash
mvn compile
```

编译测试代码：

```bash
mvn test-compile
```

## 4. 执行测试

运行全部测试：

```bash
mvn test
```

运行指定测试类：

```bash
mvn -Dtest=UserServiceTest test
```

运行指定测试方法：

```bash
mvn -Dtest=UserServiceTest#testCreateUser test
```



## 5. 打包项目

普通打包：

```bash
mvn package
```

打包并跳过测试：

```bash
mvn clean package -DskipTests
```

按指定环境打包：

```bash
mvn clean package -Pprod -DskipTests
```

会使用本地依赖
```
mvn clean package -Pprod -DskipTests
```

会使用远端maven仓库
```
mvn -U clean package -Pprod -DskipTests
```


## 6. 安装到本地仓库

将构建产物安装到本地 Maven 仓库：

```bash
mvn clean install
```

## 7. 部署到远程仓库

通常用于发布到公司私服或 Nexus：

```bash
mvn clean deploy
```

## 8. 查看依赖

查看完整依赖树：

```bash
mvn dependency:tree
```

只看某个依赖：

```bash
mvn dependency:tree -Dincludes=org.springframework
```

查看依赖列表：

```bash
mvn dependency:list
```

## 9. 下载源码和文档

下载依赖源码：

```bash
mvn dependency:sources
```

下载依赖文档：

```bash
mvn dependency:resolve -Dclassifier=javadoc
```

## 10. 分析依赖问题

检查未使用或缺失的依赖：

```bash
mvn dependency:analyze
```

## 11. 查看生效配置

查看最终生效的 `pom`：

```bash
mvn help:effective-pom
```

查看生效的 settings：

```bash
mvn help:effective-settings
```

查看当前项目坐标：

```bash
mvn help:evaluate -Dexpression=project.groupId -q -DforceStdout
mvn help:evaluate -Dexpression=project.artifactId -q -DforceStdout
mvn help:evaluate -Dexpression=project.version -q -DforceStdout
```

## 12. 多模块项目

构建指定模块：

```bash
mvn -pl user-service clean package
```

构建指定模块及其依赖模块：

```bash
mvn -pl user-service -am clean package
```

从某个模块继续构建：

```bash
mvn -rf :user-service
```

## 13. 常见 Profile 用法

查看可用 profile：

```bash
mvn help:all-profiles
```

启用单个 profile：

```bash
mvn clean package -Pdev
```

启用多个 profile：

```bash
mvn clean package -Pdev,swagger
```

## 14. 跳过检查类插件

跳过单元测试：

```bash
mvn clean install -DskipTests
```

跳过 Checkstyle：

```bash
mvn clean install -Dcheckstyle.skip=true
```

跳过 SpotBugs：

```bash
mvn clean install -Dspotbugs.skip=true
```

跳过 JaCoCo：

```bash
mvn clean install -Djacoco.skip=true
```

## 15. 常见组合命令

本地开发常用：

```bash
mvn clean compile
```

本地验证常用：

```bash
mvn clean test
```

生产环境打包常用：

```bash
mvn clean package -Pprod -DskipTests
```

排查依赖冲突常用：

```bash
mvn dependency:tree
```

发布前完整构建：

```bash
mvn clean install
```

## 16. 补充说明

- `-DskipTests`：跳过测试执行，但仍会编译测试代码。
- `-Dmaven.test.skip=true`：跳过测试编译和测试执行。
- `-Pxxx`：启用指定的 Maven Profile。
- `-pl`：只构建指定模块。
- `-am`：同时构建当前模块依赖的上游模块。
- `-rf`：从失败模块继续恢复构建。





其他tips

查看本地文件源码信息
javap -classpath alert-api-acos-4.3-SNAPSHOT.jar com.dtsre.alert.enums.NotifyType 

mvn dependency:copy \
  -Dartifact=com.dtsre:alert-api:acos-4.3.2-SNAPSHOT \
  -DoutputDirectory=. \
  -Dmdep.stripVersion=false \
  -Dtransitive=false
然后使用上面的命令也可以检查源码