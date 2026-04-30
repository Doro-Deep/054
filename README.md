# 短视频素材批量剪辑与自动混剪工具 (Video Editor)

一个功能强大的Python短视频编辑工具，支持批量剪辑、自动混剪、特效添加等功能。适合练手项目和课程作业。

## 功能特性

### 🎬 视频处理核心功能
- **多视频片段自动拼接** - 支持多个视频文件的顺序拼接，可自定义转场效果
- **画面裁剪** - 支持按坐标裁剪和按中心点裁剪两种模式
- **画面缩放** - 支持按比例缩放和按目标尺寸缩放，保持宽高比
- **帧率调整** - 支持自定义输出帧率

### 🎵 音频处理功能
- **背景音乐批量配音** - 支持为单个或批量视频添加背景音乐
- **音频混合** - 支持视频原音和背景音乐的混合播放
- **音量调节** - 支持独立调节视频原音和背景音乐音量
- **淡入淡出** - 支持自定义淡入淡出时长
- **循环播放** - 背景音乐支持循环播放以匹配视频时长

### 📝 字幕处理功能
- **字幕批量自动添加** - 支持SRT和VTT格式字幕文件
- **字幕样式定制** - 支持字体、颜色、大小、描边、背景等样式设置
- **字幕样式预设** - 内置多种字幕样式预设（默认、经典、现代、简约、影院）
- **字幕延迟调整** - 支持字幕时间轴的整体调整

### ✨ 滤镜特效功能
- **色彩调整** - 亮度、对比度、饱和度、黑白、反色、复古棕褐色
- **几何变换** - 水平镜像、垂直翻转、旋转
- **艺术效果** - 暗角、高斯模糊、锐化、浮雕、边缘检测
- **转场特效** - 淡入、淡出、交叉淡入淡出
- **滤镜预设组合** - 电影感、复古、戏剧、柔和、夜视、暖色、冷色

### 📤 批量导出功能
- **多分辨率导出** - 支持同时导出多种分辨率的视频
- **导出配置预设** - 内置YouTube、TikTok、Instagram等平台预设
- **自定义导出参数** - 支持自定义编码器、比特率、帧率、分辨率
- **批量处理** - 支持并行导出多个视频文件
- **黑边处理** - 支持保持宽高比时添加黑边或居中裁剪

### 📋 任务队列管理
- **任务队列** - 支持任务的排队执行
- **任务优先级** - 支持低、正常、高、紧急四个优先级
- **任务状态跟踪** - 实时显示任务状态（等待、运行、暂停、完成、失败、取消）
- **进度监控** - 实时显示任务进度百分比和预计剩余时间
- **自动保存** - 队列状态自动保存，程序重启后可恢复
- **任务依赖** - 支持任务间的依赖关系

### 📑 模板保存复用
- **系统预设模板** - 内置TikTok短视频、YouTube、Instagram、教育课程、产品宣传、Vlog风格等模板
- **自定义模板** - 支持用户创建、编辑、删除自定义模板
- **模板分类** - 按社交媒体、教育、营销、Vlog、通用分类管理
- **模板搜索** - 支持按关键词搜索模板
- **模板收藏** - 支持收藏常用模板
- **模板导入导出** - 支持模板的导入和导出
- **使用统计** - 记录模板使用次数

### 🔐 权限分级管理
- **角色分级** - 访客、普通用户、编辑者、专业版用户、管理员、超级管理员
- **细粒度权限** - 视频编辑、音频处理、字幕处理、滤镜特效、导出、模板、任务、系统八大类权限
- **自定义权限** - 支持为用户添加额外的自定义权限
- **用户管理** - 支持用户的创建、编辑、删除、激活/禁用
- **配额管理** - 支持为不同角色设置不同的资源配额（项目数、存储空间、分辨率、导出次数）
- **默认账户** - 内置管理员账户（admin/admin123）和访客账户（guest/guest123）

## 项目结构

```
video_editor/
├── __init__.py                    # 包初始化文件
└── core/
    ├── __init__.py                # 核心模块初始化
    ├── video_processor.py         # 视频处理核心模块
    ├── audio_processor.py         # 音频处理模块
    ├── subtitle_processor.py      # 字幕处理模块
    ├── filter_processor.py        # 滤镜特效模块
    ├── export_processor.py        # 批量导出模块
    ├── task_queue.py              # 任务队列处理模块
    ├── template_manager.py        # 模板管理模块
    └── permission_manager.py      # 权限管理模块
main.py                             # 主程序入口
requirements.txt                    # 依赖配置
README.md                           # 本文件
```

