# FailureAtlas · 失效图谱

探索定理、算法与模型的适用边界。通过可以运行、复算和交互探索的实验，理解一个方法为什么有效，以及何时会失效。

首版实现 8 个实验、187 个离散参数配置及 400 个二维欧拉稳定性网格点。全部由 Python 标准库计算生成，网站直接读取结果，无服务器计算依赖。初版仅覆盖数值分析、优化和统计三个领域。

## Stage 21：共享 Python 计算内核

在科研 Notebook 中启用“Python 单元共享变量”，按顺序主动运行 Python 单元。所选数据通过 `fa_asset_text` 和标准输入传入。重置、切换项目、超时、取消及错误均销毁会话；快照不保存实时变量。仅运行可信代码。首次运行需下载 Pyodide。本地浏览器测试使用模拟运行时，真实 Python 集成由独立 CI 测试验证。[详情](docs/stage-21-report.md)。

## 科学可视化（Stage 20）

在[科研 Notebook](https://lucian668.github.io/FailureAtlas/studio/#notebook)内复用数据资产，构建直方图、散点图、分组箱线图与 Pearson 相关性热图；点击图形查看样本证据，导出 SVG 与计算 JSON。数据预览支持搜索、升序排序、分页与筛选 CSV 导出。[方法与限制](docs/stage-20-report.md)。

## 科研 Notebook（Stage 19）

[打开 Notebook](https://lucian668.github.io/FailureAtlas/studio/#notebook)。创建示例项目或一次上传 CSV/TSV，复用于代码单元、数值分布图、数据诊断及预测修复。显式保存含文字、LaTeX 源码、代码、资产引用及运行记录的快照，支持 Markdown 导出。已审核公式模板可渲染为 MathML；每个代码单元在独立 Worker 中运行，不共享内核状态。三分区数据进入诊断时排除最终测试，拟合集映射为验证集；预测修复接收原始数据。[开发协议与验收](docs/stage-19-report.md)。

## 统计可靠性审计（Stage 18）

进入[预测模型修复](https://lucian668.github.io/FailureAtlas/studio/#correction)，冻结方案、揭示最终测试后运行统计审计。支持配对行重采样、完整分组 Bootstrap、四项预设对照、可选 Bonferroni 百分位区间、森林图与分布联动、JSON/CSV 导出及项目归档。详见[方法、实验与限制](docs/stage-18-report.md)。

## Stage 17：预测模型修复

[进入预测修复](https://lucian668.github.io/FailureAtlas/studio/#correction)。上传含 `discovery`、`fit`、`test` 显式分区的 CSV/TSV，支持检查分组标识跨区泄漏；预设干预上限，在发现集冻结规则，在拟合集估计有界中位残差，最后揭示独立测试结果。比较不修复、全局校正及局部校正，查看误差增大样本、联动 ECDF，导出并归档证据。流程隔离不等于密码学盲测，已观察的测试集不能用于再次选参。[研究协议与验收](docs/stage-17-report.md)。

## Stage 16：可认证的最小失效修复

[进入 Repair Studio](https://lucian668.github.io/FailureAtlas/studio/#repair)。定义或导入二次判别模型，设置变量干预权重、锁定约束与可靠裕度；通过精确区间分支定界获得连续最优成本下界及实际可行见证上界。可交互截面、收敛图与变量干预方案联动，支持证据导出、独立复算与项目归档。未找到见证不等于不可行。详见 [Stage 16 报告](docs/stage-16-report.md)。

## Stage 15：模型失效数据诊断

[进入 Data Studio](https://lucian668.github.io/FailureAtlas/studio/#data)。上传含真实值、预测值和解释变量的 CSV/TSV，设置发现集与验证集，在发现集上搜索高误差子群，将冻结规则应用于验证集，并查看联动散点、子群与补集误差、最差样本及导出证据。结果可保存至科研项目并恢复。时序或分组数据建议使用显式 `discovery` / `validation` 分区列。内置示例为合成数据，正超额误差仅是描述性结果，不代表统计显著性或因果。详见 [Stage 15 验收报告](docs/stage-15-report.md)。

```sh
python -m failureatlas.data_audit --verify examples/data/synthetic-audit.json
```

## Stage 13：统一科研工作空间与代码测试

[进入统一工作台](https://lucian668.github.io/FailureAtlas/studio/)。普通首页访问自动进入 Studio；旧实验深链接及 `?legacy=1` 保留。新增 JavaScript、TypeScript 实时测试与 Python 预览：输入或上传源码、文本输入/期望输出、JSON 用例集；执行手工判定或参考实现差分测试，生成固定种子的压力用例，查看联动图表和失败见证，载入失败输入并复测，导出 CSV/JSON。`Ctrl+K` 快速查找工具。

本地 TypeScript 运行时通过 `npm install --ignore-scripts` 与 `npm run runtime:build` 构建，再运行 `python -m http.server --directory website 8000`。Python 预览依赖固定版本 Pyodide CDN，本地尚未验证。仅运行信任的代码；没有生产级沙箱或硬内存限制。详见 [代码测试协议](docs/code-testing-protocol.md) 与 [验收报告](docs/stage-13-report.md)。

## Stage 12：失效认证工作台

从[失效认证工作台](https://lucian668.github.io/FailureAtlas/labs/certify/)输入自己的二次判别模型（2–6维归一化空间）。使用普通区间、中心展开和敏感度分割三种策略，认证可靠与失效区域，检查工作点距非负判别区域的距离上下界，导出完整分区证据、CSV及 LaTeX。输入为受限整数系数，不执行任意代码。详见[算法及验收报告](docs/stage-12-report.md)。实际工程模型需要独立建模、归一化及验证，不能把合成模型结果直接作为安全审批。

```sh
python -m failureatlas.certify --proposal examples/quadratic_margin.json > certificate.json
python -m failureatlas.certify --verify certificate.json
```

## 本地运行

```sh
python -m failureatlas list
python -m failureatlas run FA-NUM-0001 --value 1.2
python -m unittest discover -s tests -v
python -m failureatlas build
python -m failureatlas verify
python -m http.server --directory website 8000
```

浏览器打开 http://localhost:8000。网页的滑块选择预先计算的离散配置；不支持任意参数实时运行。顶部语言选择器支持英文和简体中文即时切换，保留实验、参数和筛选状态；浏览器允许本地存储时会记住语言。导出的 JSON 保留稳定字段与英文源说明。

各实验的失效判据独立定义。Runge 实验采用有限网格误差，不能据此断言严格的一致误差上界。中心差分误差随机器浮点环境变化；精确复算检查针对同环境生成的结果。详细规范见 [实验协议](docs/experiment-protocol.md)。

## 搜索引擎

```sh
python -m failureatlas boundary --lambda 2 --lo .1 --hi 1.8 --grid 13
python -m failureatlas counterexample --coins 1 3 4 --max-amount 100
```

边界搜索先采样，再在预算内细化已发现的异号区间；连续性是区间内存在零点的前提，切触点及隐藏的多次交叉可能遗漏。最小找零反例使用精确动态规划和按金额递增枚举。未找到反例时只报告已检查范围。

[阶段报告](docs/stage-02-report.md)

## 长期建设

参见 [ROADMAP](ROADMAP.md) 和 [贡献指南](CONTRIBUTING.md)。项目接受有数学解释、可复算证据和独立验证的反例或失效实验。

## Stage 03：实时探索实验室

在网站导航中选择“探索实验室”，或访问 `http://localhost:8000/labs/`。新增 Newton 法复平面吸引域、Logistic 分岔与有限时间 Lyapunov 指数，以及支持自定义面额的最小反例工作台。三个实验在浏览器本地实时计算，沿用全站中英文偏好。前两个是新增科学实验，找零工作台是已有 FA-OPT-0002 的扩展；不重复统计实验数量。原 Python 实验协议保持不变。

运行 `node --test tests/test_labs.cjs` 检查计算内核。详见 [Stage 03 验收记录](docs/stage-03-report.md)。

## Stage 04：二维认证失效边界

从首页进入“边界探索”，或访问 `http://localhost:8000/boundaries/`。四叉树按层细化尚未认证的区域，提供欧拉法稳定性与圆形测试边界两个解析模型。使用精确整数极值认证符号严格一致的完整区域，保留未知区域与终止原因。支持中英文切换、评估预算与深度设置、区域检查及 JSON 导出。

```sh
python -m failureatlas.boundary2d --model euler --depth 8 --budget 1025
```

详见 [Stage 04 验收报告](docs/stage-04-report.md)。认证结论限于当前两个解析模型，不适用于任意黑箱函数。

## Stage 05：跨领域失效机制图谱

从首页进入“失效机制图谱”，或访问 `http://localhost:8000/graph/`。当前图谱收录全部十个已有实验、九类数学机理和两类证据局限，共21条经过整理的关联。支持双语检索、节点选择、邻接关系图、关联路径查询和完整 JSON 导出。每条边均有中英文解释及固定源码版本。默认路径只包含机理关联，证据局限关联须主动启用，避免将证据性质相同误解为因果机理相同。详见[图谱协议](docs/graph-protocol.md)与[验收报告](docs/stage-05-report.md)。

## Stage 06：界面重构、LaTeX 与插件 SDK

首页改为四类探索入口：实验目录、实时实验、边界探索、知识图谱。统一纸面式科研视觉、导航、移动端布局与语言偏好，保留旧深链接。公式源文件为 `website/shared/formulas.json`，使用 MathJax 3.2.2 将 LaTeX 编译为原生 MathML 并随站点发布。浏览器运行时不依赖 CDN 或在线字体；实际字形由系统数学字体决定。开发者修改公式后执行 `npm install --ignore-scripts`、`npm run math:build` 和 `npm run math:check`。

新增受信任的 Python 插件 SDK，支持双语清单、显式注册、参数和结果验证、复算一致性检查。运行 `python -m examples.plugin_demo` 查看示例。插件尚未自动接入网站与图谱，不具备不可信代码沙箱。详见 [插件协议](docs/plugin-sdk.md) 和 [Stage 06 验收记录](docs/stage-06-report.md)。

## Stage 07：机器学习鲁棒性专题

从“实时实验”进入机器学习专题（`/labs/ml/`），包含距离集中与两原型 1-NN、分布偏移与捷径选择、置信度校准三个可控总体实验。无需 GPU，浏览器实时计算，Python 独立参考实现可以复算。三个实验均配有双语解释、LaTeX 公式与 JSON 导出。这里研究的是合成总体数学模型，不是实际数据集上的神经网络训练结果。

```sh
python -m failureatlas.ml dimension --d 32
python -m failureatlas.ml shift --train .95 --test .1
python -m failureatlas.ml calibration --scale 2 --temp 2
```

详细推导、数值及限制见 [Stage 07 报告](docs/stage-07-report.md)。

## Stage 08：数学反例发现

从实时实验室进入“数学反例发现”。三个命题覆盖最小度与连通性、欧拉图与 Hamilton 圈、矩阵零乘积的逆序。对指定有限空间按规模及稀疏性有序枚举，或先寻找稠密反例再局部简化。浏览器精确整数计算，提供反例图、矩阵乘积、预算统计、简化轨迹及 JSON 导出；导出记录可用 Python 独立重放。

```sh
python -m failureatlas.counterexamples --claim zero-product --max-n 2 --mode shrink > witness.json
python -m failureatlas.counterexamples --verify witness.json
```

[反例协议](docs/counterexample-protocol.md) · [Stage 08 验收报告](docs/stage-08-report.md)。当前限于三个内置命题及小规模对象，不接受任意数学命题。

## Stage 09：多算法可靠性比较

从实时实验室进入“多算法可靠性比较”（`/labs/compare/`）。显式 Euler、显式中点法、经典 RK4 和隐式 Euler 使用同一个标量衰减方程、终止时刻和 4096 个离散场景；可靠性要求严格渐近稳定且终点绝对误差不超过容限。支持共同/互补可靠相图、单场景检查、成本与覆盖率的 Pareto 比较、JSON 导出。隐式求解成本权重由用户指定，非实测耗时。详见 [Stage 09 报告](docs/stage-09-report.md)。

```sh
python -m failureatlas.compare --a euler --b rk4 --tolerance .01 --solve-cost 4
```

## Stage 10：科研探索工作台

从实时实验入口进入 `http://localhost:8000/labs/research/`。三个内置研究模板支持受限 JSON 提案、预算/容限扫描、预先规定的一致性检查、负结果保留、本地提案日志与独立 Python 复算。可由外部 AI 生成符合协议的提案，但没有接入 LLM API，不执行生成代码，也不会自动发表结论或提交仓库。详见 [科研提案协议](docs/research-protocol.md) 和 [Stage 10 验收报告](docs/stage-10-report.md)。

## Stage 11：统一实验入口与交互式科研工作空间

首页提供全站 17 项实验的统一双语检索，支持机理关键词、学科、证据类型与直达实验；按 `/` 聚焦检索。科研工作台新增参数表单、快捷预设、JSON 文件导入、等距/对数横轴、图表与表格联动、图例开关、CSV 导出及本地档案对照。对照研究通过重放相同模板与扫描序列的提案计算；不自动提交或批准。

第四个科研模板 `highdim-budget` 支持 2–8 维的球面、超平面模型，用精确整数上下界与二进制长边细分认证区域体积。二维截面固定其余坐标，支持实时调整和网格检查；截面与整体体积证据严格分离。详见 [Stage 11 验收报告](docs/stage-11-report.md)。

### 项目化失效发现
在 Studio 新建项目，运行差分测试并归档报告，选择错误答案后缩减整数序列反例。可以将失败见证恢复为测试用例，并比较具有相同输入和期望输出的完整运行报告。项目仅保存在浏览器本地，请定期导出 JSON 备份。详见 [Stage 14 验收报告](docs/stage-14-report.md)。
