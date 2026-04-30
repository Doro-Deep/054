# -*- coding: utf-8 -*-
"""
字幕处理模块
实现字幕批量自动添加、字幕样式定制、字幕同步等功能
"""

import os
import re
from typing import List, Tuple, Optional, Union, Dict
from dataclasses import dataclass, field
from pathlib import Path

# 字幕处理库导入
try:
    from moviepy.editor import TextClip, CompositeVideoClip, ColorClip, ImageClip
    from moviepy.video.tools.subtitles import SubtitlesClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False

# 检查 PIL/Pillow 是否可用（作为 ImageMagick 的备选方案）
try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# 检查 ImageMagick 是否可用
IMAGEMAGICK_AVAILABLE = False
if MOVIEPY_AVAILABLE:
    try:
        # 尝试创建一个简单的 TextClip 来检测 ImageMagick
        from moviepy.config import get_setting
        # 检查 IMAGEMAGICK_BINARY 设置
        imagmagick_path = get_setting("IMAGEMAGICK_BINARY")
        if imagmagick_path and os.path.exists(imagmagick_path):
            IMAGEMAGICK_AVAILABLE = True
    except:
        # 如果配置检查失败，尝试实际创建一个 TextClip
        try:
            test_clip = TextClip("test", fontsize=10)
            test_clip.close()
            IMAGEMAGICK_AVAILABLE = True
        except:
            IMAGEMAGICK_AVAILABLE = False


@dataclass
class SubtitleItem:
    """
    字幕项数据类
    用于存储单个字幕的内容和时间信息
    """
    text: str  # 字幕文本
    start_time: float  # 开始时间（秒）
    end_time: float  # 结束时间（秒）
    index: int = 0  # 字幕序号


@dataclass
class SubtitleStyle:
    """
    字幕样式配置类
    用于配置字幕的外观样式
    """
    font: str = 'Arial'  # 字体
    font_size: int = 48  # 字体大小
    font_color: str = 'white'  # 字体颜色
    stroke_color: str = 'black'  # 描边颜色
    stroke_width: int = 2  # 描边宽度
    bg_color: Optional[str] = None  # 背景颜色（None表示透明）
    bg_opacity: float = 0.7  # 背景透明度（0.0-1.0）
    position: str = 'bottom'  # 位置：'top', 'center', 'bottom', 'custom'
    custom_position: Optional[Tuple[float, float]] = None  # 自定义位置（x, y），相对于视频尺寸的比例
    line_spacing: int = 10  # 行间距
    padding_x: int = 20  # 水平内边距
    padding_y: int = 10  # 垂直内边距
    alignment: str = 'center'  # 对齐方式：'left', 'center', 'right'
    scale_to_video: bool = True  # 是否根据视频尺寸缩放字幕


@dataclass
class SubtitleConfig:
    """
    字幕配置类
    用于配置字幕文件的处理参数
    """
    file_path: Optional[str] = None  # 字幕文件路径（SRT/VTT格式）
    items: List[SubtitleItem] = field(default_factory=list)  # 字幕项列表
    style: SubtitleStyle = field(default_factory=SubtitleStyle)  # 字幕样式
    language: str = 'zh-CN'  # 语言
    delay: float = 0.0  # 字幕延迟（秒，正数为延迟，负数为提前）
    scale_to_video: bool = True  # 是否根据视频尺寸缩放字幕


