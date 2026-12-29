# iBreed（育见 v1.0）— 面向零代码全流程作物育种的 AI 智能体辅助平台

[![在线平台](https://img.shields.io/badge/在线访问-ibreed.duckdns.org-0F766E)](http://ibreed.duckdns.org)
[![Docker 部署](https://img.shields.io/badge/容器化部署-Docker%20Compose-2563EB)](#docker-容器化私有部署教程)
[![开源协议](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**iBreed（育见）** 是一个开源、零代码的端到端智慧作物育种 Web 平台。科研人员无需在本地电脑安装配置 R 包、Python 依赖或命令行工具，打开浏览器即可使用覆盖育种全周期的 **10 大核心模块**——包含受 13 套育种领域提示词规范约束的 **BYOK 育种 AI 智能体**，以及数据中心、种质资源、表型分析、基因组分析、基因挖掘、基因组选择（GS）、育种设计、田间试验与育种决策九大科研模块。

- **在线网页地址（免安装直接使用）：** <http://ibreed.duckdns.org>
- **三大公开水稻基准测试案例详解（含数据与每一步流程）：** [benchmark_results/BENCHMARK_CASES_zh.md](benchmark_results/BENCHMARK_CASES_zh.md) | [English](benchmark_results/BENCHMARK_CASES.md)
- **中文图文使用教程（含真实网页截图）：** [docs/tutorial_zh.md](docs/tutorial_zh.md)
- **中文网页完整操作演示视频（MP4）：** [demo_video/iBreed_Web_Demo_ZH.mp4](demo_video/iBreed_Web_Demo_ZH.mp4)
- **多作物测试数据集：** [test_data/](test_data/README.md)
- **可复现基准测试结果与附表：** [benchmark_results/](benchmark_results/README.md)
- **英文主页：** [README.md](README.md)

---

## 一、平台架构与核心亮点

![iBreed 平台软件架构概览](docs/assets/ibreed_github_overview.png)

1. **零代码开箱即用**：所有 R（4.6.2，5 套隔离库树）、Python（3.11，5 套隔离虚拟环境）与 `bcftools`（1.25）均已在服务端 Docker 镜像内锁定并预置，浏览器点选即可完成全流程分析。
2. **十大模块与代表性工具一一对应**：246 项登记操作通过 5 条原子化、非覆盖跨模块投影流无缝衔接，完整记录 SHA-256 数据血缘与 `source_sha256`、`sessionInfo.txt`、`citation.txt`。
3. **育种 AI 智能体（领域提示词 + 三分支架构）**：后端编写 13 套模块化育种提示词规范（区分 REF/ALT 与主次等位基因、LD 窗口与 credible set、GEBV 与配合力、预测能力与预测准确度等专业边界），采用本地数据识别 + 领域问答/DAG 规划 + 只读 SQLite 预检（148 项白名单操作）三分支协作，确保脱敏元数据与人工审批后执行。
4. **33 种源码固定 R/Python GS 引擎与三层验证**：严格训练折内预处理与防泄露验证，在三项水稻公开研究（`Nature Communications` 2011 / 2025、`BMC Genomics` 2025）、真实同源四倍体马铃薯群体（668 份无性系 × 10,545 SNPs）及 38 份多作物验收集上完成验证。

---

## 二、网页版快速上手（无需下载任何软件）

1. 访问 **<http://ibreed.duckdns.org>**。
2. 点击右上角语言菜单切换为 **`简体中文`**，可按需开启 **`日间 / 夜间模式`** 及字体大小调节。
3. 未注册用户可点击登录框下方的 **`预览模式`** 立即浏览全平台 10 大模块；登录后可在各分析模块一键启用 **`隔离式 DEMO 示例沙盒`**，体验真实 Worker 后台计算而不污染正式数据。
4. 完整一步步图文操作请查看 **[中文网页图文教程（docs/tutorial_zh.md）](docs/tutorial_zh.md)** 及 **[网页中文操作演示视频（demo_video/iBreed_Web_Demo_ZH.mp4）](demo_video/iBreed_Web_Demo_ZH.mp4)**。

---

## 三、三大公开水稻基准测试案例（打开主页即见完整图文流程）

下面直接展示 iBreed 全部**三大公开水稻基准测试案例**（以及 **4× 同源四倍体马铃薯**补充验证案例）的数据来源与 DOI、每一步操作流程、核心实测指标与 **7 张分步高清图**。完整逐模型数值表与结构化 JSON 见 **[`benchmark_results/BENCHMARK_CASES_zh.md`](benchmark_results/BENCHMARK_CASES_zh.md)**（[English](benchmark_results/BENCHMARK_CASES.md)）及 **[`benchmark_results/three_rice_benchmarks_summary.json`](benchmark_results/three_rice_benchmarks_summary.json)**：

| 案例 | 任务 | 文献与 DOI | 数据规模 | 核心核验结果 |
| :--- | :--- | :--- | :--- | :--- |
| **案例一** | 群体结构 PCA 与混合模型 GWAS | Zhao *et al.* (2011), *Nat. Commun.* 2: 467 (`10.1038/ncomms1467`) | 413 份 × 36,901 SNPs（PCA）；383 份 × 29,166 有效 SNPs（GWAS） | `PC1 = 34.0%`, `PC2 = 9.9%`（与原文 `\|r\| ≥ 0.99999`）；主峰 `id1024159`（Chr1: 38.11 Mb，紧邻 *SD1*），−log₁₀(*P*) = **6.20**，*λ*<sub>GC</sub> = **0.935**，与官方 *P* 值 *r* = **0.8451** |
| **案例二** | 10 模型 R/Python 基因组选择（GS） | Quesada-Traver *et al.* (2025), *BMC Genomics* 26: 953 (`10.1186/s12864-025-12129-0`，Zenodo `10.5281/zenodo.15348871`) | 开花期 281 份 / 株高 352 份 × 27,232 SNPs | 开花期（每模型 25 折）：平均 *r* **0.3693–0.4274**；株高（5–25 折）：平均 *r* **0.6064–0.6637** |
| **案例三** | 多性状 QTL 区间映射、基因结构与 GO/KEGG 富集 | Yang *et al.* (2025), *Nat. Commun.* 16: 3171 (`10.1038/s41467-025-58081-1`) | 156 个多性状 QTL 区间 + 55,801 个 MSU7 基因 | **12,898 / 12,898** 对 QTL–基因 100% 精确匹配（**10,060** 独立基因，**0.938 s**）；`qGW10-2`/`qGL11-1` **7/7** 候选全召回；`gffutils` **124/124**（**0.203 s**）；**3** 个 FDR *q* < 0.05 GO 条目（**0.110 s**） |
| **补充（4×）** | 同源四倍体马铃薯基因组选择 | Selga *et al.* (2022), *Theor. Appl. Genet.* (`10.1007/s00122-022-04065-4`) | Mosslunda：**668 / 669** 份 × **10,545** SNPs（`0–4` 剂量） | `TW` **0.7338–0.7515**；`TN` **0.7088–0.7275**；`ATW` **0.3803–0.4228**；`AGHmatrix` 4× **G** 最大对称误差 **0.0** |

### 案例一：群体结构 PCA 与混合模型 GWAS（Zhao *et al.*, 2011）

- **数据来源与规模：** 水稻多样性群体 RDP1（`10.1038/ncomms1467`）—— `sativas413.ped`（**413** 份材料 × **36,901** SNPs，6 大亚群：`TRJ` 97、`TEJ` 96、`IND` 87、`ADMIX` 62、`AUS` 57、`AROMATIC` 14）+ `Rice_GWAS_Delivery/` 株高表型子集（**383** 份 × **36,901** SNPs）+ 官方参考文件 `MixedModel_Pval_all.txt` / `Naive_Pval_all.txt`。
- **iBreed 每一步流程：** **Step 1（数据中心）** 登记二倍体（`2×`）`0/1/2` 编码基因型、表型与图谱并生成 SHA-256 校验值 → **Step 2（标记质控）** 位点均值填补缺失并按 `MAF >= 0.01` 过滤（保留 **29,166** 个有效 SNP） → **Step 3（群体 PCA）** 标准化 SVD（**2.96 s**），`PC1 = 34.0%`、`PC2 = 9.9%`（原文 `34.3% / 9.8%`，`|r| = 1.00000 / 0.99999`） → **Step 4（Q+K LMM vs Naive OLS）** 构建 VanRaden 亲缘矩阵 **K** + 前 4 主成分 **Q** 执行 REML LMM（**0.30 s**，`h² = 0.781`，`λ_GC = 0.935`），精准检出 **`id1024159`**（Chr1: `38.11 Mb`，紧邻 *SD1* `~38.38 Mb`，`−log₁₀P = 6.20`，高于 Bonferroni 阈值 `5.868`；与官方 *P* 值相关性 `r = 0.8451`），有效抑制 Naive OLS 假阳性膨胀（`30.28`）。

![案例一 Step 3：群体结构 PCA](docs/assets/benchmarks/case1_step1_pca_structure.png)

![案例一 Step 4：GWAS 曼哈顿图与 QQ 对比](docs/assets/benchmarks/case1_step2_gwas_manhattan_qq.png)

### 案例二：跨语言多模型基因组选择（EasyGeSe 水稻 v3，Quesada-Traver *et al.*, 2025）

- **数据来源与规模：** EasyGeSe 水稻 v3（`10.1186/s12864-025-12129-0`，Zenodo `10.5281/zenodo.15348871`）—— 开花期 `Flowering_time_at_Faridpur`（**281** 份 × **27,232** SNPs）与株高 `Plant_height`（**352** 份 × **27,232** SNPs）。
- **iBreed 每一步流程：** **Step 1（数据中心）** SHA-256 登记与样本 ID 交集对齐 → **Step 2（防泄露预处理）** 中心化、标准化与缺失填补严格限制在训练折内拟合 → **Step 3（交叉验证划分）** 共享 5 重复 × 5 折划分（开花期 10 模型均完成 **25/25 折**；株高按实际缓存如实标注 **5 / 15 / 25 折**） → **Step 4（10 个 R/Python 引擎）** 涵盖参数模型（`GBLUP`、`BRR`、`BL`、`BayesA/B/C`）、半参数（`RKHS`）与树模型集成（`RF`、`LightGBM`、`XGBoost`）。
- **核心结论：** 开花期均值 *r* = **0.3693–0.4274**（`XGBoost` 最高），株高均值 *r* = **0.6064–0.6637**（`XGBoost` 最高）。核方法单折耗时仅 **0.02–0.04 s**，树模型 **0.23–4.45 s**，贝叶斯 MCMC **11.77–25.44 s**。完整 10 模型数值明细见 [`BENCHMARK_CASES_zh.md`](benchmark_results/BENCHMARK_CASES_zh.md#24-实测折外预测结果--开花期-flowering_time_at_faridpurn--281-m--27232)。

![案例二 Step 4：多模型 GS 精度对比](docs/assets/benchmarks/case2_step1_gs_accuracy.png)

![案例二 Step 4：耗时扩展与单折计算性能](docs/assets/benchmarks/case2_step2_runtime_scaling.png)

### 案例三：多性状 QTL 区间映射、基因结构重建与 GO/KEGG 富集（Yang *et al.*, 2025）

- **数据来源与规模：** `10.1038/s41467-025-58081-1` —— **156** 个水稻多性状 QTL 区间（0-based 半开区间，覆盖 `GL` 51、`TGW` 51、`GW` 32、`PH` 17、`DTH` 4、`PN` 1，共 **35** 个多效性热点）+ **55,801** 个 MSU7 GFF3 基因模型 + GO（`41,716` 行 / `1,712` 项）与 KEGG（`4,626` 行 / `118` 项）映射表。
- **iBreed 每一步流程：** **Step 1（数据中心）** 统一 `Chr1–Chr12` 坐标体系 → **Step 2（`bioframe 0.7.2`）** 两层重叠映射：Tier 1 领衔窗口（`124/124` 全命中，**0.656 s**，`qGW10-2` 与 `qGL11-1` **7/7** 候选全召回）及 Tier 2 全基因组（`156 × 55,801` → **12,898 / 12,898** 对 100% 精确匹配，**10,060** 个独立基因，0 缺失 0 多余，**0.938 s**） → **Step 3（`gffutils 0.13`）** SQLite 索引（`124/124` 命中，**0.203 s**），重建 *GW10.2*（`LOC_Os10g37640`, Chr10 `−`, **5** CDS）与 *GL11*（`LOC_Os11g05930`, Chr11 `+`, **8** CDS） → **Step 4（`SciPy` vs R `phyper`）** 超几何 ORA（**0.110 s**），检出 **3** 个 FDR *q* < 0.05 显著 GO 条目（`GO:0035556` *q* = `0.00775`、`GO:0009733` *q* = `0.0164`、`GO:0003677` *q* = `0.0164`）。

![案例三 Step 2：QTL 分布与重叠统计](docs/assets/benchmarks/case3_step1_qtl_distribution.png)

![案例三 Steps 3–4：基因结构重建与 GO ORA](docs/assets/benchmarks/case3_step2_gene_structure_ora.png)

### 补充多倍体案例：同源四倍体马铃薯（4×，Selga *et al.*, 2022）

- **数据来源与规模：** Mosslunda 试验点（`10.1007/s00122-022-04065-4`）—— **668 / 669** 份无性系 × **10,545** SNPs（`0–4` 剂量；`1350006` 仅存在于 `Ume` 点）。
- **流程与结果：** `AGHmatrix 3.0.3` 4× VanRaden **G** 矩阵（`ratio=TRUE, ploidy.correction=TRUE`，**9.484 s**，最大对称误差 **0.0**，对角均值 `0.9052`）+ 5 折交叉验证（`seed=42`，训练折内标准化）：`TW`（*n*=668）**0.7338–0.7515**、`TN`（*n*=646）**0.7088–0.7275**、`ATW`（*n*=646）**0.3803–0.4228**（完整 JSON：[`tetraploid_potato_4x_audit.json`](benchmark_results/tetraploid_potato_4x_audit.json)）。

![补充四倍体基准：同源四倍体马铃薯 5 折 CV](docs/assets/benchmarks/case4_tetraploid_potato_4x.png)

---

## 四、Docker 容器化私有部署教程

如需在课题组服务器私有部署，仓库 [`deploy/docker/`](deploy/docker/) 目录已提供完整的 Docker Compose 清单与构建文件（详见 [`deploy/docker/README_CN.md`](deploy/docker/README_CN.md)）：

```bash
git clone https://github.com/hndxzhang/iBreed.git
cd iBreed/deploy/docker
cp .env.example .env
# 在 .env 中修改 IGS_PUBLIC_HOSTS 与 IGS_PUBLIC_ORIGINS 为你的服务器域名或 IP

# 方式一：基于镜像压缩包快速上线（推荐用于无外网或内网科研服务器）
docker load -i ibreed-v1.0-images.tar
docker compose -f docker-compose.images.yml up -d

# 方式二：从源码目录构建启动
docker compose -f docker-compose.yml build
docker compose -f docker-compose.yml up -d

# 验证服务健康状态
bash smoke-test.sh
```

---

## 五、多作物示例数据本地复现（GitHub Verification Demo）

新用户或科研人员无需部署完整 Docker，只需在本地 Python 环境执行仓内自带验证脚本，即可直接基于 [`test_data/`](test_data/README.md) 生成实测分析图表与结构化摘要 [`benchmark_results/github_demo_summary.json`](benchmark_results/github_demo_summary.json)：

```bash
pip install numpy pandas scipy scikit-learn matplotlib
python scripts/run_github_demo.py
```

- **玉米（Maize）**：`12` 份自交系 × `12` 个 1 号染色体 SNP 的标准化 PCA（`PC1 = 29.82%`、`PC2 = 19.80%`）与 VanRaden 亲缘关系矩阵（对角均值 `1.915`）及 11 份匹配材料 LOOCV 预测验证。
- **大麦（Barley）**：`859` 条系谱有向边（`546` 个独立节点，识别 `Kenia`、`Quench`、`Triumph` 等核心骨干亲本）及跨 `9` 国 `24` 份 BARN 种质（`1942–2011`）。
- **同源四倍体马铃薯（4× Potato）**：解析 `MASPOT_first12.vcf`（`12` 个位点 × `768` 份四倍体无性系 = `9,216` 个基因型单元），统计 `0–4` 五类剂量分布（平均检出率 `88.57%`，平均四倍体 MAF `0.1211`）。
- **田间试验与气象联动**：`200` 个小区（`10×20` 网格，`161` 个系谱）与 `14` 天每日温度/降水观测数据汇总。

![多作物示例数据实测验证图](docs/assets/ibreed_github_demo_results.png)

---

## 六、目录结构说明

```text
iBreed/
├── README.md                    # 英文主页（面向全球科研用户）
├── README_zh.md                 # 中文主页与快速开始
├── LICENSE                      # MIT 开源协议
├── scripts/
│   └── run_github_demo.py       # 多作物 test_data 本地复现验证脚本
├── docs/
│   ├── tutorial_zh.md           # 网页版详细中文图文使用教程
│   └── assets/                  # GitHub 专属架构图、多作物验证图与网页截图
├── demo_video/
│   ├── README.md                # 演示视频内容分段导览
│   └── iBreed_Web_Demo_ZH.mp4   # 网页端全中文实操演示视频（1280x720 H.264）
├── deploy/docker/               # Linux Docker Compose 部署脚本、Dockerfile 与 Nginx 配置
├── test_data/                   # 大麦、玉米、田间布局、气象及四倍体马铃薯测试数据
└── benchmark_results/           # 多作物复现 JSON、33 模型实测记录、四倍体马铃薯结果与附表
```