## 安装教程

### 环境要求
- Python 3.7 或更高版本
- pip 包管理器

### 步骤1：安装依赖

```bash
# 进入项目目录
cd d:\ai_code\054

# 安装所有依赖
pip install -r requirements.txt
```

或者手动安装核心依赖：

```bash
# 核心视频处理库
pip install moviepy

# 图像处理库
pip install numpy Pillow

# 音频处理支持
pip install imageio imageio-ffmpeg

# 高级滤镜效果（可选）
pip install scipy

# 进度条显示
pip install tqdm
```

### 步骤2：验证安装

```bash
# 查看帮助信息
python main.py --help
```

如果显示帮助信息，说明安装成功。

## 使用示例

### 命令行模式

#### 1. 登录系统（可选）

```bash
# 使用管理员账户登录
python main.py login --username admin --password admin123

# 使用访客账户登录
python main.py login --username guest --password guest123
```

#### 2. 拼接多个视频

```bash
# 简单拼接
python main.py concat --videos video1.mp4 video2.mp4 video3.mp4 --output output.mp4

# 自定义分辨率和帧率
python main.py concat --videos video1.mp4 video2.mp4 --output output.mp4 --resolution 1920x1080 --fps 30
```

#### 3. 裁剪视频

```bash
# 按坐标裁剪
python main.py crop --video input.mp4 --output output.mp4 --x1 100 --y1 100 --x2 500 --y2 400

# 只指定左上角，右下角使用视频边界
python main.py crop --video input.mp4 --output output.mp4 --x1 50 --y1 50
```

#### 4. 缩放视频

```bash
# 按比例缩放（缩小一半）
python main.py resize --video input.mp4 --output output.mp4 --scale 0.5

# 按目标尺寸缩放
python main.py resize --video input.mp4 --output output.mp4 --width 1280 --height 720

# 只指定宽度，高度按比例调整
python main.py resize --video input.mp4 --output output.mp4 --width 640
```

#### 5. 添加背景音乐

```bash
# 基本用法
python main.py add_music --video input.mp4 --music bgm.mp3 --output output.mp4

# 自定义音量和淡入淡出
python main.py add_music --video input.mp4 --music bgm.mp3 --output output.mp4 --volume 0.3 --fade_in 3 --fade_out 3

# 不循环播放音乐
python main.py add_music --video input.mp4 --music bgm.mp3 --output output.mp4 --no_loop
```

#### 6. 添加字幕

```bash
# 基本用法（SRT格式）
python main.py add_subtitles --video input.mp4 --subtitle subtitle.srt --output output.mp4

# 使用VTT格式字幕
python main.py add_subtitles --video input.mp4 --subtitle subtitle.vtt --output output.mp4

# 使用不同的字幕样式
python main.py add_subtitles --video input.mp4 --subtitle subtitle.srt --output output.mp4 --style cinema
```

#### 7. 应用滤镜

```bash
# 应用黑白滤镜
python main.py apply_filter --video input.mp4 --filter grayscale --output output.mp4

# 应用复古棕褐色滤镜
python main.py apply_filter --video input.mp4 --filter sepia --output output.mp4

# 调整亮度
python main.py apply_filter --video input.mp4 --filter brightness --output output.mp4 --params factor=1.5

# 调整对比度
python main.py apply_filter --video input.mp4 --filter contrast --output output.mp4 --params factor=1.3

# 应用暗角效果
python main.py apply_filter --video input.mp4 --filter vignette --output output.mp4 --params intensity=0.5
```

#### 8. 应用滤镜预设

```bash
# 应用电影感效果
python main.py apply_filter_preset --video input.mp4 --preset cinematic --output output.mp4

# 应用复古效果
python main.py apply_filter_preset --video input.mp4 --preset vintage --output output.mp4

# 应用戏剧效果
python main.py apply_filter_preset --video input.mp4 --preset dramatic --output output.mp4
```

#### 9. 导出到多个分辨率

