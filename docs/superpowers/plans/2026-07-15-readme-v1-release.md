# README 与 v1.0.0 Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 重写面向普通使用者的中文 README，并把当前稳定版打包、校验和发布为 GitHub `v1.0.0` Latest Release。

**Architecture:** 只修改文档，不改计算或界面代码。README 以下载使用路径为主；Release 从 README 提交对应的仓库内容生成完整 Windows onedir ZIP 和 SHA-256 校验文件，再通过 GitHub 网页发布。

**Tech Stack:** Markdown、Python 3.12、unittest、PyInstaller onedir 产物、PowerShell `Compress-Archive`/`Get-FileHash`、Git、GitHub Releases。

---

### Task 1: 重写用户优先的 README

**Files:**
- Modify: `README.md`
- Reference: `docs/superpowers/specs/2026-07-15-readme-v1-release-design.md`
- Reference: `calculator_core.py`
- Reference: `grade_calculator.py`
- Reference: `calculator_view.py`

- [ ] **Step 1: 用当前实现核对 README 声明**

核对以下边界，不新增实现中不存在的功能：

- 必需列：`学年学期`、`课程名`、`总成绩`、`学分`、`课程类别`、`课程性质`、`校公选课类别`、`考试类型`、`是否有效`。
- 等级换算：优秀 95、良好 85、中等 75、及格 65、不及格 0。
- 排除规则：无效课程、公选课、课程类别或课程性质包含“选修”的课程。
- 导出：当前计算结果为 JSON；学期对比支持 JSON 或文本。
- Windows 包必须保留 EXE 与 `_internal` 的相对位置。

- [ ] **Step 2: 将 README 替换为以下信息结构**

按此顺序写成完整中文文档：

```markdown
# HEU 成绩均分计算器

一句话说明：导入教务成绩 Excel，计算学分加权均分并比较多学期趋势。

## 下载与快速开始
链接到 https://github.com/Keruser/HEU-Weighted-Average-Calculator/releases/latest ，说明 Windows 10/11 x64、完整解压、双击 EXE。

## 核心功能
列出加权均分、多学期对比、等级换算、自动排除、完整课程明细、结果导出、新界面与快速启动。

## Excel 文件要求
给出九列的表格和四行示例，明确 `.xlsx`/`.xls`。

## 计算规则
给出 Σ(成绩×学分)/Σ学分、排除规则和等级换算表。

## 使用流程
分别描述均分计算与学期对比。

## 源码运行与测试
Python 3.11+，安装 pandas/openpyxl，运行主程序和 unittest。

## 项目结构
解释 calculator_core.py、calculator_view.py、ui_theme.py、grade_calculator.py、tests/、DESIGN.md。

## 常见问题
回答完整解压、缺少列、课程排除、等级换算和学期格式问题。

## v1.0.0 更新内容
列出界面重构、启动优化、视图分层、课程明细修正、长路径显示和回归测试。
```

- [ ] **Step 3: 检查 README 文本质量**

Run:

```bash
rg -n "高等数学、大学英语|优化版源码|v0\.0\.1|TBD|TODO" README.md
```

Expected: 无输出。随后人工确认标题层级连续、表格列数一致、示例课程名与计算结果一致、Release 链接为 `/releases/latest`。

### Task 2: 验证文档对应的当前软件

**Files:**
- Test: `tests/test_calculator_core.py`
- Test: `tests/test_grade_calculator_startup.py`
- Verify: `calculator_core.py`
- Verify: `calculator_view.py`
- Verify: `grade_calculator.py`
- Verify: `ui_theme.py`

- [ ] **Step 1: 运行全部自动化测试**

Run:

```bash
python -m unittest discover -s tests -v
```

Expected: `Ran 6 tests` 和 `OK`，退出码 0。

- [ ] **Step 2: 运行语法和差异检查**

Run:

```bash
python -m py_compile calculator_core.py calculator_view.py grade_calculator.py ui_theme.py
git diff --check
```

Expected: 两条命令均退出 0，无错误输出。

### Task 3: 提交并推送 README

**Files:**
- Modify: `README.md`
- Create: `docs/superpowers/plans/2026-07-15-readme-v1-release.md`

- [ ] **Step 1: 检查提交边界**

Run:

```bash
git status -sb
git diff -- README.md docs/superpowers/plans/2026-07-15-readme-v1-release.md
git diff --check
```

Expected: 只有 README 和本计划属于未提交范围，工作树无其他修改。

- [ ] **Step 2: 创建文档提交**

Run:

```bash
git add -- README.md docs/superpowers/plans/2026-07-15-readme-v1-release.md
git diff --cached --check
git commit -m "重写 README 并准备 v1.0.0 发布"
```

Expected: 提交成功，提交仅包含两个文档文件。

- [ ] **Step 3: 推送 main 并核对远端**

Run:

```bash
git push origin main
git ls-remote origin refs/heads/main
git rev-parse HEAD
```

Expected: `ls-remote` 与本地 `HEAD` SHA 完全一致。

### Task 4: 生成并验证 Release 资产

**Files:**
- Package input: `成绩均分计算器.exe`
- Package input: `_internal/`
- Package input: `README.md`
- Create (ignored): `.omo/package-release/HEU-Weighted-Average-Calculator-v1.0.0-windows-x64.zip`
- Create (ignored): `.omo/package-release/SHA256SUMS.txt`

- [ ] **Step 1: 构造完整 Windows 发布目录并压缩**

