# 第二个落点　/　SECOND LANDING

**一条连续长镜头 · 16 秒 · 60 fps · 1920 × 1080**

琥珀色 A 台发出启动信号，吊具提起货箱。小车沿塔臂外移，塔臂带载回转 60°，白色定位线对准 B 台，箱底接触台面后到位灯亮起。

[直接看成片](07_output/Second_Landing.mp4) · [看小样](08_preview/S01_720p60.mp4) · [检查轨迹](08_preview/Kinematics.png) · [复验说明](08_preview/checks/verification.md)

![起吊前、回转中、落座后](08_preview/Contact_sheet.jpg)

## 打开与修改

1. 保持目录相对位置，用 Blender 5.3.1 打开 `01_project/Second_Landing.blend`。无需联网或启用自动运行脚本。小键盘 0 切换相机视图。检查帧可选 1、260、480、698 和 960。
2. 在大纲中选中 `CRANE | Pose controls`，打开视图叠加（视图右上角两个相交的圆），切换到姿态模式。按小键盘 0 退出相机视角后，可选中骨骼并按小键盘小数点聚焦。SLEW 控制局部 Z 旋转，TRAVEL 控制局部 X 位移，HOIST 控制局部 Z 位移。轮轴、卷筒、滑轮及直绳会随之更新。需要查看接触点时，在大纲的筛选器中显示“在视图中禁用”列，再打开 11 / QC 集合的显示器图标。保持该集合的渲染开关关闭。相机跟随回转坐标系，镜头和目标各有动画曲线。
3. 需要固定播放时打开 `03_cache/Baked.blend`。它保留逐帧对象动画。修改原工程后需要重做烘焙和逐帧序列。详见 Mechanical_parameters.csv 和 Trajectory_60Hz.csv。
4. 渲染选用 Cycles，1920×1080，60 fps，AgX / Medium High Contrast，曝光 −0.48，最高 16 个采样，关闭运动模糊。逐帧输出到 `//../04_render/S01/SL_`，RGB PNG 16 位。工程默认单线程，渲染设备可在本地选择。开始试渲前请在副本修改输出路径，以免覆盖原图。
5. 机械拟音的原件和 48 kHz 双声道时间线文件位于 06_audio。剪辑工程与成片文件以根目录实际清单为准。

## 复验

在工程根目录运行 `blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_rig.py`。脚本会在临时目录重算并核对随附的记录，不改动工程。路径未绑定到特定电脑。

实测轮心至轨顶的法向距离减去名义轮径的一半，最大绝对差为 0.000056 mm，变长绳段守恒误差 0.000343 mm，B 台中心偏差 0.000238 mm。已核对 549,120 组对象变换，烘焙副本最大矩阵元素偏差 0.00000762。数值用于动画工程的连续性检查，不能作为实际设备的工程精度指标。

## 清单与授权

`shotlist.csv` 记录一镜的帧范围，`candidate.csv` 记录软件版本与输出规则。资源、声音和权属说明位于 02_assets、06_audio 和 09_rights。[交付合同附件](09_rights/Schedule.md)逐项列出交付范围，并对应[创作和授权说明](09_rights/Rights.md)与[许可证据](09_rights/Evidence.md)。

## 模型接触复查

四个滚轮各用 72 段圆周。对每帧每个车轮，将踏面全部顶点按实际轮角旋转，计算最低点到轨面的距离。全片最大绝对差为 0.0562 mm，在 0.2 mm 以内。`mesh_rolling_gap_mm` 记录这项网格测量。`tyre_gap_mm` 记录按名义半径计算的轴心约束误差。

轨头外侧与轮缘内侧的横向净距为 5.00 mm，车体上缘与梁下方附件之间的高度差为 7.50 mm。按垂直起降时货箱低位表面的包围范围计算，A 台导向块与挡块分别至少留出 11.50 和 6.00 mm，B 台对应值为 11.50 和 6.00 mm。完整数据在 08_preview/checks/rig.json。08_preview/Kinematics.png 中的俯视轨迹、三轴位置曲线与间隙数值来自同一次测量。

## 成片与校对

播放 07_output/Second_Landing.mp4。05_edit/Conform.blend 以相对路径读取全部 960 张原始图和已对齐声音。08_preview 备有低码率小样、首中尾联系表和五帧对照。

[查看动作时间表、机构间隙与同帧误差](08_preview/checks/measurements.md) · [完整校验方法](08_preview/checks/verification.md) · [分镜表](shotlist.csv) · [候选清单](candidate.csv)