```bash
# 使用默认预设（1080p、720p、480p）
python main.py export_multi --video input.mp4 --output_dir ./output

# 指定分辨率列表
python main.py export_multi --video input.mp4 --output_dir ./output --resolutions 1920x1080 1280x720 640x360

# 使用导出预设
python main.py export_multi --video input.mp4 --output_dir ./output --presets tiktok youtube_1080p instagram
```

#### 10. 查看视频信息

```bash
python main.py video_info --video input.mp4
```

#### 11. 列出可用预设

```bash
# 列出分辨率预设
python main.py list --type resolutions

# 列出可用滤镜
python main.py list --type filters

# 列出滤镜预设
python main.py list --type filter_presets

# 列出导出预设
python main.py list --type export_presets

# 列出可用模板
python main.py list --type templates
```

### Python API模式

除了命令行模式，你也可以直接在Python代码中使用API：

```python
from main import VideoEditorApp

# 创建应用实例
app = VideoEditorApp()

# 登录（可选）
app.login('admin', 'admin123')

# 拼接多个视频
app.concat_videos(
    video_files=['video1.mp4', 'video2.mp4'],
    output_file='output.mp4',
    resolution=(1920, 1080),
    fps=30.0
)

# 添加背景音乐
app.add_background_music(
    video_file='input.mp4',
    music_file='bgm.mp3',
    output_file='output_with_music.mp4',
    volume=0.3,
    fade_in=2.0,
    fade_out=2.0
)

# 添加字幕
app.add_subtitles(
    video_file='input.mp4',
    subtitle_file='subtitle.srt',
    output_file='output_with_subtitles.mp4',
    style_preset='cinema'
)

# 应用滤镜预设
app.apply_filter_preset(
    input_file='input.mp4',
    output_file='output_filtered.mp4',
    preset_name='cinematic'
)

# 多分辨率导出
app.export_to_multiple_resolutions(
    input_file='input.mp4',
    output_dir='./exports',
    presets=['1080p', '720p', '480p']
)
```

## 权限系统说明

### 用户角色

| 角色 | 权限级别 | 主要功能 |
|------|---------|---------|
| 访客 (Guest) | 最低 | 仅可查看模板和系统信息 |
| 普通用户 (User) | 基础 | 基础视频编辑、音频处理、字幕添加、基础导出 |
| 编辑者 (Editor) | 增强 | 视频拼接、转场特效、音频混合、批量导出、模板创建 |
| 专业版用户 (Professional) | 专业 | 4K导出、自定义导出配置、批量任务处理、模板分享 |
| 管理员 (Admin) | 管理 | 用户管理、系统配置、日志查看 |
| 超级管理员 (Super Admin) | 最高 | 所有权限 |

### 默认账户

- **管理员账户**:
  - 用户名: `admin`
  - 密码: `admin123`
  - 角色: 超级管理员

- **访客账户**:
  - 用户名: `guest`
  - 密码: `guest123`
  - 角色: 访客

### 权限类型

系统包含以下权限类别：

1. **视频编辑权限** - 视频裁剪、缩放、拼接、转场
2. **音频处理权限** - 音频混合、音量调节、淡入淡出
3. **字幕处理权限** - 字幕添加、编辑、样式定制
4. **滤镜特效权限** - 滤镜应用、自定义滤镜、滤镜预设
5. **导出权限** - 基础导出、高级导出、批量导出
6. **模板权限** - 模板查看、使用、创建、编辑、删除、分享
7. **任务权限** - 任务创建、编辑、删除、优先级设置
8. **系统权限** - 系统配置、用户管理、日志查看

## 模块详细说明

### 1. 视频处理模块 (video_processor.py)

**主要类和方法：**

- `VideoSegment` - 视频片段数据类，包含文件路径、时间范围、速度、音量、裁剪参数、缩放参数等
- `VideoComposition` - 视频组合配置类，定义多个视频片段的组合方式
- `VideoProcessor` - 视频处理器主类

**核心功能：**
- `load_video()` - 加载视频文件
- `process_segment()` - 处理单个视频片段（裁剪、缩放、速度调整）
- `concatenate_videos()` - 拼接多个视频片段
- `create_composition()` - 创建完整的视频组合
- `get_video_info()` - 获取视频文件信息

