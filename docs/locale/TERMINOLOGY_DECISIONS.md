# ORCA 7.0 手册术语统一裁决记录

本文档继承 ORCA 6.1 手册（2026-11-03，r5 轮）确立的**全书术语统一决议与存疑登记簿**，并补充 ORCA 7.0 新增方法、模块与双轨术语流水线（Gemini API / Google Cloud Translation v3）的术语裁决规范。

主术语数据源位于 `docs/terms/glossary_orca7.csv`（由 `tools/export_glossary.py` 导出 `docs/terms/glossary_llm.json` 与 `docs/terms/glossary_google_v3.csv`），性质文件参考译表位于 `docs/terms/property_reference_zh.json`。

---

## 一、ORCA 6.1（r5 轮）确立并继承的术语规则（R1–R10）

| # | 规则 | 依据与适用 |
|---|---|---|
| R1 | **operator 按语境分拆**：编程/输入语法语境（算术运算、命令参数）译“**运算符**”；量子力学语境（哈密顿算符、拟合算符等）译“**算符**”（`glossary_orca7.csv` 中 `clean_zh` 为“算符”，`notes` 注明分拆规则） | `moldyn:c37ddfc6113c` 裁决确立；量子力学用法与既有译文一致 |
| R2 | **Vibrational Spectroscopy 按位置分**：节标题译“**振动光谱学**”（学科名），行文技法名译“**振动光谱**” | `utilities:19455581eebe` 裁决确立 |
| R3 | **numerical frequency calculation → 数值振动频率计算** | 术语表 `frequency calculation`=振动频率计算；r2 试跑 + r5 扫尾统一 |
| R4 | **multiplicity → 自旋多重度** | 术语表；r5 统一修齐 `orca_2json` xyz 块等处 |
| R5 | **“angle” 的语境特化译名合法**：键角、二面角、扭转角、夹角、欧拉角、泛指“角”（键与角的约束）均不算偏离；泛指 angle 才译“角度” | 28+5 条 angle 组逐一核验后确立 |
| R6 | **“co-workers/coworkers” = 及其同事**，与计算 worker 无关；词边界规则已加连字符防护 | 30 条 workers 组全部为该误报 |
| R7 | **原文小写 “rR”（resonance Raman）原样保留**，译“rR 光谱/rR 强度” | 24 条 RR 组核验：源文即小写 |
| R8 | **CD 光谱**（CD 缩写保留）为可接受写法；术语表“圆二色谱”为另一等价写法，不强改 | 9 条 CD 组核验 |
| R9 | **“highest energy” 允许语序意译**（能量最高的像点/鞍点） | 12 条核验 |
| R10 | **“TS 优化”与“过渡态优化”**：保留缩写 TS 的译法可接受（R5/R7 同理）；跨文件重复句按多数派统一 | 用户 2026-10-31 裁决 + 一致性处理 |

---

## 二、ORCA 6.1 遗留裁决与既有词条修订（ORCA 7.0 清理）

1. **ORCA 6 词表三项已知缺陷修复（已在 `docs/terms/glossary_orca7.csv` 完成）**：
   - 去除 `' prefactor'` 的前导空格 → `'prefactor'`（前因子）。
   - `spin-opposite-scaled` 按 r5 裁定统一译为“**自旋相反分量标度**”（简称 SOS），与 `opposite-spin`（反自旋）区分。
   - `operator` 词条按 R1 明确分拆：`zh` 为“算符（量子力学语境）；运算符（编程/输入语法语境）”，`clean_zh` 为“算符”。
2. **注释剥离与 1 对 1 净化（`zh` / `clean_zh` / `notes` 三列分离）**：
   - `zh` 保留完整信息量译法；`notes` 收录括号内的编校说明、语境限定或缩写提示；`clean_zh` 仅保留简洁、不含译注的 1 对 1 中文术语，供自动化校验与机器学习/机器翻译词表使用。
3. **跨文件同文异译统一原则（继承 r5）**：
   - 键距→键长、移动→平移、最大值→极大值、frozencore 标题统一为“冻结芯”。
   - 遗留待人工复核的 `*tau*` 占位符与 `active modes`（活性模式 / 有位移的模式）沿用“若对应输入字面量则保留英文，否则在首次出现时附注释义”的原则。

---

## 三、ORCA 7.0 新增术语与方法命名裁决

1. **ORCA 7.0 专有模块、工具与模型名（`kind=orcaname`，主体名称不译）**：
   - `SURFF`（Simple, Universal and Robust Force Field，ORCA 7 通用力场）、`CrystalPrep`（晶体结构前处理工具）、`AutoDeltaSCF`（Compound 自动 ΔSCF 光谱类）、`SmartSCF`（智能 SCF 求解器家族）、`RITrafo`（RI 变换分子轨道积分模式）、`cuEST`（NVIDIA GPU 电子结构积分库）、`LEDAW`（局域能量分解自动化分析软件包）、`r2SCAN`（泛函名）、`Skala`（Microsoft 交换相关泛函）、`GARC`（ORCA 广义收缩 ANO 基组家族，如 `GARC-ANO(n)`、`GARC-nZ`）。
   - 正文中首次出现可写“中文说明 + 英文专名”或“英文专名（中文说明）”，后续直接使用英文专名。
