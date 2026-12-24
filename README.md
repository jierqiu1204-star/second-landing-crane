# 第二个落点　/　SECOND LANDING

**16.000 秒　·　60 fps　·　1920 × 1080　·　连续长镜头**

[下载高清有声成片](https://github.com/jierqiu1204-star/second-landing-crane/releases/download/SL-v1.0/Second_Landing.mp4)　·　[查看 720p 小样](08_preview/S01_720p60.mp4)　·　[完整工程与 960 张原图](https://github.com/jierqiu1204-star/second-landing-crane/tree/c19b13f405ac768960eb49a473eddd1c7e2b8e89)　·　[分包下载](https://github.com/jierqiu1204-star/second-landing-crane/releases/tag/SL-v1.0)

![A 台启动、塔臂回转、B 台落座](08_preview/Contact_sheet.jpg)

货箱已经挂好。A 台亮起琥珀色信号灯，卷扬机带动吊具上升。镜头跟着钢绳向上，拉开至整座塔吊。塔臂回转 60°，小车向外移动 1.6 米。货箱落在 B 台的白色定位线上，青绿色到位灯亮起。

## 从这里开始

| 想做什么 | 打开 |
|---|---|
| 查看成片 | [1080p60 MP4](https://github.com/jierqiu1204-star/second-landing-crane/releases/download/SL-v1.0/Second_Landing.mp4)，原速 16 秒，含机械拟音 |
| 修改模型和动画 | [Second_Landing.blend](01_project/Second_Landing.blend)，Blender 5.3.1，内置材质和字体，不需要安装外部插件 |
| 打开剪辑时间线 | [先配齐原图和声音](05_edit/Read_me.md)，再打开 Conform.blend |
| 检查骨骼与机械动作 | [控制与参数](03_cache/Mechanical_parameters.csv) · [运动曲线图](08_preview/Kinematics.png) · [烘焙回放](03_cache/Baked.blend) |
| 逐帧比对 | [五组同帧核对图](08_preview/Rerender_pairs.jpg) · [实测表](08_preview/checks/measurements.md) · [验证方法](08_preview/checks/verification.md) |
| 浏览交付和权属资料 | [清单](manifest.json) · [分镜表](shotlist.csv) · [候选清单](candidate.csv) · [权属与授权](09_rights/Rights.md) · [合同附件](09_rights/Schedule.md) |

## 获取全部文件

当前 main 版本提供可直接编辑的三维工程、烘焙回放、剪辑工程、声音和核验资料。高清成片、全部原图和全分辨率配对图位于同一仓库的 [complete 版本](https://github.com/jierqiu1204-star/second-landing-crane/tree/c19b13f405ac768960eb49a473eddd1c7e2b8e89)。**请先取得完整版，再打开剪辑时间线或核验全套清单。** 两种取件方法均建议预留约 18.2 GB 可用空间。

**方法一　用 Git 取回完整版**

~~~sh
git clone --config core.autocrlf=false --depth 1 --single-branch --branch complete https://github.com/jierqiu1204-star/second-landing-crane.git Second_Landing
cd Second_Landing
git rev-parse HEAD
python3 08_preview/checks/verify_package.py
~~~

完整提交为 `c19b13f405ac768960eb49a473eddd1c7e2b8e89`。实际交付树共 1014 个文件，约 8.62 GB。文件逐项记录在 [manifest.json](manifest.json) 与 [SHA256SUMS](SHA256SUMS)。

**方法二　使用独立分包**

[分包清单](04_render/S01/Frames.md)提供 1 个核心包和 24 个原图包。把 [restore.py](https://github.com/jierqiu1204-star/second-landing-crane/releases/download/SL-v1.0/restore.py) 和 [Transport.json](https://github.com/jierqiu1204-star/second-landing-crane/releases/download/SL-v1.0/Transport.json) 放到一个空目录，使用 Python 3.9 或更高版本。下列命令从 GitHub 分批下载，逐包验证后，在新的 Second_Landing 目录恢复工程。也可先[查看还原脚本](restore.py)和[文件清单](Transport.json)。

~~~sh
python3 restore.py --download
~~~

如果已手动下载全部 ZIP 到 Parts 目录，可离线执行 `python3 restore.py --parts Parts`。恢复工具不会覆盖已存在的输出目录。下载中断时可重跑相同命令。也可以将全部 ZIP 直接解压到同一个上级目录，保留 Second_Landing 及下级结构。

## 核对原件

| 核验对象 | SHA-256 |
|---|---|
| 完整工程清单 | 61da92b98fb696a2b55a15e74b3a8fd2d5f65d4ed73e36ef00eefb72767cefbe |
| 交付成片 | dd8ae73b61465e1e1ffae605d81339b8293dc1bef08c9c80a5c1750aa3ed5941 |
| 核心分包 | e6d14d43f12bc309cbebef2cf5e7aa1f95e7bb036d204fb52c4ba60abe9f8f4f |

[全套工程说明](https://github.com/jierqiu1204-star/second-landing-crane/blob/c19b13f405ac768960eb49a473eddd1c7e2b8e89/README.md) · [源文件与校验依据](09_rights/Evidence.md) · [运输清单](Transport.json)
