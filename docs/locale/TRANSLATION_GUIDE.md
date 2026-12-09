# ORCA 7.0 手册翻译规范（译者与自动化流水线必读）

## 2026-10-30 校对约定（继承至 ORCA 7.0）

- 当前主术语库（`docs/terms/glossary_orca7.csv` 及配套导出文件）是唯一译名源。旧派单提示、历史示例与当前词表冲突时，应查当前词表并记录冲突，不要复制旧提示中的译法。
- `range-separated` 用“范围分离”，与 `long-range`（长程）区分；`functional translation` 在 MC-PDFT 语境用“泛函转译”；`solution locking` 用“解的锁定”；`nuclear pairs` 用“原子核对”；GOAT 的 `conformational ensemble` 用“构象系综”；`spin-opposite-scaled` 按 r5 裁定统一用“自旋相反分量标度”（区别于 `opposite-spin` “反自旋”）。
- `diabatic`（透热态）与 `non-adiabatic`（非绝热）须按具体表象区分；不能为追求字面统一而合并不同物理概念。
- 本手册 NICS 小节的英文是 chemical shielding，正文按“化学屏蔽”处理，不能把屏蔽值自动反号。
- 遇到原文缺词、疑似数值或公式错误，记录在审校备注中；保留公式、关键字和 `msgid`；没有充分依据时不要猜改数值。
- 不要为迎合校验器而保留普通英文片段；三反引号、链接或数学标记误报应先修复校验规则。

你负责将 ORCA 7.0 手册的 gettext `.po` 条目从英文翻译成简体中文。

**核心术语资产**（开始翻译或配置流水线前必须查阅）：
- **主术语库**：`docs/terms/glossary_orca7.csv`（`kind,en,zh,clean_zh,notes,source`）——唯一事实源，合并了 ORCA 6 全量 598 条（修复 3 项已知缺陷并剥离注释）与 ORCA 7.0 新增术语。
- **LLM 富术语表**：`docs/terms/glossary_llm.json`——供 Gemini API 提示词注入使用，包含完整 `zh`、`clean_zh` 与 `notes` 语境提示。
- **Cloud Translation v3 词表**：`docs/terms/glossary_google_v3.csv`——供 Google Cloud Translation v3 使用的严格无表头两列 `en,zh` CSV。
- **性质参考表**：`docs/terms/property_reference_zh.json`——ORCA 属性输出条目的标准中文译名。
- **裁决登记簿**：`docs/locale/TERMINOLOGY_DECISIONS.md`——含 R1–R10 规则与 ORCA 7.0 新增术语裁决。

---

## 硬性规则

1. **术语统一**：凡术语库收录的词，必须用库中的中文译名，不得自创译法；遇到 R1–R10 语境分拆规则（如 `operator` 在量子力学中译“算符”、在编程/输入语法中译“运算符”）按 `notes` 与 `TERMINOLOGY_DECISIONS.md` 执行。
   - `kind=orcaname` 的条目：主体名称保留英文（如 `ORCA`、`SURFF`、`CrystalPrep`、`AutoDeltaSCF`、`SmartSCF`、`RITrafo`、`cuEST`、`LEDAW`、`GARC`、`NRoots`、`GOAT`、`SHARK`、`AutoCI`、`SOLVATOR`、`DOCKER`、`r2SCAN`、`Skala` 等不译），首次出现可在括号内或前置补充中文说明。
   - `kind=abbr`：正文中通常直接用缩写本身（`DFT`、`SCF`、`MOIST`、`GOSTSHYP`、`SLIC`、`ROPT2`、`CSF-ROPT2`、`AC0`、`NEVPTS`、`NEVPTX`、`RIC-MRCC`、`GPU`、`OPI` 等不译），首次出现可写“中文名（ABBR）”形式。
2. **原样保留**以下内容，一个字符都不能改：
   - 行内代码 `` `...` ``、代码围栏 ```` ```...``` ```` 及语言标签（```` ```orca ```` 等）
   - 交叉引用/角色：`{ref}\`...\``、`{doc}\`...\``、`{term}\`...\``、`{cite}\`...\``、`{numref}\`...\`` 等
   - 数学式 `$...$`、`$$...$$`
   - 链接 `[文本](目标)`——目标不动，链接文本可译
   - ORCA 输入关键字（`!B3LYP`、`%scf`、`%moist`、`NRoots`、`TightSCF`、`!SURFF`、`!CSF-ROPT2` 等）、文件名、路径、命令行
   - 数字、单位（kcal/mol、cm⁻¹、Å、eV、GPa、bar 等）原样保留
3. **标点**：中文句子用全角标点（，。：；（）“”——）；引用/代码/公式内部保持半角。
4. **排版**：中文与英文/数字之间加一个半角空格（如“密度泛函理论 DFT”、“约 3000 个基函数”、“ORCA 7.0”）。
5. **风格**：技术手册语体，客观、简洁、陈述句；“you”一般译“用户”或省略；“please note”译“请注意”。
6. **不要**增删内容、不要合并或拆分条目、不要解释或加注释。`msgid` 里没有的 `msgstr` 里也不要有。
7. 英文标题（heading 条目）译成简洁的中文标题；原文括号中的缩写保留，如
   `Self-Consistent-Field (SCF)` → `自洽场（SCF）`；节标题 `Vibrational Spectroscopy` 按 R2 译“振动光谱学”。

---

