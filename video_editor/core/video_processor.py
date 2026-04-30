# -*- coding: utf-8 -*-
"""
视频处理核心模块
实现视频片段自动拼接、画面裁剪、缩放等功能
"""

import os
from typing import List, Tuple, Optional, Union
from dataclasses import dataclass, field
from pathlib import Path

# 视频处理库导入（将在运行时检查安装）
try:
    from moviepy.editor import (
        VideoFileClip, concatenate_videoclips,
        CompositeVideoClip, ColorClip
    )
    from moviepy.video.fx.all import resize, crop
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False


@dataclass
class VideoSegment:
    """
    视频片段数据类
    用于存储单个视频片段的信息和处理参数
    """
    file_path: str  # 视频文件路径
    start_time: float = 0.0  # 片段开始时间（秒）
    end_time: Optional[float] = None  # 片段结束时间（秒），None表示到视频末尾
    speed: float = 1.0  # 播放速度（1.0为正常速度）
    volume: float = 1.0  # 音量（0.0-1.0）
    crop_params: Optional[dict] = None  # 裁剪参数：{'x1': 0, 'y1': 0, 'x2': 100, 'y2': 100} 或 {'width': 640, 'height': 480, 'x_center': 320, 'y_center': 240}
    resize_params: Optional[dict] = None  # 缩放参数：{'width': 640, 'height': 480} 或 {'scale': 0.5}
    transition: Optional[str] = None  # 过渡效果：'fade', 'crossfade' 等
    transition_duration: float = 1.0  # 过渡效果持续时间（秒）


@dataclass
class VideoComposition:
    """
    视频组合配置类
    用于配置多个视频片段的组合方式
    """
    segments: List[VideoSegment] = field(default_factory=list)  # 视频片段列表
    output_resolution: Tuple[int, int] = (1920, 1080)  # 输出分辨率（宽，高）
    output_fps: float = 30.0  # 输出帧率
    background_color: Tuple[int, int, int] = (0, 0, 0)  # 背景颜色（RGB）
    audio_mix_mode: str = 'overlay'  # 音频混合模式：'overlay'（叠加）, 'sequential'（顺序）


