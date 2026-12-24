# 可复验记录

环境为 macOS / Apple Silicon，Blender 5.3.1，Cycles Metal。下列命令从工程根目录运行。为保护原始文件，手动试渲请在副本运行。单独渲染使用独立输出路径，帧编号与镜头 S01 一致。

```sh
blender --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 1 --python 08_preview/checks/inspect_rig.py
blender --background --factory-startup --disable-autoexec 01_project/Second_Landing.blend --threads 1 -o //../08_preview/review_main_#### -f 480
blender --background --factory-startup --disable-autoexec 03_cache/Baked.blend --threads 1 -o //../08_preview/review_replay_#### -f 480
```

run_output.txt 为本地生产、复测和本机另一目录复开时记录的原始输出节选，保留帧号、耗时、字节数和实测数据。生产时分批设置 Metal 设备并逐帧间歇。sequence.csv 记录全部帧的文件哈希与缩小后亮度。compare.csv 记录可编辑版与逐帧烘焙版分别渲染五个相同帧后的差异，按 8 位 RGB 计算误差，16 位文件另列校验值。不同设备与降噪实现可能产生细微差异。


## 逐项验证

请在保留 01 至 09 目录的完整副本根目录执行。命令中的 blender、python3 分别指向本机 Blender 和 Python 可执行文件。以下检查不保存工程修改。最后一项使用 Python 3 标准库读取全部文件。

~~~sh
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_rig.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/check_controller.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_sight.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/check_foley.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_transfer.py
python3 08_preview/checks/verify_package.py
~~~

[核验数据与读图说明](measurements.md) · [生产记录节选](run_output.txt)

## 完整目录复验的实测输出

macOS 27.2.1，Apple Silicon。每段保留实际运行命令及其原始结果行，省略机器目录、临时文件名、加载提示与重复进度行。复开使用出厂设置并禁用自动脚本。

在剪辑工程复验中，VSE 将 6 个位置单独输出为临时图片并按线性 RGB 抽样比较。MIX 行记录 16 秒内每声道的 768,000 个采样。silent_export_padding 指 Blender 临时导出 WAV 时追加的全零样本，逐个验证为静音。交付混音仍严格保留 16 秒。

~~~text
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_rig.py
Clearance {'flange_side': 4.999990791082376, 'housing_below_beam': 7.499508559703827, 'A_guide': 11.500000953674316, 'A_stops': 6.000012159347534, 'B_guide': 11.500000953674316, 'B_stops': 6.000012159347534}
Sample 1
Sample 240
Sample 480
Sample 720
Sample 960
KINEMATICS {"source": "Second_Landing.blend", "blender": "5.3.1", "frames": 960, "frame_rate": 60, "resolution": [1920, 1080], "objects": 573, "external_files": 0, "render_engine": "CYCLES", "samples": 16, "invalid_drivers": [], "outside_frame": [], "min_edge": 0.014106, "clearance_mm": {"flange_side": 4.999991, "housing_below_beam": 7.499509, "A_guide": 11.500001, "A_stops": 6.000012, "B_guide": 11.500001, "B_stops": 6.000012}, "max_abs": {"wrap_error_mm": 0.00034332, "tyre_gap_mm": 5.588e-05, "roll_err_mm": 0.00055075, "rail_skew_mm": 7.2e-07, "pulley_gap_mm": 4.7e-07, "joint_mm": 0.00023842, "lug_xy_mm": 0.0, "attached_bottom_gap_mm": 7.629e-05, "camera_m_per_frame": 0.10925896, "mesh_rolling_gap_mm": 0.05617016}, "initial": [1, 0.0, 4000.0, 100.00032186508179, 680.000305175781
TRACE OK 960 samples max_delta_per_column 0.0
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 01:43:02)
Blender quit
~~~

~~~text
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/check_controller.py
EDIT SLEW delta 0.035 response_error_m 5.331201499700045e-07
EDIT TRAVEL delta 0.083 response_error_m 2.384185791015625e-07
EDIT HOIST delta 0.042 response_error_m 0.0
CONTROL INPUT 572 placed objects 10 drivers 960 camera positions
Compared 7.621943950653076e-06 0
BAKE 572 53 7.621943950653076e-06 0
MESH 519d591880757dce17206e44427dd138109db9f1e7f5bb75ea6284876f017e34 221252 34
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 01:43:02)
Blender quit
~~~

