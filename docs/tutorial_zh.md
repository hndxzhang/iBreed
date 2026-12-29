# iBreed（育见 v1.0）网页版中文详细使用教程

本教程面向零代码背景的育种家与科研人员，演示如何无需安装任何 R/Python 软件包，直接在浏览器完成从数据入库、多组学分析、基因组选择（GS）到 AI 智能体辅助决策的完整育种流程。

- **在线平台入口：** <http://ibreed.duckdns.org>
- **三大水稻基准案例详解：** [benchmark_results/BENCHMARK_CASES_zh.md](../benchmark_results/BENCHMARK_CASES_zh.md)
- **配套中文演示视频：** [点击查看 demo_video/iBreed_Web_Demo_ZH.mp4](../demo_video/iBreed_Web_Demo_ZH.mp4)
- **配套示例测试数据：** [test_data/](../test_data/README.md)

---

## 第一步：访问平台、切换简体中文与进入工作区

1. 打开浏览器访问 <http://ibreed.duckdns.org>。
2. 点击右上角语言按钮切换为 **`简体中文`**，也可根据使用习惯在顶部栏切换日间/夜间主题或调整字号（`T Aa`）。
3. 已有账号的研究人员可直接登录；首次访问或体验用户可直接点击登录框下方的 **`预览模式`** 按钮快速进入完整工作台浏览 10 大模块。

![中文登录页与预览模式入口](assets/shots/01_landing_zh.png)

进入首页后，顶部实时显示 **`计算节点在线`** 状态指示灯，主界面清晰列出十大科研模块导航与快速入口卡片：

![育见中文首页工作台](assets/shots/02_home_zh.png)

---

## 第二步：在「数据中心」上传多作物数据并自动校验倍性

进入左侧栏 **`数据中心`**（可直接使用本仓库 `test_data/` 中的大麦、玉米、田间试验或四倍体马铃薯 `MASPOT_first12.vcf` 测试文件）：
- 支持 `CSV`、`TSV`、`XLSX`、`HapMap` 与 `VCF / VCF.GZ` 格式自动识别；
- 入库时自动计算不可变 **SHA-256 哈希摘要**，强制显式声明作物倍性（如二倍体 `2×` 或四倍体 `4×`）与等位基因剂量编码；
- 通过隔离的 `bcftools` Worker 将 VCF 转为精确等位基因剂量矩阵，并通过 5 条非覆盖投影流安全推送至下游分析模块。

![数据中心工作区](assets/shots/03_data_center_zh.png)

---

## 第三步：种质资源、表型分析与多组学关联/基因挖掘

依次在左侧栏进入以下模块，无需任何代码即可完成分析与出版级矢量图导出：
- **种质资源**：浏览系谱关系图（Kosaraju 自动检环）、计算加性 **A** / 多倍体校正 VanRaden **G** / 一步法 **H** 矩阵，并运行 MGIDI 多性状选择指数评价。

![种质资源模块](assets/shots/04_germplasm_zh.png)

- **基因组分析**：开展 SNP 标记质控（缺失率、MAF 过滤）、群体结构 PCA、亲缘矩阵、成对连锁不平衡（LD）衰减与线性 GWAS（自动生成曼哈顿图与 QQ 图）。

![基因组分析模块](assets/shots/06_genomics_zh.png)

- **基因挖掘**：将显著 QTL / GWAS 区间一键交由 `bioframe` 与 `gffutils` 映射至 GFF3 基因注释模型，完成超几何富集分析（ORA）与 UTR/外显子/内含子基因结构可视化。

![基因挖掘模块](assets/shots/07_gene_discovery_zh.png)

---

## 第四步：在「基因组选择（GS）」模块运行 33 种 R/Python 模型

进入 **`基因组选择`** 模块，平台统一集成了 12 个 R 引擎（如 `rrBLUP`、`GBLUP`、`Sommer`、`BayesA/B/C`、`BL`、`BRR`、`RKHS` 等）与 21 个 Python 引擎（如 `Ridge`、`XGBoost`、`LightGBM`、`CatBoost`、深度神经网络与图神经网络等）：
- 在网页端直接完成数据准备、建模前筛选、训练内填补与混合模型 GWAS（`rrBLUP::GWAS`）；
- 所有预处理与缺失填补严格限制在训练折内部拟合，平台分别呈现 `protected_OOF`、5 折嵌套 OOF 与 `native_holdout` 验证指标，杜绝数据泄露；
- 支持加载平台内置 **`隔离式 DEMO 沙盒`** 一键体验真实 Worker 计算过程。

![基因组选择模块](assets/shots/08_genomic_selection_zh.png)

---

## 第五步：育种设计与「育种决策」多性状亲本推荐

进入 **`育种决策`** 与 **`育种设计`** 模块，可基于 GEBV 与多性状表型开展：
- 权重百分位综合排序与性状权重敏感性分析；
- 利用精确 HiGHS 混合整数线性规划（MILP）求解多样性约束亲本组合（限制近交亲缘阈值 `G_ij <= tau`），确保在提升遗传增益的同时维持育种群体遗传多样性。

![育种决策模块](assets/shots/09_breeding_decision_zh.png)

---

## 第六步：使用「Breeding Agent（育种 AI 智能体）」辅助科研与流程规划

点击左侧栏 **`Breeding Agent`** 进入平台特色的 AI 科研助手：
1. **BYOK 模型接入**：在右上角或设置中配置兼容 OpenAI 协议的模型密钥（密钥仅保存在本地浏览器并通过请求内存 `ContextVar` 临时透传，不落库不写日志）。
2. **领域提示词保障科学严谨**：智能体内置 13 套育种领域提示词规范，能准确区分 REF/ALT 与 MAF、LD 窗口与精细定位可信集、GEBV 与配合力等专业边界。
3. **三分支安全协同与人工审批**：上传文件仅在本地解析生成脱敏元数据摘要，智能体通过只读 SQLite 预检输出结构化分析计划（DAG）和工具就绪状态，经用户人工核对哈希与参数点击确认后，方由后台隔离 Worker 执行计算并生成总结。

![育种 AI 智能体工作区](assets/shots/10_breeding_agent_zh.png)
