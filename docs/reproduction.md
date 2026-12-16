# 实验手册

所有命令从仓库根目录执行。首次运行前确认 `python3 -c "assert __debug__"` 成功。Python 模型使用断言检查是否溢出。

## 1　不需要许可库的验证

~~~bash
make check
make test
python3 flow/figures.py
~~~

- `make check` 读取归档日志，检查三份 RTL、两份门级延迟仿真的 22 个首拍、总对数、时序判定、能耗公式和组件总数。此命令只复核数据。
- `make test` 运行 Python 参考、重新生成 RTL 顶层与 ROM，在 build/regen 中逐文件比较，使用 Icarus 编译并运行三套设计，检查输出数据、有效窗口和缓冲占用。在 CPU 较慢的系统上请等待 ahead 运行完毕。
- `python3 flow/figures.py` 重建 9 张矢量图。布局空间分布来自 results/density.json。若有自己的 DEF，可以运行 `python3 flow/density.py path/to/design.def` 得到新的 64×64 计数矩阵。该提取器假定矩形边界和单行放置坐标。

Debian 或 Ubuntu 环境可用系统软件包 python3、make、iverilog、bash。回归没有 Python 第三方依赖。VCD、生成向量和 vvp 文件只写入 build/。脚本不会覆盖 rtl/。

### 独立编译优化版

~~~bash
mkdir -p build
python3 sim/model.py
iverilog -g2012 -s tb -DLAT=577 -DGOLD='"build/var.hex"' -DVCD='"build/ahead.vcd"' -o build/ahead.vvp rtl/ahead.sv rtl/var.sv sim/tb.sv
vvp build/ahead.vvp
~~~

每套顶层均定义 fft。不要将 rtl 下所有 SV 文件一起编译。首个错误会输出周期、样本对索引、实际值与期望值。模型输入文件 SHA-256 应为 `45ef46007c1ccae84c050006f42248d21edec545042b06d60272e4cbe76dd7ff`。

## 2　公开 Nangate45 前端

使用 [OpenIC-EDA](https://github.com/OpenIC-Lab/openic-eda) 数字环境或等价 [ORFS](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts) 安装。测试环境使用 Yosys 0.68+post、ABC、OpenROAD 26Q4、Icarus 12、g++ C++20。建议为映射验证留出至少 6 GiB 可用内存。FLOW_HOME 指向含 platforms/nangate45 的 flow 目录。

~~~bash
export FLOW_HOME=/OpenROAD-flow-scripts/flow
make sta
~~~

1. `flow/syn.sh` 读取 core 与所选顶层，执行综合、DFF 映射、ABC 和扁平化。仅做综合可运行 `make synth`。
2. `flow/repair.tcl` 预放置修复最大扇出并写缓冲网表。原始无缓冲网表的极端路径不能代替此步骤。
3. `flow/aig.sh` 把映射单元功能转为 AIGER。C++ 回放器以参考数据逐拍核对，统计输入与寄存器 Q 的翻转和占空比。
4. `flow/power.tcl` 以 10 ns 时钟读取活动，分别报告稳态与整批功耗。核对 build/ 下的 *.buf.log、*.replay.log 和 *.power.log。单位以工具输出为准，功率报告 Total 列的 W 乘 1000 得 mW。

`make pnr` 是可选的 Nangate45 ORFS 布局布线入口，尚未在本次发布中端到端复跑。它使用 var 基线和 10 ns 约束，不能生成报告中 55 nm 的数字。

## 3　受工艺输入限制的 55 nm 实验

这部分公开用于审阅的设计脚本及实验结果。持有合规工艺资源的读者仍需准备对应版本的库、单元模型和中间网表。不要把其他工艺的文件改名代入。

| 环节 | 脚本与输入 |
|---|---|
| 逻辑与门控 | rtl/ahead.sv 与 rtl/var.sv，flow/route/aheadgate.py、clockcheck.py、gverify.sh、replay.cpp |
| 物理设计 | flow/route 下 afloor、aplace、atree、pad、route55、grow、two、droute、pdn55 与 dr5audit Tcl |
| 寄生与时序 | wire.py 从已布线 DEF、LEF 和网络端点构造分布式 RC。sweep55.tcl 按 SRC、DST、MODE、MHZ 读取数据库与 SPEF，ACT 指定功耗激励 |
| 延迟仿真 | flow/timed 下 mklinks.py、mkbase 和 pathlink.py 将 SDF 典型延迟编入 Icarus VVP，sim/timedtb.sv 核对采样边沿和输出 |
| 审计 | cut5.py、prove5 对状态与输出做组合等价检查。gating.py 根据使能占空比复核时钟活动 |

实验脚本沿用容器路径 /reports、/sim 和 /rtl。授权输入包括 tech.lef、svt.lef、tt.lib、lvt/ 下的库、models.v 与对应物理数据库。部分 ECO 使用特定版本的实例名，只适用于对应快照。脚本不是通用工艺转换器。标准单元库、原始 DEF/GDS/ODB、SPEF、SDF、波形和包含商业单元实现的网表未打包。

布线后 GDS、CDL、数字 LVS 和 DRC 的补充流程请参阅[验证手册](verification.md)。

### 复查单元库角和降频结果

公开数据可直接核对 [12 个工作点](../results/corners.json) 和 [STA 摘录](../results/corner-paths.txt)。完整重跑需要原始物理数据库及获授权的 ICsprout55 9T v2 NLDM 库。将 dr5.odb、dr5.wire.spef、config.tcl 和 p600.sdc 挂载到 /inputs。在可写工作目录放入 [验证脚本](../flow/verify55) 和两个阈值版本的库。按 pvt.sh 列出的八个 CASE 分别命名为 S_CASE.lib 和 L_CASE.lib，例如 S_ss_0p9_m40c.lib 与 L_ss_0p9_m40c.lib，分别为 SVT 与 LVT。

```bash
bash pvt.sh
python3 summarize_pvt.py . > replay.json
python3 audit_annotation.py check.v p1538.annotation check.def
```

脚本只更换库和时钟周期，保留传播时钟、接口约束与标称 SPEF。先检查 600 MHz TT 25 °C 是否得到 +143.940 / +87.477 ps。汇总器还会核对最差路径报告、约束完整性和未标注数量。最后一条命令独立使用原始网表、标称注释报告及 DEF，输出分类见 [annotation.json](../results/annotation.json)。

## 4　复核与贡献

提交改动前请先运行 make test。数值变更需同时解释误差与时序代价，注明 seed、时钟、工艺角和是否含重排。若修改旋转系数或顶层，先改 sim/generate.py，再在临时目录生成并审查差异。请勿提交工艺库、绝对主机路径、登录凭据或授权受限的原始日志。

## 5　从版图重建布线窗口

公开的 [window.json](../results/window.json) 只保存 24 µm 方窗内的顶层矩形。坐标相对于窗口左下角，单位为 nm，数组依次为左边界、下边界、宽、高。对原始 GDS 有访问权时，在仓库根目录使用带 klayout.db 的 Python 执行下列命令。可先对临时输出和公开文件做逐字节比较。

~~~bash
python3 flow/verify55/route_window.py /work/fft.gds results/critical.json > replay-window.json
cmp replay-window.json results/window.json
python3 flow/figures.py
~~~
