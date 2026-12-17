# FFT dr5 版图交叉核对与数字 LVS

本目录记录对报告中 55 nm 优化版 **同一个 dr5 数据库**的补充验证。工艺工具的默认开关、抽取方法和连接假设会影响结论。这里不把库的 MOS 标称耐压与 1.0 V 时序库的工作电压混用。

## 从布线到比对

1. 从原始 ODB 导出 DEF、Verilog 和 CDL。要求前两者与原布线结果逐字节相等。CDL 使用两套标准单元电路定义，保留 tap。
2. 使用对应的两份 GDS 替换导入 DEF 时生成的 LEF 抽象，保留 VIA 和顶层路由。检查层映射、矩形边界及实例集合。独立读回 GDS，核对每个单元的类型、放置点和方向。对上下翻转单元按 1.8 µm 行高换算坐标。
3. 将顶层 CDL 的位置参数按标准单元声明还原成命名端子，检查布线后 Verilog 的 145 个输出别名、逻辑连接、供电和基体端子。未使用的输出要求在 CDL 中为独立的未连接节点。此处检查的是参考网表，不能证明硅上阱和衬底连接。
4. 单独测试两个阈值版本的 DFFQX1，均得到匹配。故意修改独立测试副本中一只 MOS 的宽度，比对如期失败。工作设计及上游规则没有为通过测试而修改。
5. 运行顶层 fft 的深层次 KLayout LVS 与 DRC。LVS 需要成功退出、报告数据库、提取网表和明确匹配结论。DRC 同时检查规则执行异常、顶层单元名及结果数据库中的标记，不能只看进程退出状态。

| 检查 | 实际观察 | 证据 |
|---|---:|---|
| DEF 与 GDS 放置 | 216,114 个实例、339 种单元，逐个匹配 | [几何核对](../results/geometry.json) |
| 顶层端口 | 214 个不同端口，216 个文本标签 | [端口核对](../results/geometry.json) |
| 门级网表与 CDL | 194,774 个非 tap 实例，618,082 个信号端子 | [连接核对](../results/compare_cdl.json) |
| 电源及参考端子 | 779,096 个逻辑单元供电相关端子，21,340 个 tap | [供电核对](../results/compare_cdl.json) |
| 未连接端子 | 1,132 个唯一的未连接节点 | [节点核对](../results/compare_cdl.json) |

## 原始全核数字 LVS 匹配

使用原始 CDL 直接运行，未采用精简网表。KLayout 0.30.0 于 2026-12-17 01:44:06 至 03:15:33（UTC+8）完成深层次提取与比对，退出码 0。数据库为 263,157,303 字节，提取网表为 11,972,908 字节。[原始日志](../results/lvs.log) · [交叉引用计数和 SHA-256](../results/digital-lvs.json)

| 数据库记录 | 观察值 | 解读 |
|---|---:|---|
| 匹配电路 | 339 | fft 顶层及 338 个逻辑单元定义，大小写归一后同名 |
| X1 / D1 | 194,774 / 3,006 | 子电路实例与层次化器件记录，后者按定义计数 |
| N1 / NW | 195,954 / 1,632 | 直接匹配与存在等价配对的网络 |
| P1 | 2,215 | 整个层次的引脚记录，含单元内部接口 |

[核查脚本](../flow/verify55/audit_lvs.py)读取数据库的 Z 交叉引用区，对每条歧义警告提取参考网名。全部 1,632 个网名不同，均对应 DEF 单端常量输出，门级网表中仅有声明和 Y 端引用。隐式 VDD/VSS 连接不能证明电源连续性，体端、阱和衬底仍需独立检查。原始数据库和提取网表涉及第三方单元数据，仓库提供摘要和哈希。

## 逻辑单元逐项 LVS

按最终 DEF 分组，针对每种逻辑单元各跑一次 KLayout 0.30.0 数字 LVS。每次只选对应的 GDS 顶层和 CDL 子电路。除日志明确匹配外，复核脚本还检查数据库中的顶层名称与匹配状态、提取文件以及两侧 MOS 记录数。

| 库 | 版图与 CDL 匹配种数 | 在 dr5 中的实例数 |
|---|---:|---:|
| 9T SVT | 163 / 163 | 152,436 |
| 9T LVT | 175 / 175 | 42,338 |
| 合计 | **338 / 338** | **194,774** |
| TAPX1 | 未检查阱及衬底 | 21,340 |

两侧各有 3,006 条 MOS 记录，每种逻辑单元只计一次。实例数表示这些单元被使用的次数。单元之间的开路、短路和引脚接错仍需顶层 LVS 判断。[逐种结果 CSV](../results/cell-lvs.csv)

在下文的 /work 工作目录中，准备好 check.def、S/L 两套 GDS、CDL 和 ics55.lvs 后，单独执行以下两步。使用新目录以免混入旧数据库。约十分钟的运行时间仅供参考。

~~~bash
bash used_lvs.sh
python3 audit_used.py
~~~

## 输入与开源规则