### 2. 音频处理模块 (audio_processor.py)

**主要类和方法：**

- `AudioTrack` - 音频轨道数据类
- `AudioComposition` - 音频组合配置类
- `AudioProcessor` - 音频处理器主类

**核心功能：**
- `load_audio()` - 加载音频文件
- `process_track()` - 处理单个音频轨道
- `mix_tracks()` - 混合多个音频轨道
- `add_background_music()` - 为视频添加背景音乐
- `batch_add_background_music()` - 批量为视频添加背景音乐
- `extract_audio_from_video()` - 从视频中提取音频

### 3. 字幕处理模块 (subtitle_processor.py)

**主要类和方法：**

- `SubtitleItem` - 字幕项数据类
- `SubtitleStyle` - 字幕样式配置类
- `SubtitleConfig` - 字幕配置类
- `SubtitleProcessor` - 字幕处理器主类

**核心功能：**
- `parse_srt()` - 解析SRT格式字幕
- `parse_vtt()` - 解析VTT格式字幕
- `load_subtitles()` - 加载字幕文件（自动识别格式）
- `create_subtitle_clip()` - 创建字幕剪辑
- `add_subtitles_to_video()` - 为视频添加字幕
- `batch_add_subtitles()` - 批量为视频添加字幕
- `generate_srt_file()` - 生成SRT格式字幕文件

### 4. 滤镜特效模块 (filter_processor.py)

**主要类和方法：**

- `FilterConfig` - 滤镜配置数据类
- `EffectConfig` - 特效配置数据类
- `FilterProcessor` - 滤镜处理器主类

**内置滤镜：**
- 色彩调整：亮度、对比度、饱和度、黑白、反色、棕褐色
- 几何变换：镜像、翻转、旋转
- 艺术效果：暗角、模糊、锐化、浮雕、边缘检测
- 转场特效：淡入、淡出、交叉淡入淡出

**核心功能：**
- `apply_filter()` - 应用单个滤镜
- `apply_multiple_filters()` - 应用多个滤镜
- `apply_preset()` - 应用滤镜预设组合
- `get_available_filters()` - 获取所有可用滤镜
- `get_available_presets()` - 获取所有可用滤镜预设

### 5. 批量导出模块 (export_processor.py)

**主要类和方法：**

- `ExportProfile` - 导出配置文件数据类
- `BatchExportConfig` - 批量导出配置类
- `ExportProcessor` - 导出处理器主类

**内置导出预设：**
- 社交媒体：YouTube、TikTok、Instagram
- 分辨率：4K、2K、1080p、720p、480p、360p
- 质量：高质量、平衡、快速导出

**核心功能：**
- `export_video()` - 导出单个视频
- `batch_export()` - 批量导出视频
- `export_to_multiple_resolutions()` - 导出到多个分辨率
- `create_profile_from_preset()` - 从预设创建导出配置

### 6. 任务队列模块 (task_queue.py)

**主要类和方法：**

- `TaskStatus` - 任务状态枚举
- `TaskPriority` - 任务优先级枚举
- `TaskProgress` - 任务进度数据类
- `Task` - 任务数据类
- `TaskQueue` - 任务队列主类

**核心功能：**
- `add_task()` - 添加任务到队列
- `get_task()` - 获取任务
- `update_task_progress()` - 更新任务进度
- `cancel_task()` - 取消任务
- `pause_task()` / `resume_task()` - 暂停/恢复任务
- `retry_task()` - 重试失败的任务
- `start()` / `stop()` - 启动/停止队列处理
- `get_queue_stats()` - 获取队列统计信息

### 7. 模板管理模块 (template_manager.py)

**主要类和方法：**

- `VideoSegmentTemplate` - 视频片段模板
- `AudioTrackTemplate` - 音频轨道模板
- `SubtitleTemplate` - 字幕模板
- `ExportProfileTemplate` - 导出配置模板
- `EditTemplate` - 完整编辑模板
- `TemplateManager` - 模板管理器主类

**核心功能：**
- `save_template()` - 保存模板
- `get_template()` - 获取模板
- `list_templates()` - 列出模板
- `search_templates()` - 搜索模板
- `delete_template()` - 删除模板
- `duplicate_template()` - 复制模板
- `toggle_favorite()` - 切换收藏状态
- `export_template()` / `import_template()` - 导出/导入模板

