![FFT 1024 • dual-lane radix-2² streaming processor](figures/cover.svg)

# FFT1024 · 双路前馈 MDC 处理器

[![License](https://img.shields.io/badge/License-MIT-007e73)](LICENSE) [![SystemVerilog](https://img.shields.io/badge/RTL-SystemVerilog-245ade)](rtl/ahead.sv) [![Regression](https://img.shields.io/badge/RTL-3_variants_%C3%97_22_frames-007e73)](results/ahead.log) [![Paper](https://img.shields.io/badge/TCAS--I-2018_%C2%B7_3291-112641)](https://doi.org/10.1109/TCSI.2018.2831007)

**每拍两个复数，每 512 拍一帧。** 同一组测试向量可以比较 16 位统一字长、非均匀字长和深流水三个实现。用一个命令重跑逐拍自检，或从公开数据复核精度、时序与能耗。

[设计报告](report.md) · [实验手册](docs/reproduction.md) · [版图核对](docs/verification.md) · [优化版 RTL](rtl/ahead.sv) · [定点参考](sim/model.py) · [时序数据](results/timing.json) · [English](docs/english.md)

| RTL 回归 | 55 nm 布线后仿真 | 量化实验 |
|---|---|---|
| 每版 **22,528** 个复样本匹配 | **1.538 ns** 周期通过 22 帧 | **93.99 dB** 合并 SQNR |
| 输出有效窗口逐拍核对 | 自建 RC、典型 SDF 路径延迟 | 非均匀字长，16 帧随机输入 |

> **验证范围**　论文使用 65 nm 芯片。本项目以 Nangate45 做前端对照，以 55 nm 做物理实验。1.0 V 的两项峰值在异工艺下达到参考数值。全核数字 LVS 已匹配。低压六项和完整 DRC 尚未验证。功耗来自估算。没有硅片实测。

## 快速开始

Linux、Bash、GNU Make、Python 3 与 Icarus Verilog 即可运行 RTL 回归，无需工艺库。

~~~bash
git clone https://github.com/xiaohangguo/fft1024-mdc-tcasi-2018.git
cd fft1024-mdc-tcasi-2018
make test
~~~

~~~text
uni   PASS  11264 pairs   first 529   drain 529
var   PASS  11264 pairs   first 529   drain 529
ahead PASS  11264 pairs   first 577   drain 577
~~~

未安装 EDA 工具时，可运行 `python3 sim/audit.py` 检查已归档数据。要从头生成图表，运行 `python3 flow/figures.py`。两者只使用 Python 标准库。

## 一条数据通路，三种实现

![FFT 处理器架构](figures/architecture.svg)

| 实现 | 主要变化 | 适合研究的问题 |
|---|---|---|
| [uni](rtl/uni.sv) | 全程每分量 16 位 | 逐级截断如何影响谱线与噪声 |
| [var](rtl/var.sv) | 最大 40 位，末级保留 21 位小数 | 增加多少面积能换来 42 dB SQNR |
| [ahead](rtl/ahead.sv) | 复用 var 顶层，提前寄存使能、分段加法和分组移位 | 如何用额外 48 拍启动开销改善关键路径 |

![连续两帧的有效窗口](figures/schedule.svg)

## 论文与复现结果

[Le Ba 与 Kim，IEEE TCAS-I 2018](https://doi.org/10.1109/TCSI.2018.2831007) · [OpenIC 赛题 TCAS-I-2018-3291](https://github.com/OpenIC-Lab/openic-challenges/tree/main/digital/TCAS-I-2018-3291/0.2-draft)。下表区分直接仿真、模型推算与缺失项。

| 论文工作点及指标 | 我们的复现结果 | 通过与否及备注 |
|---|---|---|
| 0.4 V · 50 MHz · 100 MSample/s | 无对应库 | 未验证，双路接口的理论能力不能证明低压时序 |
| 0.4 V · 5.8 mW | 无对应库 | 未验证 |
| 0.4 V · 59.3 nJ/FFT | 无对应库 | 未验证 |
| 0.6 V · 400 MHz · 800 MSample/s | 无对应库 | 未验证 |
| 0.6 V · 60.3 mW | 无对应库 | 未验证 |
| 0.6 V · 77.2 nJ/FFT | 无对应库 | 未验证 |
| 1.0 V · 最高时钟 600 MHz | 55 nm 在 650.195 MHz 通过，660 MHz 失败 | 异工艺测试通过，未定位精确极限 |
| 1.0 V · 峰值 1200 MSample/s | 1300.39 MSample/s，约 +8.37% | 异工艺推算超过参考值，依据为时序与连续输出 |
| 补充对照 · 1.0 V、600 MHz · 213.3 nJ/FFT | 301.63 nJ/FFT，约 +41.4% | 数值未达，功耗估算与原型测量边界有差异 |

## 布线与时序

![时序通过和失败点](figures/timing.svg)

**为什么要给出失败点？** 标称 650.195 MHz 的建立裕量只有 15.274 ps。将互连 R 与 C 各提高 15% 后，650 MHz 的裕量变成 −57.341 ps。625 MHz 通过静态时序和 22 帧延迟仿真，裕量为 4.197 ps。[逐点数据与最差路径](results/timing.json)

![布线后最差建立路径](figures/critical.svg)

从寄存器 Q 到 D，两个端点的横向间距仅 25 µm。按时序点顺序，相邻单元分别出现 279.2 µm 向右和 201.4 µm 向左的跨度。图中连线表示逻辑次序，实际布线长度需另计。[路径数据](results/critical.json)

![最差路径 AOI221 附近的 24 微米布线窗口](figures/routing.svg)

十字标在 AOI221 的放置原点。颜色区分顶层金属，图中包含窗口内各网络的走线，省略过孔和单元内部图形。[窗口坐标](results/window.json) · [GDS 提取脚本](flow/verify55/route_window.py)

![标称互连下的八角静态时序](figures/corners.svg)

**600 MHz 在 8 个角中通过 5 个。** 三个 0.9 V 慢角均出现建立违规。最差慢角降至 225 MHz 后，建立和保持满足约束，仍有 697 处转换时间违规和 70 处电容违规。[12 组数据](results/corners.json) · [路径摘录](results/corner-paths.txt) · [降频分析见报告 §6.1](report.md)

![真实布局组件分布](figures/density.svg)

已核对 216,114 个放置实例和 214 个顶层端口，参考 CDL 与门级网表的 618,082 个信号引脚一致。另有 [338 种逻辑单元](results/cell-lvs.csv) 分别通过单元级数字 LVS。**原始 GDS 与 CDL 的全核数字 LVS 匹配**，194,774 个逻辑实例均匹配。1,632 条配对歧义均为无接收端常量网。[数据库摘要](results/digital-lvs.json) · [核对方法与范围](docs/verification.md)

OpenROAD 报告所有网络已布通，最后一轮路由违规和天线违规均为零。部分 LEF58 包围规则被工具跳过，针对 CT、VIA4、T4V2 和 RV 的 [12 条包围规则](results/enclosure.json)均为零标记，714 条全规则 DRC 仍待结果。三端数字 LVS 不检查阱和衬底连接。[路由摘要](results/route.log)

**密度与边界专项 DRC** 已完成 37 条规则，执行错误为 0，报告 43 条标记，其中密封环角区 21 条、M2 最小密度 7 条。完整 DRC 仍在运行。[查看分类与数据库](results/density-drc.json)

## 精度、面积与功耗

![相同工况下的量化对照](figures/precision.svg)

Nangate45 前端结果只用于比较字长。55 nm 布线后在 600 MHz 的估算为 353.467 mW，稳态每帧 301.625 nJ，含启动和排空均摊为 312.055 nJ。[功耗窗口与门控审计](results/gating.json)

Nangate45 前端对比使用同一组测试数据，数字是工具估算，工艺及口径与论文芯片不同。

| 实现 | SQNR | 面积 | 稳态功耗 |
|---|---:|---:|---:|
| 统一字长 | 51.95 dB | 363,966 µm² | 45.39 mW |
| 非均匀字长 | 93.99 dB | 566,565 µm² | 71.89 mW |

55 nm 门控审计中有 74,233 个触发器，其中 49,364 个由带寄存使能的门控驱动。稳态平均有 2,616 个门控触发器活动。这些是活动统计，用于功耗估算。[门控数据](results/gating.json) · [前端对比数据](results/baseline.json)

## 仓库导航

| 目录 | 内容 |
|---|---|
| [rtl/](rtl) | 可综合 SystemVerilog、三套实现和四张旋转表 |
| [sim/](sim) | 浮点与逐级定点参考、激励生成、逐拍自检、回归审计 |
| [flow/](flow) | Yosys、ABC、OpenROAD 流程与 SVG 图表生成 |
| [flow/route/](flow/route) · [flow/timed/](flow/timed) | 布局布线、RC、时钟门控、路径延迟实验脚本 |
| [results/](results) | 结构化指标、时序摘要、RTL 与后仿日志 |
| [docs/](docs) | 使用方式、复现范围与英文导读 |

## 引用与许可

本项目基于 [OpenIC-EDA 数字工具链](https://github.com/OpenIC-Lab/openic-eda)。原论文为 Ngoc Le Ba 与 Tony Tae-Hyoung Kim 的 *An Area Efficient 1024-Point Low Power Radix-2² FFT Processor With Feed-Forward Multiple Delay Commutators*，IEEE TCAS-I，2018。[DOI](https://doi.org/10.1109/TCSI.2018.2831007) · [BibTeX](docs/paper.bib)

原创源码及文档使用 [MIT License](LICENSE)。商业工艺库、原始物理数据库与论文 PDF 不随仓库分发。欢迎提交可复现的问题，附工具版本、实现名称和首个不匹配的拍号。请勿上传受限工艺数据。
