# Design Skills · 中文视觉设计工作流

从一张参考图到一套品牌物料。三个技能可以单独使用，也可以先拆解参考图，再探索风格，最后用原始 Logo 制作系列成稿。

| 遇到的问题 | 选用技能 | 可以得到什么 |
| --- | --- | --- |
| 喜欢参考图的节奏，换上自己的文案就乱了 | [视觉参考拆解](skills/visual-style-transfer/SKILL.md) | 梳理网格、层级、留白和阅读顺序，区分要保留的规律与要替换的内容 |
| 做到第三张海报，Logo 和版式都变了 | [品牌视觉系列](skills/brand-visual-series/SKILL.md) | 先确认样张，再逐页延展，用脚本合成和核对原标 |
| 想做液态金属视觉，结果每次都像同一种银色字效 | [酸性金属视觉](skills/acid-metal-visual/SKILL.md) | 分别控制材质、反射、色彩和字形，探索不同方向 |

## 使用方法

下载并解压仓库，将需要的技能文件夹完整复制到项目的 `.agents/skills/` 下。例如 `.agents/skills/visual-style-transfer/SKILL.md`。在支持技能的 Codex 环境中开启新会话，用下面的示例调用。也可以直接阅读各目录中的 SKILL.md 和 references，手动执行流程。

图片分析需要能看图的模型，直接出图需要另备图像生成工具。只有 Logo 脚本需要 Python 和 Pillow。

## 试做一场「夜航」电子音乐节

**1 · 拆参考**　附上你有权使用的版式参考图。

> $visual-style-transfer 只借鉴参考图的阅读顺序与留白。主标题用「夜航」，副标题用「河岸电子音乐节」，另有 08.16 / 19:30 / 东岸码头。给我一份 4:5 海报布局，标出各区域比例，以及标题变长时怎么调整。

**2 · 定风格**　沿用上一步的布局。

> $acid-metal-visual 为「夜航」做两版主视觉提示词。一版让冷银金属像水面一样起伏，一版用虹彩薄膜表现声波。两版都留出日期和地点区域，缩成手机缩略图后仍要看清标题。

**3 · 做系列**　附上确认的主视觉与透明 PNG 原标。

> $brand-visual-series 先做一张 4:5 阵容海报，原标独立合成。等我确认后再做 9:16 入场指引和横版票面。统一标题字形和配色，分别检查时间、地点和 Logo。

## 单独使用 Logo 校验工具

准备无 ICC 配置的 RGB/RGBA 底图 bg.png 和透明原标 logo.png。下列命令在仓库根目录使用 PowerShell 运行，原标按原尺寸放在距左、上边缘各 40 像素处。请预留足够空间，输出使用新文件名。

```powershell
python -m pip install Pillow
$dir = "skills/brand-visual-series/scripts"
$hash = (Get-FileHash logo.png -Algorithm SHA256).Hash
python "$dir/compose_locked_logo.py" --background bg.png --logo logo.png --sha256 $hash --x 40 --y 40 --output board.png
@{placements=@(@{logo="logo.png";sha256=$hash;x=40;y=40})} | ConvertTo-Json -Depth 4 | Set-Content placements.json -Encoding ascii
python "$dir/verify_locked_board.py" --background bg.png --output board.png --manifest placements.json --report report.json
```

查看 report.json 的 passed 字段。校验器按清单重建合成图，逐像素比对整张成稿。合成后再改字或调色也会导致失败。它无法识别未声明的商标或判断设计质量。请在确认原标时保存哈希值，复核时沿用该值。