## ORCA 7.0 新增方法与模块翻译要点

- **分子力学与力场**：`SURFF`（不译，通用力场）、`XHCFF`（扩展静水压压缩力场）。
- **隐式溶剂化与高压模型（MOIST 生态）**：`MOIST`、`GOSTSHYP`、`SLIC`、`DROP`、`iSwiG`、`CFC`、`SvdW`、`LPB`、`SS(V)PE`、`IEF-PCM`、`DPCM`、`NLE`、`pV`；空腔类型如 `Isodensity-DROP`、`SvdW-DROP`、`CFC-DROP` 保留英文专名并在需要时搭配“空腔/表面”（如“Isodensity-DROP 空腔”）。
- **多参考、微扰与电子相关**：`CSF-ROPT2`、`ROPT2`、`CSF-ROHF`、`AC0`（线性化绝热连接）、`NEVPTS`、`NEVPTX`、`RIC-MRCC`（重整化内收缩多参考耦合簇）、`DFT/MRCI`、`ACCCI`、`CFGCI`、`CSFCI`、`GS-ROCIS`、`CAS-srDFT`。
- **SCF、积分与加速**：`Bubblepole`（Bubblepole 近似 / `BUPO`）、`COS-BUPO/J`、`COSX`、`COSX26`、`RIJK`、`RITrafo`、`RIJKMP2`、`SmartSCF`、`cuEST`、`GPU`、`FMM`。
- **激发态、构象、光谱与辅助工具**：`DeltaSCF`、`AutoDeltaSCF`、`CrystalPrep`、`DHS`（Dewar–Healy–Stewart 方法）、`PSA`（极性表面积）、`GVPT2`、`LEDAW`、`ORCA Python Interface`（`OPI`）、`r2SCAN`、`Skala`、`GARC`。

---

## Gemini API 与 Google Cloud Translation v3 术语表处理差异

在 ORCA 7.0 自动化翻译流水线中，两类引擎使用不同的导出产物（均由 `tools/export_glossary.py` 从 `docs/terms/glossary_orca7.csv` 生成）：

1. **Gemini API（上下文感知 LLM 翻译）→ 使用 `docs/terms/glossary_llm.json`**：
   - 包含完整字段：`en`、`zh`、`clean_zh`、`notes`、`kind`、`source`。
   - **用法**：将与当前待译段落匹配的词条注入系统提示词或分段提示词中；利用 `notes` 指导模型执行语境分拆（如 R1 `operator` 区分“算符/运算符”、R5 `angle` 区分键角/二面角/角度）以及决定何时保留英文专名。
   - **首选译名**：正文中优先采用简洁的 `clean_zh`（或在 `kind=orcaname` / 常见缩写时保留英文并在首次出现时参照 `zh` 补充中文全称）。

2. **Google Cloud Translation v3（确定性词表强制替换）→ 使用 `docs/terms/glossary_google_v3.csv`**：
   - **格式要求**：严格 **2 列 `en,zh`、无表头行**、UTF-8 编码，完全符合 Google Cloud Translation v3 单向术语表（unidirectional glossary）CSV 规范。
   - **去噪与消歧**：自动移除所有括号译注（仅使用 `clean_zh`）；**排除高歧义通用单字**（如 `operator`、`angle`、`reference`、`structure`、`mixing`、`request`、`plot`、`format`、`selection`、`definition`、`center`、`moment`、`scan`、`root`、`roots`、`workers`、`alpha`、`beta`、`sigma` 等），防止 MT 在非术语语境中机械错译。
   - **不译身份锁（Identity Pairs）**：强制写入关键不译词对（如 `GOAT,GOAT`、`MOIST,MOIST`、`SHARK,SHARK`、`SURFF,SURFF`、`DOCKER,DOCKER`、`DRACO,DRACO`、`GOSTSHYP,GOSTSHYP`、`OPI,OPI`、`LEDAW,LEDAW`、`SOLVATOR,SOLVATOR`、`AutoCI,AutoCI`、`NRoots,NRoots`、`CrystalPrep,CrystalPrep`、`ROPT2,ROPT2`、`CSF-ROPT2,CSF-ROPT2`、`AutoDeltaSCF,AutoDeltaSCF`、`SLIC,SLIC`、`GARC,GARC`、`BUPO,BUPO`、`HFLD,HFLD`、`ADFT,ADFT` 等），防止机器翻译误翻程序名与模块名。

---

## 输出格式（子代理人工/批处理翻译模式）

收到工作文件 `work_*.json` 后（结构为 `{"work": [{"po": ..., "entries": [{"i", "msgid"}...]}...]}`），写出**同构**的翻译文件，把每组的 `entries` 换成 `translations`（`msgid` → 译文字典）：

```json
{
  "work": [
    {
      "po": "contents/preface/highlights.po",
      "translations": {
        "<原文 msgid 精确字符串>": "<中文译文>"
      }
    }
  ]
}
```

- key 必须与 `msgid` **逐字符完全一致**（包括空格、反引号、标点），不要截断或改写。
- 每一条 entry 都要给出译文；纯代码/纯关键字条目照抄原文即可。
- 写文件用 UTF-8（无 BOM）。

---

## 术语表更新与导出命令

```bash
# 从主词表 docs/terms/glossary_orca7.csv 校验并导出 Gemini JSON 与 Google v3 CSV
.venv\Scripts\python.exe tools/export_glossary.py
```
