# Marketplace 测试

执行 `make test-setup` 按 requirements-test.txt 准备独立 Python 3.12 环境，再执行 `make test`。
全套包含 model-fit 的 unittest 自测控制和安装器集成场景，两个命令都必须成功。

使用合成数据、本机回环 HTTP，以及适用路径的真实 Policy/审计包装；安装器使用临时假 Claude，
不会向操作者客户端安装插件。不调用真实模型或 VMware 后端，自测通过不代表模型得分或 UAT 通过。
真实模型对比、客户端/真机验收单独授权和配置。

测试不隐式装依赖；记录源码 HEAD/diff、实际解释器/包身份、完整日志和最终退出码。
更新依赖输入 requirements-test.in 后须重生成 requirements-test.txt。
[英文正本](TESTING.md)。

依赖锁需覆盖 Python 3.10+ 矩阵，使用 `uv pip compile --universal --python-version 3.10 requirements-test.in -o requirements-test.txt` 重生成。
