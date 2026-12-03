# iBreed（育见 v1.0）— 面向零代码全流程作物育种的 AI 智能体辅助平台

[![在线平台](https://img.shields.io/badge/在线访问-bioinformatics.hainanu.edu.cn-0F766E)](https://bioinformatics.hainanu.edu.cn/)
[![Docker 部署](https://img.shields.io/badge/容器化部署-Docker%20Compose-2563EB)](#docker-容器化私有部署教程)
[![开源协议](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**iBreed（育见）** 是一个开源、零代码的端到端智慧作物育种 Web 平台。科研人员无需在本地电脑安装配置 R 包、Python 依赖或命令行工具，打开浏览器即可使用覆盖育种全周期的 **10 大核心模块**——包含受 13 套育种领域提示词规范约束的 **BYOK 育种 AI 智能体**，以及数据中心、种质资源、表型分析、基因组分析、基因挖掘、基因组选择（GS）、育种设计、田间试验与育种决策九大科研模块。

- **在线网页地址（免安装直接使用）：** <https://bioinformatics.hainanu.edu.cn/>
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

1. 访问 **<https://bioinformatics.hainanu.edu.cn/>**。
2. 点击右上角语言菜单切换为 **`简体中文`**，可按需开启 **`日间 / 夜间模式`** 及字体大小调节。
3. 未注册用户可点击登录框下方的 **`预览模式`** 立即浏览全平台 10 大模块；登录后可在各分析模块一键启用 **`隔离式 DEMO 示例沙盒`**，体验真实 Worker 后台计算而不污染正式数据。
4. 完整一步步图文操作请查看 **[中文网页图文教程（docs/tutorial_zh.md）](docs/tutorial_zh.md)** 及 **[网页中文操作演示视频（demo_video/iBreed_Web_Demo_ZH.mp4）](demo_video/iBreed_Web_Demo_ZH.mp4)**。

---

## 三、Docker 容器化私有部署教程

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

## 四、多作物示例数据本地复现（GitHub Verification Demo）

审稿人或新用户无需部署完整 Docker，只需在本地 Python 环境执行仓内自带验证脚本，即可直接基于 [`test_data/`](test_data/README.md) 生成实测分析图表与结构化摘要 [`benchmark_results/github_demo_summary.json`](benchmark_results/github_demo_summary.json)：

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

## 五、目录结构说明

```text
iBreed/
├── README.md                    # 英文主页（面向国际审稿人与用户）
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