### 8. 权限管理模块 (permission_manager.py)

**主要类和方法：**

- `Permission` - 权限枚举
- `UserRole` - 用户角色枚举
- `User` - 用户数据类
- `PermissionManager` - 权限管理器主类

**核心功能：**
- `create_user()` - 创建用户
- `update_user()` - 更新用户信息
- `delete_user()` - 删除用户
- `authenticate()` - 用户认证
- `check_permission()` - 检查权限
- `require_permission()` - 权限检查装饰器
- `add_custom_permission()` - 添加自定义权限
- `change_user_role()` - 更改用户角色
- `activate_user()` / `deactivate_user()` - 激活/禁用用户

## 常见问题

### Q1: 安装时出现错误怎么办？

**A:** 确保已安装正确版本的Python（3.7+），然后尝试以下方法：

```bash
# 升级pip
python -m pip install --upgrade pip

# 安装依赖时使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: moviepy报错找不到ffmpeg怎么办？

**A:** 安装`imageio-ffmpeg`包，它包含了moviepy所需的ffmpeg二进制文件：

```bash
pip install imageio-ffmpeg
```

### Q3: 导出的视频没有声音怎么办？

**A:** 确保：
1. 原视频有音频轨道
2. 使用了正确的音频编码器（aac或mp3）
3. 音量没有设置为0

可以尝试添加`--audio_codec aac`参数。

### Q4: 如何添加自定义字体到字幕？

**A:** 在`SubtitleStyle`中设置`font`参数，指定字体名称或字体文件路径：

```python
style = SubtitleStyle(
    font='C:/Windows/Fonts/simhei.ttf',  # Windows黑体
    font_size=48,
    font_color='white'
)
```

### Q5: 支持哪些视频和音频格式？

**A:** 
- 视频格式：MP4、AVI、MOV、MKV、WebM、FLV
- 音频格式：MP3、WAV、AAC、OGG、FLAC、M4A
- 字幕格式：SRT、VTT

### Q6: 如何加快视频导出速度？

**A:** 可以尝试以下方法：
1. 使用更快的编码预设：`--preset veryfast` 或 `--preset ultrafast`
2. 降低分辨率或比特率
3. 使用多核CPU处理（在导出配置中设置`threads`参数）
4. 关闭其他占用资源的程序

### Q7: 如何创建自定义模板？

**A:** 使用Python API：

```python
from video_editor.core import EditTemplate, TemplateManager

# 创建模板管理器
manager = TemplateManager()

# 创建自定义模板
template = EditTemplate(
    name='我的自定义模板',
    description='用于快速剪辑的自定义模板',
    category='vlog',
    output_resolution=(1920, 1080),
    output_fps=30.0
)

# 保存模板
manager.save_template(template)

# 使用模板
manager.use_template(template.template_id, ['video1.mp4'], 'output.mp4')
```

### Q8: 如何添加新用户？

**A:** 使用Python API：

```python
from video_editor.core import PermissionManager, UserRole

# 创建权限管理器
manager = PermissionManager()

# 创建新用户
user = manager.create_user(
    username='newuser',
    password='password123',
    email='user@example.com',
    role=UserRole.USER,
    display_name='新用户'
)
```

## 版本历史

### v1.0.0 (2026-04-30)
- 初始版本发布
- 实现视频拼接、裁剪、缩放功能
- 实现音频混合和背景音乐添加
- 实现字幕自动添加和样式定制
- 实现多种滤镜特效
- 实现多分辨率批量导出
- 实现任务队列管理
- 实现模板保存复用
- 实现权限分级管理
- 添加详细的代码注释
- 提供完整的使用文档

## 技术栈

- **核心语言**: Python 3.7+
- **视频处理**: MoviePy
- **图像处理**: NumPy, Pillow
- **音频处理**: imageio-ffmpeg
- **高级滤镜**: SciPy（可选）
- **命令行**: argparse

## 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。

---

**适合练手和课程作业的完整项目！**

这个项目展示了：
- 模块化的Python编程
- 面向对象的设计思想
- 详细的代码注释规范
- 完整的文档编写
- 实际项目的架构设计
- 权限系统的实现
- 任务队列的设计
- 模板系统的实现