class SubtitleProcessor:
    """
    字幕处理器类
    提供字幕解析、样式定制、字幕添加等核心功能
    """

    # 支持的字幕格式
    SUPPORTED_FORMATS = ['.srt', '.vtt', '.ass', '.ssa']

    # 预设字幕样式
    STYLE_PRESETS = {
        'default': {
            'font': 'Arial',
            'font_size': 48,
            'font_color': 'white',
            'stroke_color': 'black',
            'stroke_width': 2,
            'bg_color': None,
            'position': 'bottom',
            'alignment': 'center'
        },
        'classic': {
            'font': 'Arial',
            'font_size': 42,
            'font_color': 'yellow',
            'stroke_color': 'black',
            'stroke_width': 3,
            'bg_color': None,
            'position': 'bottom',
            'alignment': 'center'
        },
        'modern': {
            'font': 'Arial',
            'font_size': 48,
            'font_color': 'white',
            'stroke_color': None,
            'stroke_width': 0,
            'bg_color': 'black',
            'bg_opacity': 0.8,
            'position': 'bottom',
            'alignment': 'center'
        },
        'minimal': {
            'font': 'Arial',
            'font_size': 36,
            'font_color': 'white',
            'stroke_color': None,
            'stroke_width': 0,
            'bg_color': None,
            'position': 'bottom',
            'alignment': 'center'
        },
        'cinema': {
            'font': 'Arial',
            'font_size': 52,
            'font_color': 'white',
            'stroke_color': 'black',
            'stroke_width': 4,
            'bg_color': None,
            'position': 'bottom',
            'alignment': 'center'
        }
    }

    def __init__(self):
        """
        初始化字幕处理器
        检查必要的依赖库并提供友好的错误提示
        """
        if not MOVIEPY_AVAILABLE:
            raise ImportError(
                "moviepy库未安装，请运行: pip install moviepy"
            )
        
        # 检查文字渲染能力
        self._check_text_rendering_capability()

    def _check_text_rendering_capability(self):
        """
        检查文字渲染能力
        ImageMagick 是 moviepy TextClip 的主要后端，
        PIL/Pillow 可作为备选方案
        """
        self.use_pil_fallback = False
        
        if not IMAGEMAGICK_AVAILABLE:
            if PIL_AVAILABLE:
                print("警告: ImageMagick 未安装或配置错误。")
                print("将使用 PIL/Pillow 作为备选方案渲染字幕文字。")
                print("注意: PIL 模式不支持描边、渐变等高级文字效果。")
                print("建议安装 ImageMagick 以获得完整功能。")
                self.use_pil_fallback = True
            else:
                print("警告: ImageMagick 和 PIL/Pillow 都不可用。")
                print("字幕渲染功能将无法使用。")
                print("请安装 ImageMagick 或运行: pip install Pillow")

    def parse_srt(self, file_path: str) -> List[SubtitleItem]:
        """
        解析SRT格式字幕文件
        
        参数:
            file_path: SRT文件路径
            
        返回:
            字幕项列表
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"字幕文件不存在: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # SRT格式解析
        # 格式:
        # 1
        # 00:00:01,000 --> 00:00:04,000
        # 字幕文本

        items = []
        # 使用正则表达式匹配字幕块
        pattern = r'(\d+)\s*\n(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})\s*\n(.*?)(?:\n\n|\Z)'
        matches = re.findall(pattern, content, re.DOTALL)

        for match in matches:
            index = int(match[0])
            start_time = self._time_to_seconds(match[1].replace(',', '.'))
            end_time = self._time_to_seconds(match[2].replace(',', '.'))
            text = match[3].strip()

            items.append(SubtitleItem(
                text=text,
                start_time=start_time,
                end_time=end_time,
                index=index
            ))

        return items

    def parse_vtt(self, file_path: str) -> List[SubtitleItem]:
        """
        解析VTT格式字幕文件
        
        参数:
            file_path: VTT文件路径
            
        返回:
            字幕项列表
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"字幕文件不存在: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        items = []
        # 跳过WEBVTT头部
        i = 0
        while i < len(lines) and not lines[i].strip().startswith('0'):
            i += 1

        current_index = 1
        while i < len(lines):
            line = lines[i].strip()

            # 跳过空行
            if not line:
                i += 1
                continue

            # 解析时间戳
            if '-->' in line:
                start_str, end_str = line.split('-->')
                start_time = self._vtt_time_to_seconds(start_str.strip())
                end_time = self._vtt_time_to_seconds(end_str.strip())

                # 收集字幕文本
                i += 1
                text_parts = []
                while i < len(lines) and lines[i].strip() and '-->' not in lines[i]:
                    text_parts.append(lines[i].strip())
                    i += 1

                text = '\n'.join(text_parts)

                items.append(SubtitleItem(
                    text=text,
                    start_time=start_time,
                    end_time=end_time,
                    index=current_index
                ))

                current_index += 1
            else:
                i += 1

        return items

    def _time_to_seconds(self, time_str: str) -> float:
        """
        将时间字符串转换为秒数
        
        参数:
            time_str: 时间字符串，格式为 HH:MM:SS.mmm
            
        返回:
            秒数
        """
        try:
            if '.' in time_str:
                time_part, ms_part = time_str.split('.')
            else:
                time_part = time_str
                ms_part = '000'

            hours, minutes, seconds = map(int, time_part.split(':'))
            milliseconds = int(ms_part)

            total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000
            return total_seconds
        except:
            return 0.0

    def _vtt_time_to_seconds(self, time_str: str) -> float:
        """
        将VTT时间字符串转换为秒数
        
        参数:
            time_str: VTT时间字符串
            
        返回:
            秒数
        """
        # VTT格式可能是 MM:SS.mmm 或 HH:MM:SS.mmm
        if time_str.count(':') == 2:
            # HH:MM:SS.mmm
            return self._time_to_seconds(time_str.replace(',', '.'))
        else:
            # MM:SS.mmm
            try:
                if '.' in time_str:
                    time_part, ms_part = time_str.split('.')
                else:
                    time_part = time_str
                    ms_part = '000'

                minutes, seconds = map(int, time_part.split(':'))
                milliseconds = int(ms_part)

                total_seconds = minutes * 60 + seconds + milliseconds / 1000
                return total_seconds
            except:
                return 0.0

    def load_subtitles(self, file_path: str) -> List[SubtitleItem]:
        """
        加载字幕文件（自动识别格式）
        
        参数:
            file_path: 字幕文件路径
            
        返回:
            字幕项列表
        """
        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == '.srt':
            return self.parse_srt(file_path)
        elif file_ext == '.vtt':
            return self.parse_vtt(file_path)
        else:
            raise ValueError(f"不支持的字幕格式: {file_ext}")

    def create_subtitle_clip(self, item: SubtitleItem, style: SubtitleStyle,
                              video_size: Tuple[int, int]):
        """
        创建单个字幕剪辑
        根据可用的后端选择不同的渲染方式：
        - 首选 ImageMagick (通过 moviepy TextClip)
        - 备选 PIL/Pillow
        
        参数:
            item: 字幕项
            style: 字幕样式
            video_size: 视频尺寸（宽，高）
            
        返回:
            字幕剪辑对象 (TextClip 或 ImageClip)
        """
        # 计算字体大小（根据视频尺寸缩放）
        if style.scale_to_video:
            scale_factor = video_size[1] / 1080  # 基于1080p基准
            font_size = int(style.font_size * scale_factor)
        else:
            font_size = style.font_size

        # 根据可用的后端选择渲染方式
        if self.use_pil_fallback:
            # 使用 PIL/Pillow 作为备选方案
            return self._create_subtitle_clip_pil(item, style, video_size, font_size)
        else:
            # 使用 ImageMagick (首选方案，功能更完整)
            return self._create_subtitle_clip_imagemagick(item, style, font_size)

    def _create_subtitle_clip_imagemagick(self, item: SubtitleItem, 
                                            style: SubtitleStyle, font_size: int):
        """
        使用 ImageMagick 创建字幕剪辑（首选方案）
        支持描边、渐变等高级文字效果
        
        参数:
            item: 字幕项
            style: 字幕样式
            font_size: 字体大小
            
        返回:
            TextClip对象
        """
        # 创建文本剪辑
        # 注意: method='label' 需要 ImageMagick 正确配置
        # method='caption' 也需要 ImageMagick，但允许指定尺寸自动换行
        
        text_clip_params = {
            'txt': item.text,
            'font': style.font,
            'fontsize': font_size,
            'color': style.font_color,
            'align': style.alignment,
            'interline': style.line_spacing,
            'method': 'label'  # 'label' 自动调整尺寸，'caption' 需指定 size
        }
        
        # 只有当 stroke_width > 0 时才添加描边参数
        # 这可以避免某些 ImageMagick 版本的兼容性问题
        if style.stroke_width > 0 and style.stroke_color:
            text_clip_params['stroke_color'] = style.stroke_color
            text_clip_params['stroke_width'] = style.stroke_width
        
        try:
            text_clip = TextClip(**text_clip_params)
        except Exception as e:
            # 如果 'label' 方法失败，尝试 'caption' 方法
            # 'caption' 方法在某些 ImageMagick 配置下更稳定
            print(f"警告: 使用 'label' 方法创建字幕失败，尝试 'caption' 方法...")
            print(f"错误信息: {str(e)}")
            
            # 估算文本尺寸
            estimated_width = len(item.text) * font_size * 0.6
            estimated_height = font_size * 2
            
            text_clip_params['method'] = 'caption'
            text_clip_params['size'] = (int(estimated_width), int(estimated_height))
            
            text_clip = TextClip(**text_clip_params)

        # 添加背景
        if style.bg_color:
            # 创建背景剪辑
            bg_width = text_clip.size[0] + style.padding_x * 2
            bg_height = text_clip.size[1] + style.padding_y * 2
            bg_clip = ColorClip(
                size=(bg_width, bg_height),
                color=style.bg_color,
                ismask=False
            )
            
            # 设置背景透明度
            if style.bg_opacity < 1.0:
                bg_clip = bg_clip.set_opacity(style.bg_opacity)
            
            # 组合背景和文字
            text_clip = CompositeVideoClip([
                bg_clip.set_position(('center', 'center')),
                text_clip.set_position(('center', 'center'))
            ], size=(bg_width, bg_height))

        # 设置持续时间
        text_clip = text_clip.set_duration(item.end_time - item.start_time)

        return text_clip

    def _create_subtitle_clip_pil(self, item: SubtitleItem, style: SubtitleStyle,
                                    video_size: Tuple[int, int], font_size: int):
        """
        使用 PIL/Pillow 创建字幕剪辑（备选方案）
        不支持描边等高级效果，但不需要 ImageMagick
        
        参数:
            item: 字幕项
            style: 字幕样式
            video_size: 视频尺寸
            font_size: 字体大小
            
        返回:
            ImageClip对象
        """
        if not PIL_AVAILABLE:
            raise RuntimeError(
                "字幕渲染失败: ImageMagick 和 PIL/Pillow 都不可用。\n"
                "请安装 ImageMagick 或运行: pip install Pillow\n"
                "ImageMagick 下载地址: https://imagemagick.org/script/download.php"
            )

        # 解析颜色
        def parse_color(color_str):
            """解析颜色字符串为 RGB 元组"""
            color_map = {
                'white': (255, 255, 255),
                'black': (0, 0, 0),
                'red': (255, 0, 0),
                'green': (0, 255, 0),
                'blue': (0, 0, 255),
                'yellow': (255, 255, 0),
                'cyan': (0, 255, 255),
                'magenta': (255, 0, 255),
                'gray': (128, 128, 128),
            }
            
            if isinstance(color_str, str):
                color_str = color_str.lower()
                if color_str in color_map:
                    return color_map[color_str]
                # 尝试解析 hex 颜色
                if color_str.startswith('#'):
                    hex_color = color_str.lstrip('#')
                    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            
            # 默认返回白色
            return (255, 255, 255)

        # 解析颜色
        font_color = parse_color(style.font_color)
        bg_color = parse_color(style.bg_color) if style.bg_color else None

        # 尝试加载字体
        font = None
        try:
            # 尝试使用指定的字体
            font = ImageFont.truetype(style.font, font_size)
        except:
            try:
                # 尝试系统默认字体
                font = ImageFont.load_default()
            except:
                # 如果都失败，手动估算尺寸
                pass

        # 估算文本尺寸
        lines = item.text.split('\n')
        line_count = len(lines)
        
        if font:
            # 使用字体测量
            max_line_width = 0
            total_height = 0
            for line in lines:
                bbox = font.getbbox(line) if hasattr(font, 'getbbox') else font.getsize(line)
                if hasattr(font, 'getbbox'):
                    line_width = bbox[2] - bbox[0]
                    line_height = bbox[3] - bbox[1]
                else:
                    line_width, line_height = bbox
                max_line_width = max(max_line_width, line_width)
                total_height += line_height + style.line_spacing
        else:
            # 手动估算
            max_line_len = max(len(line) for line in lines)
            max_line_width = max_line_len * font_size * 0.6
            total_height = line_count * (font_size + style.line_spacing)

        # 计算总尺寸（包含内边距）
        if bg_color:
            total_width = int(max_line_width + style.padding_x * 2)
            total_height = int(total_height + style.padding_y * 2)
        else:
            total_width = int(max_line_width)
            total_height = int(total_height)

        # 创建图像
        # PIL 模式: RGBA (带透明度) 或 RGB
        if bg_color and style.bg_opacity < 1.0:
            # 带透明度的背景
            image = Image.new('RGBA', (total_width, total_height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            
            # 绘制半透明背景
            bg_alpha = int(255 * style.bg_opacity)
            draw.rectangle(
                [0, 0, total_width, total_height],
                fill=bg_color + (bg_alpha,)
            )
        elif bg_color:
            # 不透明背景
            image = Image.new('RGB', (total_width, total_height), bg_color)
            draw = ImageDraw.Draw(image)
        else:
            # 透明背景
            image = Image.new('RGBA', (total_width, total_height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)

        # 绘制文本
        if font:
            # 计算文本起始位置（居中）
            y_offset = style.padding_y if bg_color else 0
            
            for i, line in enumerate(lines):
                # 获取当前行的尺寸
                if hasattr(font, 'getbbox'):
                    bbox = font.getbbox(line)
                    line_width = bbox[2] - bbox[0]
                    line_height = bbox[3] - bbox[1]
                else:
                    line_width, line_height = font.getsize(line)
                
                # 根据对齐方式计算 x 位置
                if style.alignment == 'left':
                    x = style.padding_x if bg_color else 0
                elif style.alignment == 'right':
                    x = total_width - line_width - (style.padding_x if bg_color else 0)
                else:  # center
                    x = (total_width - line_width) // 2
                
                # 绘制文本
                draw.text((x, y_offset), line, fill=font_color, font=font)
                y_offset += line_height + style.line_spacing
        else:
            # 如果没有字体，简单绘制（仅作占位）
            draw.rectangle([0, 0, total_width, total_height], fill=font_color)

        # 转换为 numpy 数组
        image_array = np.array(image) if 'np' in dir() else None
        
        # 如果 numpy 不可用，需要导入
        try:
            import numpy as np
            image_array = np.array(image)
        except ImportError:
            raise RuntimeError("字幕渲染需要 numpy 库，请运行: pip install numpy")

        # 创建 ImageClip
        # 注意: ImageClip 需要 RGB 或 RGBA 格式的 numpy 数组
        image_clip = ImageClip(image_array)
        
        # 设置持续时间
        image_clip = image_clip.set_duration(item.end_time - item.start_time)

        return image_clip

    def _set_position(self, clip, style: SubtitleStyle, 
                      video_size: Tuple[int, int]):
        """
        设置字幕位置
        
        参数:
            clip: 字幕剪辑
            style: 字幕样式
            video_size: 视频尺寸
            
        返回:
            设置位置后的剪辑
        """
        if style.position == 'top':
            return clip.set_position(('center', 0.05), relative=True)
        elif style.position == 'center':
            return clip.set_position(('center', 'center'))
        elif style.position == 'bottom':
            return clip.set_position(('center', 0.85), relative=True)
        elif style.position == 'custom' and style.custom_position:
            return clip.set_position(style.custom_position, relative=True)
        else:
            # 默认底部
            return clip.set_position(('center', 0.85), relative=True)

    def add_subtitles_to_video(self, video_clip, config: SubtitleConfig):
        """
        为视频添加字幕
        
        参数:
            video_clip: 视频剪辑
            config: 字幕配置
            
        返回:
            添加字幕后的视频剪辑
        """
        # 加载字幕
        if config.file_path:
            items = self.load_subtitles(config.file_path)
        else:
            items = config.items

        if not items:
            raise ValueError("没有可用的字幕项")

        # 应用延迟
        if config.delay != 0:
            for item in items:
                item.start_time += config.delay
                item.end_time += config.delay

        # 创建字幕剪辑列表
        subtitle_clips = []
        video_size = video_clip.size

        for item in items:
            # 跳过超出视频时长的字幕
            if item.start_time >= video_clip.duration:
                continue

            # 调整结束时间
            if item.end_time > video_clip.duration:
                item.end_time = video_clip.duration

            # 创建字幕剪辑
            subtitle_clip = self.create_subtitle_clip(item, config.style, video_size)
            subtitle_clip = subtitle_clip.set_start(item.start_time)
            subtitle_clips.append(subtitle_clip)

        # 组合视频和字幕
        if subtitle_clips:
            final_clip = CompositeVideoClip([video_clip] + subtitle_clips)
            return final_clip
        else:
            return video_clip

    def batch_add_subtitles(self, video_files: List[str], 
                             subtitle_files: List[str],
                             output_dir: str,
                             style: Optional[SubtitleStyle] = None,
                             delay: float = 0.0) -> List[str]:
        """
        批量为视频添加字幕
        
        参数:
            video_files: 视频文件路径列表
            subtitle_files: 字幕文件路径列表（数量应与视频文件对应）
            output_dir: 输出目录
            style: 字幕样式（None使用默认样式）
            delay: 字幕延迟
            
        返回:
            输出文件路径列表
        """
        # 尝试导入 VideoProcessor
        try:
            from .video_processor import VideoProcessor
        except ImportError as e:
            try:
                from video_editor.core.video_processor import VideoProcessor
            except ImportError:
                raise ImportError(
                    f"无法导入 VideoProcessor: {str(e)}\n"
                    "请确保完整的包结构存在，并从项目根目录运行程序。"
                )

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        if style is None:
            style = SubtitleStyle()

        video_processor = VideoProcessor()
        output_files = []

        # 处理每个视频
        for i, video_file in enumerate(video_files):
            if i >= len(subtitle_files):
                break

            subtitle_file = subtitle_files[i]

            # 加载视频
            video_clip = video_processor.load_video(video_file)

            # 创建字幕配置
            config = SubtitleConfig(
                file_path=subtitle_file,
                style=style,
                delay=delay
            )

            # 添加字幕
            video_with_subtitles = self.add_subtitles_to_video(video_clip, config)

            # 生成输出文件名
            base_name = os.path.basename(video_file)
            name, ext = os.path.splitext(base_name)
            output_file = os.path.join(output_dir, f"{name}_with_subtitles{ext}")

            # 导出视频
            video_with_subtitles.write_videofile(
                output_file,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )

            output_files.append(output_file)

            # 释放资源
            video_clip.close()
            video_with_subtitles.close()

        return output_files

    def generate_srt_file(self, items: List[SubtitleItem], 
                          output_file: str) -> str:
        """
        生成SRT格式字幕文件
        
        参数:
            items: 字幕项列表
            output_file: 输出文件路径
            
        返回:
            输出文件路径
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            for item in items:
                f.write(f"{item.index}\n")
                f.write(f"{self._seconds_to_time(item.start_time)} --> {self._seconds_to_time(item.end_time)}\n")
                f.write(f"{item.text}\n\n")

        return output_file

    def _seconds_to_time(self, seconds: float) -> str:
        """
        将秒数转换为SRT时间格式
        
        参数:
            seconds: 秒数
            
        返回:
            SRT格式时间字符串
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"

    def get_style_preset(self, preset_name: str) -> SubtitleStyle:
        """
        获取字幕样式预设
        
        参数:
            preset_name: 预设名称
            
        返回:
            SubtitleStyle对象
        """
        if preset_name not in self.STYLE_PRESETS:
            raise ValueError(f"未知的样式预设: {preset_name}。可用预设: {list(self.STYLE_PRESETS.keys())}")

        preset = self.STYLE_PRESETS[preset_name]
        return SubtitleStyle(**preset)

    def get_available_presets(self) -> dict:
        """
        获取所有可用的字幕样式预设
        
        返回:
            样式预设字典
        """
        return self.STYLE_PRESETS.copy()