2. **ORCA 7.0 新增方法缩写（`kind=abbr`）**：
   - **溶剂化与压力模型（MOIST 体系）**：`MOIST`（模块化开源隐式溶剂化工具包）、`GOSTSHYP`（空腔表面镶嵌高斯势模拟静水压方法）、`SLIC`（溶剂化层界面条件）、`DROP`（基于参考表面投影的离散化空腔方法）、`CFC`（COSMO 精细空腔）、`iSwiG`（改进的切换高斯离散化空腔）、`MT`（行进四面体）、`SvdW`（光滑 van der Waals 表面）、`IEF-PCM`（积分方程形式极化连续介质模型）、`DPCM`（介电极化连续介质模型）、`LPB`（线性化 Poisson–Boltzmann）、`SS(V)PE`（表面与体积极化静电模拟）、`NLE`（非局域静电模型）、`pV`（压力–体积功）、`XHCFF`（扩展静水压压缩力场）。
   - **多参考、微扰与耦合簇新方法**：`CSF-ROPT2`（基于 CSF-ROHF 参考态的限制性开壳层二阶微扰理论）、`ROPT2`（限制性开壳层二阶微扰理论）、`CSF-ROHF`、`AC0`（线性化绝热连接）、`NEVPTS`（单激发 N 电子价态微扰理论）、`NEVPTX`（任意阶 N 电子价态微扰理论）、`RIC-MRCC`（重整化内收缩多参考耦合簇）、`DFT/MRCI`（密度泛函理论/多参考组态相互作用）、`ACCCI`、`CFGCI`、`CSFCI`、`GS-ROCIS`、`DeltaSCF`、`CAS-srDFT`。
   - **积分、轨道、性质与基础缩写**：`Bubblepole`（Bubblepole 近似，缩写 `BUPO`）、`COS-BUPO/J`、`COSX`（球链交换积分近似）、`RIJK`、`FMM`（快速多极子方法）、`DKH`（Douglas–Kroll–Hess）、`AVAS`（原子价活性空间）、`IAO`（本征原子轨道）、`IBO`（本征键轨道）、`LMO`（定域分子轨道）、`UCO`（非限制性对应轨道）、`FB`（Foster–Boys 轨道定域化）、`PM`（Pipek–Mezey 轨道定域化）、`PSA`（极性表面积）、`DHS`（Dewar–Healy–Stewart 方法）、`GVPT2`（广义振动二阶微扰理论）、`PBC`（周期性边界条件）、`GPU`（图形处理器）、`ORCA Python Interface`（ORCA Python 接口，缩写 `OPI`）。
3. **缩写保留原则**：
   - `MOIST`、`GOSTSHYP`、`SLIC`、`ROPT2`、`CSF-ROPT2`、`BUPO`、`HFLD`、`ADFT`、`OPI` 等方法缩写以及 `GOAT`、`SHARK`、`SURFF`、`DOCKER`、`DRACO`、`LEDAW`、`SOLVATOR`、`AutoCI`、`NRoots`、`CrystalPrep`、`AutoDeltaSCF`、`GARC` 等程序/模块/关键字名称，在 Google Cloud Translation v3 词表中必须以**身份恒等对**（如 `MOIST,MOIST`）锁定，防止机器翻译将其误译为普通英文词汇（如“潮湿”“山羊”“鲨鱼”“冲浪”等）。

---

## 四、双轨翻译引擎术语资产分工

| 产物文件 | 目标引擎 | 结构特点与约束 |
|---|---|---|
| `docs/terms/glossary_orca7.csv` | 主词表（单一事实源） | 列：`kind,en,zh,clean_zh,notes,source`；无重复 `en`、无首尾空白、无空字段 |
| `docs/terms/glossary_llm.json` | Gemini API / LLM 翻译 | 完整结构化列表，含 `en`、`zh`、`clean_zh`、`notes`、`kind`、`source`，供模型按语境做消歧（如 R1 `operator`、R2 `Vibrational Spectroscopy`、R5 `angle`） |
| `docs/terms/glossary_google_v3.csv` | Google Cloud Translation v3 | **无表头**、严格两列 `en,zh`；仅使用不含括号注释的 `clean_zh`；自动排除高歧义通用单词（`operator`、`angle`、`reference`、`structure`、`mixing`、`request`、`plot`、`format`、`selection` 等），并强制纳入关键不译身份词对 |
| `docs/terms/property_reference_zh.json` | 性质文件参照 | 继承自 ORCA 6 的 136 条属性输出标准译表 |
