# Frontend design state

## Current objective

优化现有 Tkinter 界面层级与可用性，并降低应用首个窗口出现前的同步导入成本。

## Locked decisions

- 保留 Tkinter、现有中文文案、计算规则和导出格式。
- 使用 `DESIGN.md` 中的学院工具视觉系统，不新增第三方 UI 依赖。
- pandas 与计算核心延迟到首次选择文件时加载。

## Design brief

主要用户是需要快速从教务 Excel 获取加权均分的学生。首要任务是选择文件、计算、理解计入/排除结果；次要任务是跨学期比较与导出。

## Inclusive personas

- 键盘用户：所有操作可通过 Tab、方向键和 Enter 完成。
- 低视力用户：正文与操作保持 AA 对比度，窗口可缩放，重点数据不依赖小字号。
- 认知负荷敏感用户：主流程保持单向，按钮有明确主次，空状态直接说明下一步。

## Verification matrix

- 自动测试：核心计算回归、启动模块延迟加载边界。
- 运行验证：导入耗时与首窗构建中位数前后对比。
- 桌面 QA：默认尺寸、最小尺寸、两个标签页、按钮状态、中文截断与键盘焦点。
- 最终审查：visual-qa、debugging 运行审计、review-work。

## Design debt register

- Tkinter 对高对比度模式和屏幕阅读器语义支持有限，记录于 `DESIGN.md` 第 8 节。

## Evidence index

- 基线截图：`.omo/evidence/frontend-refactor/baseline.png`
- 基线导入中位数：379.26 ms
- 基线首窗构建中位数：532.78 ms