在 PowerShell 中执行：

```powershell
$root = (Resolve-Path '.').Path
$releaseRoot = Join-Path $root '.omo\package-release'
$stage = Join-Path $releaseRoot 'HEU-Weighted-Average-Calculator-v1.0.0-windows-x64'
$zip = Join-Path $releaseRoot 'HEU-Weighted-Average-Calculator-v1.0.0-windows-x64.zip'
if (Test-Path -LiteralPath $releaseRoot) {
    $resolved = (Resolve-Path -LiteralPath $releaseRoot).Path
    if (-not $resolved.StartsWith($root + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Unsafe release directory: $resolved"
    }
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $stage | Out-Null
Copy-Item -LiteralPath '成绩均分计算器.exe' -Destination $stage -Force
Copy-Item -LiteralPath '_internal' -Destination $stage -Recurse -Force
Copy-Item -LiteralPath 'README.md' -Destination $stage -Force
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip -CompressionLevel Optimal -Force
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash.ToLowerInvariant()
"$hash  $(Split-Path $zip -Leaf)" | Set-Content -LiteralPath (Join-Path $releaseRoot 'SHA256SUMS.txt') -Encoding ascii
```

Expected: ZIP、校验文件均存在，ZIP 大小大于 1 MB。

- [ ] **Step 2: 解压并检查资产结构和校验值**

在 PowerShell 中执行：

```powershell
$releaseRoot = Join-Path (Resolve-Path '.').Path '.omo\package-release'
$zip = Join-Path $releaseRoot 'HEU-Weighted-Average-Calculator-v1.0.0-windows-x64.zip'
$verify = Join-Path $releaseRoot 'verify'
Expand-Archive -LiteralPath $zip -DestinationPath $verify -Force
Test-Path (Join-Path $verify '成绩均分计算器.exe')
Test-Path (Join-Path $verify '_internal')
Test-Path (Join-Path $verify 'README.md')
(Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash.ToLowerInvariant()
Get-Content -LiteralPath (Join-Path $releaseRoot 'SHA256SUMS.txt')
```

Expected: 三个 `Test-Path` 均为 `True`，计算值与 `SHA256SUMS.txt` 首列一致。

- [ ] **Step 3: 从解压目录启动 EXE 做冒烟验证**

在 PowerShell 中启动 `verify\成绩均分计算器.exe`，等待 5 秒，确认进程仍存活且 `Responding=True`，随后关闭进程。

Expected: 输出 `RUNNING:<pid>:RESPONDING=True`，退出码 0。

### Task 5: 创建并推送 v1.0.0 标签

**Files:**
- Git tag: `v1.0.0`

- [ ] **Step 1: 创建带注释标签**

Run:

```bash
git tag -a v1.0.0 -m "v1.0.0 正式版"
git show --no-patch --format='%H %s' v1.0.0^{}
git rev-parse HEAD
```

Expected: 标签解引用后的提交 SHA 与 `HEAD` 一致。

- [ ] **Step 2: 推送并核对标签**

Run:

```bash
git push origin v1.0.0
git ls-remote origin refs/tags/v1.0.0 refs/tags/v1.0.0^{}
```

Expected: 远端存在标签对象和解引用后的提交，后者等于 `HEAD`。

### Task 6: 发布 GitHub v1.0.0 Release

**Files:**
- Upload: `.omo/package-release/HEU-Weighted-Average-Calculator-v1.0.0-windows-x64.zip`
- Upload: `.omo/package-release/SHA256SUMS.txt`

- [ ] **Step 1: 在已登录 GitHub 的浏览器创建 Release**

打开：

```text
https://github.com/Keruser/HEU-Weighted-Average-Calculator/releases/new
```

选择现有标签 `v1.0.0`，标题填写：

```text
v1.0.0｜全新界面与启动性能优化
```

Release 正文填写：

```markdown
首个正式稳定版。新版重新整理了界面层级，并显著减少首次启动等待。

## 主要更新

- 全新的深海军蓝与浅蓝灰界面，统计摘要和操作层级更清晰
- 控制器、视图与主题拆分，后续维护更简单
- 延迟加载数据处理模块，缩短启动等待
- 总览保留全部课程明细，并明确显示“计入/排除”状态
- 长文件路径下优先显示文件名末尾
- 增加启动、按钮状态、学期对比和课程明细回归测试

## 下载与使用

1. 下载 `HEU-Weighted-Average-Calculator-v1.0.0-windows-x64.zip`
2. 完整解压 ZIP，不要单独移动 EXE
3. 双击 `成绩均分计算器.exe`
4. 选择教务系统导出的 Excel 成绩表并计算

支持 Windows 10/11 x64。成绩表需包含 README 所列字段。

可使用 `SHA256SUMS.txt` 校验下载文件完整性。
```

- [ ] **Step 2: 上传资产并发布**

上传 Windows ZIP 与 `SHA256SUMS.txt`，保持非草稿、非预发布，并设置为 Latest，然后点击发布。

Expected: Release 页面显示 `v1.0.0`、`Latest` 和两个自有资产。

- [ ] **Step 3: 远端终检**

重新打开 Releases 页面并核对：

- Release URL 可访问。
- 标签为 `v1.0.0`，指向 README 提交。
- 标题与正文准确。
- 两个资产名称完全匹配，未上传单独 EXE。
- 本地 `git status -sb` 干净，`main` 与 `origin/main` 同步。
