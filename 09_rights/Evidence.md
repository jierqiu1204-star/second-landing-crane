# 许可依据与制作凭证

对应《第二个落点》版本 1。来源按本次制作实际使用的项目列出。以下为条文定位、随包材料和校验值，不包含任何账户令牌、付款记录或第三方软件副本。

## 1　辅助生成与拟音

[OpenAI 使用条款](https://openai.com/policies/terms-of-use/#content) 的 Content 部分说明输入和输出的权利范围，以及不同用户输出可能相似的限制。具体账户同时受其适用的[服务条款](https://openai.com/policies/service-terms/)约束。此处使用 Codex 辅助制作，使用 Sound 单独生成机械拟音。未录用语音对话、真人声音、曲库、歌曲或参考片音轨。

| 环节 | 交付路径 | SHA-256 |
|---|---|---|
| 生成音效原件 | 06_audio/01_Mechanical_Source.wav | 49cd55cafc67b53340473794a62642d204b2da559475f090969356a22dd3c940 |
| 对齐与混音 | 06_audio/02_Cycle_48k.wav | c02e07d386dc35692de0f75f8ff94d33ecafc69a1c7a60cfd6ab3f9bbc5caacd |

两份文件均为 PCM 16 位、双声道、48 kHz，每声道 768,000 个采样。开关音前移 130 毫秒，落座音前移 72 毫秒，两处各有交叉过渡，随后做电平包络与收尾。最后一秒的峰值在第 907 帧。时间表见 [Cue_sheet.csv](../06_audio/Cue_sheet.csv)。[check_foley.py](../08_preview/checks/check_foley.py) 从源音频在内存复算对齐与电平，逐个采样与混音核对。它不写新音频。文件哈希用于辨认副本，生成与处理方式由制作记录说明。

## 2　工程文字

[Blender 5.3 手册的文字属性页](https://docs.blender.org/manual/en/latest/modeling/texts/properties.html) 的 Font 段将 Bfont 列为内建字体。本工程文字保留在字体对象中。检查工具核对源文件与回放文件的字体路径、链接库和外部资源路径。无需另装商业字体。Blender 的程序许可见[项目许可说明](https://www.blender.org/about/license/)和随软件安装的许可文件。

## 3　图表排版

[macOS 27 软件许可协议](https://images.apple.com/legal/sla/docs/macOS27.pdf) 第 2.E 节区分字体显示、打印与嵌入。[系统字体清单](https://support.apple.com/en-la/127491)可核对字族。联系表、对照图与运动曲线图使用本机系统字体渲出像素，字体文件未嵌入交付件，也不作为可再分发资产提供。买方在其他系统打开图片、视频和源场景时无需安装本机字库。

## 4　工具与公开下载

Blender 5.3.1 完成建模、渲染和序列编辑。Python、NumPy 与 Pillow 用于核验和图表。FFmpeg 7.1.1 编码，ffprobe n7.1 读取媒体头。交付包未包含这些软件的二进制文件。可核对 [Python](https://docs.python.org/3/license.html)、[NumPy](https://numpy.org/doc/stable/license.html)、[Pillow](https://pillow.readthedocs.io/en/stable/about.html#license) 与 [FFmpeg](https://ffmpeg.org/legal.html) 的项目许可页面。

[GitHub 仓库许可说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)区分公开查看、派生仓库与单独授予许可。项目未附加可自由商业使用的通用授权。委托双方的交付与归属见 [Rights.md](Rights.md)。
