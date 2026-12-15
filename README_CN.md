# FailureAtlas · 失效图谱

**发现模型在哪里失效，理解失效原因，保留可复核的证据。**

面向数学反例、算法可靠性与实证模型失效分析的开源科研工作台。将实验执行、错例定位、版本对照、机制分析和科研证据归档整合在同一个双语应用中。

**[打开在线科研工作台](https://lucian668.github.io/FailureAtlas/studio/)** · [English](README.md) · [文档索引](docs/README.md) · [更新日志](CHANGELOG.md)

[![CI](https://github.com/Lucian668/FailureAtlas/actions/workflows/ci.yml/badge.svg)](https://github.com/Lucian668/FailureAtlas/actions/workflows/ci.yml)
[![Pages](https://github.com/Lucian668/FailureAtlas/actions/workflows/deploy.yml/badge.svg)](https://github.com/Lucian668/FailureAtlas/actions/workflows/deploy.yml)

## 核心工作空间

| 工作空间 | 科研任务 |
| --- | --- |
| [科研 Notebook](https://lucian668.github.io/FailureAtlas/studio/#notebook) | 共享数据、文字、LaTeX、代码与科学图表；实验归档、指标差异对照与可复算 SVG 图表、LaTeX 表格导出。 |
| [数据诊断](https://lucian668.github.io/FailureAtlas/studio/#data) | 发现高误差子群；定位修好、新增与持续失败的样本；共同支持集上的跨域错误差距分解及逐单元剔除稳健性检验。 |
| [预测模型修复](https://lucian668.github.io/FailureAtlas/studio/#correction) | 冻结发现规则、拟合有界校正，在最终测试集进行配对或分组 Bootstrap 审计。 |
| [代码测试](https://lucian668.github.io/FailureAtlas/studio/#code) | 运行可信 JS、TS、Python，进行期望输出与参考实现差分测试、压力测试及受限反例缩减。 |
| [失效认证与修复](https://lucian668.github.io/FailureAtlas/studio/#repair) | 对支持的二次模型探索可靠区域、严格成本界与可行干预。 |
| [我的项目](https://lucian668.github.io/FailureAtlas/studio/#projects) | 在项目驾驶舱查看研究问题、判据、运行历史与证据缺口，追踪证据关系、恢复历史实验并导出可校验的证据包。 |

[实验资源库](https://lucian668.github.io/FailureAtlas/index.html#directory)保留数值分析、优化、统计、有限数学反例、动力系统、机器学习鲁棒性与机理图谱。

## 科研工作流程

```mermaid
flowchart LR
    A[冻结评价队列与判据] --> B[运行或导入预测]
    B --> C[定位失败样本]
    C --> D[比较竞争性解释]
    D --> E[验证或保留负结果]
    E --> F[证据归档]
```

首次使用可创建项目，在数据诊断中载入**合成示例**，归档报告，再从“我的项目”恢复。使用自有数据时，请参考[输入格式与研究协议](docs/README.md)。

## 本地运行

建议 Python 3.10+、Node.js 22。核心 Python 参考实验仅依赖标准库。

```bash
git clone https://github.com/Lucian668/FailureAtlas.git
cd FailureAtlas
npm install --ignore-scripts
npm run runtime:build
python -m failureatlas build
python -m http.server --directory website 8000
```

打开 <http://localhost:8000/studio/>，顶部可切换中英文。浏览器 Python 首次运行需要加载固定版本 Pyodide。

```bash
python -m failureatlas list
python -m failureatlas run FA-NUM-0001 --value 1.2
python -m unittest discover -s tests -v
node --test tests/*.cjs
python -m failureatlas verify
```

## 证据规范与使用边界

- 项目保存在浏览器本地；清除站点数据前请导出备份，分享前检查输入数据中的敏感信息。
- 导入报告不会自动执行代码；仅执行可信代码，浏览器隔离不等同生产级安全沙箱。
- 报告复算、历史输出、有限搜索认证及独立实证复现属于不同证据等级。
- 查看结果前冻结队列、支持门槛与评价判据；描述性分解和权重敏感性不代表因果关系或统计显著性。
- 合成示例用于解释方法及界面，不是实际模型性能基准。数学认证仅适用于已支持的模型族。

## 开发与贡献

[文档索引](docs/README.md) · [路线图](ROADMAP.md) · [贡献指南](CONTRIBUTING.md) · [GitHub Releases](https://github.com/Lucian668/FailureAtlas/releases)

`failureatlas/`：Python 参考引擎与 CLI；`website/`：网页工作台；`schemas/`：版本化协议；`tests/`：回归测试；`.github/workflows/`：持续集成与线上验收。

Apache-2.0 开源许可，详见 [LICENSE](LICENSE)。外部数据集保留各自许可。