class VideoProcessor:
    """
    视频处理器类
    提供视频拼接、裁剪、缩放等核心功能
    """

    # 支持的视频格式
    SUPPORTED_FORMATS = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv']

    # 标准分辨率预设
    RESOLUTION_PRESETS = {
        '4k': (3840, 2160),
        '1080p': (1920, 1080),
        '720p': (1280, 720),
        '480p': (854, 480),
        '360p': (640, 360),
        'instagram': (1080, 1080),  # 正方形
        'tiktok': (1080, 1920),  # 竖屏
        'youtube_shorts': (1080, 1920),  # 竖屏
    }

    def __init__(self):
        """
        初始化视频处理器
        """
        if not MOVIEPY_AVAILABLE:
            raise ImportError(
                "moviepy库未安装，请运行: pip install moviepy"
            )

    def load_video(self, file_path: str) -> VideoFileClip:
        """
        加载视频文件
        
        参数:
            file_path: 视频文件路径
            
        返回:
            VideoFileClip对象
            
        异常:
            FileNotFoundError: 文件不存在
            ValueError: 不支持的格式
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"视频文件不存在: {file_path}")

        # 检查文件格式
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"不支持的视频格式: {file_ext}。支持的格式: {self.SUPPORTED_FORMATS}"
            )

        # 加载视频
        return VideoFileClip(file_path)

    def process_segment(self, segment: VideoSegment, 
                        target_resolution: Optional[Tuple[int, int]] = None) -> VideoFileClip:
        """
        处理单个视频片段
        应用裁剪、缩放、速度调整等效果
        
        参数:
            segment: 视频片段配置
            target_resolution: 目标分辨率（可选）
            
        返回:
            处理后的VideoFileClip对象
        """
        # 加载视频
        clip = self.load_video(segment.file_path)

        # 裁剪时间段
        if segment.end_time is not None:
            clip = clip.subclip(segment.start_time, segment.end_time)
        elif segment.start_time > 0:
            clip = clip.subclip(segment.start_time)

        # 调整速度
        if segment.speed != 1.0:
            clip = clip.fx(lambda c: c.speedx(segment.speed))

        # 调整音量
        if segment.volume != 1.0 and clip.audio is not None:
            clip = clip.volumex(segment.volume)

        # 裁剪画面
        if segment.crop_params:
            clip = self._apply_crop(clip, segment.crop_params)

        # 缩放画面
        if segment.resize_params or target_resolution:
            resize_params = segment.resize_params or {}
            if target_resolution:
                resize_params['width'] = target_resolution[0]
                resize_params['height'] = target_resolution[1]
            clip = self._apply_resize(clip, resize_params)

        return clip

    def _apply_crop(self, clip: VideoFileClip, crop_params: dict) -> VideoFileClip:
        """
        应用裁剪效果
        
        参数:
            clip: 视频片段
            crop_params: 裁剪参数
            
        返回:
            裁剪后的视频片段
        """
        # 支持多种裁剪方式
        if 'x1' in crop_params and 'y1' in crop_params:
            # 基于坐标的裁剪
            x1 = crop_params.get('x1', 0)
            y1 = crop_params.get('y1', 0)
            x2 = crop_params.get('x2', clip.size[0])
            y2 = crop_params.get('y2', clip.size[1])
            return crop(clip, x1=x1, y1=y1, x2=x2, y2=y2)
        
        elif 'width' in crop_params and 'height' in crop_params:
            # 基于中心点的裁剪
            width = crop_params['width']
            height = crop_params['height']
            x_center = crop_params.get('x_center', clip.size[0] / 2)
            y_center = crop_params.get('y_center', clip.size[1] / 2)
            
            x1 = x_center - width / 2
            y1 = y_center - height / 2
            x2 = x_center + width / 2
            y2 = y_center + height / 2
            
            # 确保裁剪区域在视频范围内
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(clip.size[0], x2)
            y2 = min(clip.size[1], y2)
            
            return crop(clip, x1=x1, y1=y1, x2=x2, y2=y2)
        
        else:
            raise ValueError("无效的裁剪参数格式")

    def _apply_resize(self, clip: VideoFileClip, resize_params: dict) -> VideoFileClip:
        """
        应用缩放效果
        
        参数:
            clip: 视频片段
            resize_params: 缩放参数
            
        返回:
            缩放后的视频片段
        """
        if 'scale' in resize_params:
            # 按比例缩放
            scale = resize_params['scale']
            return resize(clip, scale)
        
        elif 'width' in resize_params and 'height' in resize_params:
            # 按目标尺寸缩放
            width = resize_params['width']
            height = resize_params['height']
            return resize(clip, (width, height))
        
        elif 'width' in resize_params:
            # 只指定宽度，高度按比例调整
            width = resize_params['width']
            return resize(clip, width=width)
        
        elif 'height' in resize_params:
            # 只指定高度，宽度按比例调整
            height = resize_params['height']
            return resize(clip, height=height)
        
        else:
            raise ValueError("无效的缩放参数格式")

    def concatenate_videos(self, segments: List[VideoSegment], 
                           composition: VideoComposition) -> VideoFileClip:
        """
        拼接多个视频片段
        
        参数:
            segments: 视频片段列表
            composition: 视频组合配置
            
        返回:
            拼接后的视频片段
        """
        if not segments:
            raise ValueError("没有提供视频片段")

        # 处理所有视频片段
        processed_clips = []
        for segment in segments:
            clip = self.process_segment(segment, composition.output_resolution)
            processed_clips.append(clip)

        # 应用过渡效果
        if any(seg.transition for seg in segments):
            final_clip = self._apply_transitions(processed_clips, segments, composition)
        else:
            # 简单拼接
            final_clip = concatenate_videoclips(processed_clips, method="compose")

        # 调整到目标分辨率
        final_clip = self._adjust_to_resolution(final_clip, composition)

        return final_clip

    def _apply_transitions(self, clips: List[VideoFileClip], 
                           segments: List[VideoSegment],
                           composition: VideoComposition) -> VideoFileClip:
        """
        应用视频过渡效果
        
        参数:
            clips: 处理后的视频片段列表
            segments: 原始视频片段配置列表
            composition: 视频组合配置
            
        返回:
            应用过渡效果后的视频
        """
        if len(clips) < 2:
            return clips[0] if clips else None

        # 创建过渡效果
        result_clips = []
        for i, (clip, segment) in enumerate(zip(clips, segments)):
            if i == 0:
                # 第一个片段，添加淡出效果
                if segment.transition == 'fade':
                    clip = clip.crossfadeout(segment.transition_duration)
            else:
                # 后续片段，添加淡入效果
                prev_segment = segments[i-1]
                if segment.transition == 'crossfade':
                    # 交叉淡入淡出
                    clip = clip.crossfadein(segment.transition_duration)
                elif segment.transition == 'fade':
                    clip = clip.crossfadein(segment.transition_duration)
            
            result_clips.append(clip)

        # 使用CompositeVideoClip实现过渡效果
        final_clip = concatenate_videoclips(result_clips, method="compose")
        
        return final_clip

    def _adjust_to_resolution(self, clip: VideoFileClip, 
                               composition: VideoComposition) -> VideoFileClip:
        """
        调整视频到目标分辨率
        
        参数:
            clip: 视频片段
            composition: 视频组合配置
            
        返回:
            调整后的视频片段
        """
        target_width, target_height = composition.output_resolution
        current_width, current_height = clip.size

        # 如果已经是目标分辨率，直接返回
        if current_width == target_width and current_height == target_height:
            return clip

        # 计算缩放比例，保持宽高比
        width_ratio = target_width / current_width
        height_ratio = target_height / current_height
        scale_ratio = max(width_ratio, height_ratio)

        # 缩放视频
        scaled_clip = resize(clip, scale_ratio)
        scaled_width, scaled_height = scaled_clip.size

        # 计算裁剪区域（居中裁剪）
        x1 = (scaled_width - target_width) / 2
        y1 = (scaled_height - target_height) / 2
        x2 = x1 + target_width
        y2 = y1 + target_height

        # 裁剪到目标尺寸
        cropped_clip = crop(scaled_clip, x1=x1, y1=y1, x2=x2, y2=y2)

        return cropped_clip

    def create_composition(self, composition: VideoComposition) -> VideoFileClip:
        """
        创建视频组合
        根据配置创建完整的视频组合
        
        参数:
            composition: 视频组合配置
            
        返回:
            组合后的视频片段
        """
        if not composition.segments:
            raise ValueError("视频组合中没有视频片段")

        # 拼接视频片段
        final_clip = self.concatenate_videos(composition.segments, composition)

        # 设置帧率
        final_clip = final_clip.set_fps(composition.output_fps)

        return final_clip

    def get_video_info(self, file_path: str) -> dict:
        """
        获取视频文件信息
        
        参数:
            file_path: 视频文件路径
            
        返回:
            包含视频信息的字典
        """
        clip = self.load_video(file_path)
        
        info = {
            'file_path': file_path,
            'duration': clip.duration,
            'fps': clip.fps,
            'resolution': clip.size,
            'width': clip.size[0],
            'height': clip.size[1],
            'has_audio': clip.audio is not None,
            'file_size': os.path.getsize(file_path) if os.path.exists(file_path) else 0,
        }
        
        clip.close()
        return info

    def get_available_resolutions(self) -> dict:
        """
        获取所有可用的分辨率预设
        
        返回:
            分辨率预设字典
        """
        return self.RESOLUTION_PRESETS.copy()

    def close_clips(self, clips: List[VideoFileClip]):
        """
        关闭视频片段，释放资源
        
        参数:
            clips: 视频片段列表
        """
        for clip in clips:
            try:
                clip.close()
            except:
                pass
