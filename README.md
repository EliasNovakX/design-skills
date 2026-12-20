# Design Skills · 中文视觉设计工作流

[下载全部技能与示例](https://github.com/EliasNovakX/design-skills/archive/refs/heads/main.zip)　/　[查看海报源文件](examples/night-ferry)　/　[运行校验](#运行校验)

![夜航 Night Ferry 音乐节横幅，荧光黄绿底色、黑色标题和镜面铬浪，左上角为独立合成的标志](examples/night-ferry/poster.png)

**把参考图变成可执行的版式，把选定的风格延展到一套物料，交付前核对原标。** 三个技能可以单独使用。上图是虚构音乐节「夜航」的示例，底图由 AI 生成，左上角的标志用仓库里的脚本按原尺寸合成。

| 你手里有什么 | 从这里开始 | 先看这个文件 |
| --- | --- | --- |
| 一张喜欢的海报，想换成自己的文案 | [视觉参考拆解](skills/visual-style-transfer/SKILL.md) | [如何拆网格、定位文字](skills/visual-style-transfer/references/grid-first-layout.md) |
| 一个主题，想探索不同金属质感 | [酸性金属视觉](skills/acid-metal-visual/SKILL.md) | [五种材质与构图预设](skills/acid-metal-visual/references/presets.md) |
| 一份已定稿的 Logo，要做系列物料 | [品牌视觉系列](skills/brand-visual-series/SKILL.md) | [交付前的检查步骤](skills/brand-visual-series/references/production-gates.md) |

## 安装与第一次使用

下载 ZIP 并解压。把需要的技能目录完整复制到目标项目的 `.agents/skills/` 中，保留 references 和 scripts 等子目录。只装一个时，目录结构如下。

```text
你的项目/
└── .agents/skills/acid-metal-visual/
    ├── SKILL.md
    └── references/presets.md
```

在该项目中打开新的 Codex 会话，输入下面任意一条对应的指令。也可以直接阅读技能文件，手动执行。看图需要支持图像输入的模型，出图需要图像生成工具。只有本页的合成与校验步骤依赖 Python 和 Pillow。

## 案例 · 用「夜航」做三次练习

### 01　把横幅改成竖版

附上[横幅底图](examples/night-ferry/background.png)，先看模型能否解释哪些信息应该保留。

> $visual-style-transfer 把这张横幅改成 4:5 海报。保留中文标题、英文名、时间和地点的阅读顺序。先给出 1080 × 1350 的布局坐标，再解释右侧金属环如何裁切。不要直接拉伸原图。

**检查点**　缩到手机宽度时能否先读到「夜航」，再找到 08.16、19:30 和 EAST PIER？如果时间太小，先缩短装饰线，给信息行留空间。

### 02　控制材质变化

> $acid-metal-visual 用 A04 荧光黑绿做一张 5:2 音乐节横幅。左侧 46% 放「夜航 / NIGHT FERRY」和「08.16 / 19:30 / EAST PIER」，左上角留空。右侧是一道卷成环的镜面铬浪，紫色只出现在反射边缘。再做一个变体，只把镜面铬换成半透明虹彩薄膜。

**检查点**　两版并排时，标题和信息行保持在同一位置。若需要精准对比，固定文字图层，只替换右侧素材。生成结果会随模型变化。

### 03　把标志放回成稿

附上[底图](examples/night-ferry/background.png)、[透明标志](examples/night-ferry/logo.png)和[位置清单](examples/night-ferry/placements.json)。

> $brand-visual-series 沿用底图尺寸。把 160 × 80 的原标放到左上角坐标 (35, 36)，保持透明边缘，不缩放。核对清单里的 SHA-256，输出 PNG 和校验报告。先交付这一张，等我确认后再延展票面。

## 运行校验

从解压后的仓库根目录运行。无需模型、API 密钥或自备素材。下面的命令会根据底图、标志和位置清单重建画面，与上方完整海报逐像素比较。

```sh
python -m pip install "Pillow>=9.1"
python skills/brand-visual-series/scripts/verify_locked_board.py --background examples/night-ferry/background.png --output examples/night-ferry/poster.png --manifest examples/night-ferry/placements.json --report report.json
```

看到 `"passed": true` 和 `"instances": 1` 表示通过。这里的 `--output` 指待检查的成稿。脚本保护已有报告，重复运行请使用新报告名。

**试一次失败**　把清单复制到同一目录，命名为 `shifted.json`，把 x 从 35 改成 36。将命令中的清单文件名换成 `shifted.json`，报告改成 `shifted-report.json`。这次应出现 `Final board differs from original-logo composite`，报告中显示 `"passed": false`。

<details>
<summary>换成自己的底图和标志（PowerShell）</summary>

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
</details>