~~~text
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_sight.py
SIGHT 120 [120, 9, 0.5, 0.2515298, 2.60127]
SIGHT 240 [240, 9, 0.5260057, 0.3254361, 3.30569]
SIGHT 360 [360, 9, 0.6392073, 0.2759261, 10.307]
SIGHT 480 [480, 9, 0.6405757, 0.3159181, 12.94077]
SIGHT 600 [600, 9, 0.5725493, 0.4015329, 7.08666]
SIGHT 720 [720, 9, 0.5005631, 0.5483354, 3.17063]
SIGHT 840 [840, 9, 0.4982243, 0.4035221, 2.64057]
SIGHT 960 [960, 9, 0.5, 0.3430225, 2.25382]
VISIBILITY {"frames": 960, "rays_per_frame": 9, "probe_positions": "cargo local x -0.30/0/+0.30 m, y -0.18/0/+0.18 m, z 0.132 m", "all_rays": 8640, "rays_first_hit_cargo": 8640, "min_visible": 9, "fully_blocked": [], "other_first_hits": {}}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 01:43:02)
Blender quit
~~~

~~~text
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/check_foley.py
FOLEY 48000 Hz stereo samples_per_channel 768000 peak_frame_last_second 907 max_pcm16_error 0
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 01:43:02)
Blender quit
~~~

~~~text
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/inspect_transfer.py
PROJECT Second_Landing.blend objects 573 files 0 QC 6 camera S01 / traveller
PROJECT Baked.blend objects 572 files 0 QC 6 camera S01 / traveller
TIMELINE 960 frames //../04_render/S01/ //../06_audio/02_Cycle_48k.wav start 1 end_inclusive 960
VSE 1 linear_RGB_mean 9.043978366207739e-07 peak 3.504753112792969e-05
VSE 260 linear_RGB_mean 3.006713882314216e-07 peak 3.4809112548828125e-05
VSE 480 linear_RGB_mean 4.118782044315594e-07 peak 3.600120544433594e-05
VSE 698 linear_RGB_mean 7.816704510332784e-07 peak 3.534555435180664e-05
VSE 907 linear_RGB_mean 6.462855139943713e-07 peak 3.528594970703125e-05
VSE 960 linear_RGB_mean 5.341389623936266e-07 peak 3.5703182220458984e-05
MIX samples 768000 channels 2 PCM16_peak_error 0.0 landing_frame 907 silent_export_padding 1024
TRANSFER OK 5.3.1 frames 960 audio 48000 stereo
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 01:43:02)
Blender quit
~~~

~~~text
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,duration,nb_frames,start_time,channels,sample_rate:format=duration -of compact=p=0:nk=0 07_output/Second_Landing.mp4
codec_name=h264|width=1920|height=1080|pix_fmt=yuv420p|r_frame_rate=60/1|start_time=0.000000|duration=16.000000|nb_frames=960
codec_name=aac|sample_rate=48000|channels=2|r_frame_rate=0/0|start_time=0.000000|duration=16.000000|nb_frames=751
duration=16.000000
~~~

~~~text
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,duration,nb_frames,start_time,channels,sample_rate:format=duration -of compact=p=0:nk=0 08_preview/S01_720p60.mp4
codec_name=h264|width=1280|height=720|pix_fmt=yuv420p|r_frame_rate=60/1|start_time=0.000000|duration=16.000000|nb_frames=960
codec_name=aac|sample_rate=48000|channels=2|r_frame_rate=0/0|start_time=0.000000|duration=16.000000|nb_frames=751
duration=16.000000
~~~

## 解码后逐帧校对

将高清成片和原图分别解码为 320 × 180 的 RGB 样本，依帧号比较。共 960 帧，平均每分量绝对差 2.3905，单帧最大平均差 2.8120，单位为 8 位色阶。AAC 解码后与源混音的相关系数为 0.999892。末秒峰值位于第 907 帧。详见 [media.csv](media.csv) 和 [media.json](media.json)。