- 工艺、标准单元及电路来自 [OpenECOS ICsprout55](https://github.com/openecos-projects/icsprout55-pdk/releases/tag/v2-2026.10.28) 的 9T SVT/LVT 库。技术 LEF 和两份单元 LEF 均按内容校验。
- [IIC-OSIC-TOOLS 数字 LVS 规则](https://github.com/iic-jku/IIC-OSIC-TOOLS/blob/50f397eb4819278ac4127fbc5d689ad659401dbd/_build/images/open_pdks/ics55/libs.tech/klayout/lvs/ics55.lvs) 以三端 MOS 比较，W 和 L 容差为 1%，做并联及拆分栅合并。该规则未检查独立体端、完整阱连接或模拟器件，不可作为代工厂签核依据。
- [开源 KLayout DRC 翻译规则](https://github.com/ckdur/icsprout55-openpdk/blob/5eb236951a973ad68903c731d73a58376a019dcf/icsprout55/libs.tech/klayout/tech/ics55.drc) 与 OpenROAD 路由器使用的检查口径不同。以完整 FFT 模块为输入，保留芯片级默认检查，密度边缘模式设为 check。裸核不含独立 IO 环或封装。
- 版本、文件名和校验值见 [sources.json](../flow/verify55/sources.json)。外部资源由各自项目授权，不在本仓库内再分发。

## 有原始物理数据库时如何复核

把仓库中的脚本复制到一个新目录，来源为 flow/verify55。在确认上游许可和网络可用后，执行 `python3 inputs.py --fetch`，也可以按清单备好 11 份输入并离线运行 `python3 inputs.py`。下载器不解包整个归档，仅提取指定的 GDS 文件并检查哈希。

运行环境需包含 OpenROAD、KLayout CLI（本次 0.30.0）、带 klayout.db 的 Python（本次 0.30.14）、Bash 和 Python 标准库。将工作目录挂载为 /work，原始 dr5.odb、dr5.def、dr5.buf.v、两份单元 LEF 和技术 LEF 所在目录只读挂载为 /inputs。LVT 的路径为 /inputs/lvt/lvt.lef。用下列命令串行执行，确保工作目录没有以前的结果。

~~~bash
cd /work
export KLAYOUT_PYTHON=/opt/orfs-python/bin/python3
bash run.sh
~~~

只有公开源码包时可以独立复跑 RTL、前端综合及公开结果核对。完整物理实验还需要匹配的数据库。图中的关键路径来自 `python3 critical.py p1538.max dr5.def`，线段只表示逻辑次序，竖向坐标已放大，不代表实际布线长度。

## 如何判读 DRC 数据库

[解析器](../flow/verify55/markers.py)对这份固定版本的默认规则集同时核对执行日志和 XML 数据库。零违规需要顶层为 fft、714 条规则成功执行、无执行错误、规则分类名称与基准清单逐项一致且没有标记。清单以单元测试库中 714 个不同的分类名排序后用换行分隔，按 UTF-8 计算 SHA-256。切换规则版本时应重新审核清单。

| 解析器退出码 | 含义 | 如何核查 |
|---|---|---|
| 0 | 本套检查未报违规 | 仍需确认工艺和规则适用范围 |
| 1 | 有违规标记或读取失败 | 检查 JSON 和标准错误，读取失败时不能据此计数 |
| 2 | 规则未完整执行或清单不符 | 查看执行异常、规则数量和分类摘要 |

`markers` 统计数据库中的 item 条数，`sum_multiplicity` 累加各条目的 multiplicity 字段。两者都不代表独立物理缺陷数。单元测试 DFFQX1_9TSVT 运行了 714 条规则，执行错误为零，数据库有 63 条标记。该值只用于测试解析器。运行 `python3 test_markers.py` 可重放该测试，包括仅在临时副本上构造的零标记、漏跑、异常、错误规则名及错误顶层样例。

## 包围规则专项检查

全核版图采用与数字 LVS 相同的 GDS。按固定默认规则清单筛出名称以 CT_EN_、V4_EN_、T4V2_EN_、RV_EN_ 开头的全部 12 个分类。首次合跑到达容器内存限制，退出码 137，该次作废。保留相同输入、层次模式和密度边缘参数，分两次顺序运行。

| 选择 | 规则执行及数据库标记 | 查看日志 |
|---|---|---|
| CT 除下行外的 5 条，以及 V4、T4V2、RV 各 2 条 | 11 条，0 执行错误，0 标记 | [3,650.0 秒](../results/enc_ordinary.progress) |
| CT_EN_4a_4b_4c | 1 条，0 执行错误，0 标记 | [8,295.5 秒](../results/enc_heavy.progress) |

准备好上文的 test.lyrdb、evidence.sha256、fft.gds 和 ics55.drc 后，在 /work 运行 `bash enclosure.sh`。[解析器](../flow/verify55/enclosure.py)检查两组规则的并集、重复项、顶层、执行摘要和 XML 项目。原始数据库哈希及分组结果见 [enclosure.json](../results/enclosure.json)。运行时间随系统变化，公开日志的哈希只用于核对归档。完整 DRC 判据保持不变。

## 密度与边界专项检查

使用与全核 LVS 相同的 GDS，选择所有包含 `_D_` 的密度规则和 `SR_CORNER_1`、`FRAME_R_1`。检查使用固定规则版本及 density_edge=check。进程退出码为 0，37 条规则执行错误为 0。按标记数据库统计有 43 条记录，涵盖 13 个分类。[统计](../results/density-drc.json) · [执行日志](../results/density-drc.progress) · [KLayout 标记数据库](../results/density-drc.lyrdb)

这 37 条规则的名称已与固定规则清单比对。SR_CORNER_1 有 21 条，M2_D_1_min 有 7 条，其余分类各有 1 至 3 条。部分边界规则针对芯片边框或密封环，当前 GDS 是裸核，应结合完整芯片设计审查。全规则 DRC 尚无结论。
