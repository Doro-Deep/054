# -*- coding: utf-8 -*-
"""
批量导出模块
实现不同分辨率、格式的批量视频导出功能
"""

import os
from typing import List, Tuple, Optional, Union, Dict
from dataclasses import dataclass, field
from pathlib import Path
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# 视频处理库导入
try:
    from moviepy.editor import VideoFileClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False


@dataclass
class ExportProfile:
    """
    导出配置文件数据类
    定义单个导出任务的配置参数
    """
    name: str  # 配置文件名称
    resolution: Tuple[int, int]  # 分辨率（宽，高）
    fps: float  # 帧率
    video_codec: str = 'libx264'  # 视频编码器
    audio_codec: str = 'aac'  # 音频编码器
    video_bitrate: Optional[str] = None  # 视频比特率（如 '5M'）
    audio_bitrate: str = '192k'  # 音频比特率
    format: str = 'mp4'  # 输出格式
    preset: str = 'medium'  # 编码预设（影响编码速度和质量）
    crf: int = 23  # 恒定质量因子（0-51，越小质量越好）
    threads: int = 4  # 编码线程数
    resize_method: str = 'bicubic'  # 缩放方法：'bilinear', 'bicubic', 'lanczos'
    keep_aspect_ratio: bool = True  # 是否保持宽高比
    letterbox: bool = True  # 是否添加黑边（当保持宽高比时）
    letterbox_color: Tuple[int, int, int] = (0, 0, 0)  # 黑边颜色


@dataclass
class BatchExportConfig:
    """
    批量导出配置类
    定义批量导出任务的配置
    """
    output_directory: str  # 输出目录
    profiles: List[ExportProfile] = field(default_factory=list)  # 导出配置列表
    naming_pattern: str = '{filename}_{profile}'  # 命名模式
    parallel_processing: bool = True  # 是否并行处理
    max_workers: int = 2  # 最大并行任务数
    overwrite_existing: bool = False  # 是否覆盖已存在的文件
    create_subdirectories: bool = True  # 是否为每个配置创建子目录


class ExportProcessor:
    """
    导出处理器类
    提供视频批量导出、多分辨率导出等功能
    """

    # 标准导出配置预设
    EXPORT_PRESETS = {
        # 社交媒体预设
        'youtube_1080p': {
            'name': 'YouTube 1080p',
            'resolution': (1920, 1080),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '12M',
            'audio_bitrate': '384k',
            'format': 'mp4',
            'preset': 'slow',
            'crf': 18
        },
        'youtube_720p': {
            'name': 'YouTube 720p',
            'resolution': (1280, 720),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '8M',
            'audio_bitrate': '320k',
            'format': 'mp4',
            'preset': 'slow',
            'crf': 20
        },
        'tiktok': {
            'name': 'TikTok',
            'resolution': (1080, 1920),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '8M',
            'audio_bitrate': '192k',
            'format': 'mp4',
            'preset': 'medium',
            'crf': 23
        },
        'instagram': {
            'name': 'Instagram',
            'resolution': (1080, 1080),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '10M',
            'audio_bitrate': '192k',
            'format': 'mp4',
            'preset': 'medium',
            'crf': 22
        },
        'instagram_story': {
            'name': 'Instagram Story',
            'resolution': (1080, 1920),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '8M',
            'audio_bitrate': '192k',
            'format': 'mp4',
            'preset': 'medium',
            'crf': 23
        },
        
        # 质量预设
        'high_quality': {
            'name': '高质量',
            'resolution': (1920, 1080),
            'fps': 60.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '20M',
            'audio_bitrate': '512k',
            'format': 'mp4',
            'preset': 'slow',
            'crf': 15
        },
        'balanced': {
            'name': '平衡',
            'resolution': (1920, 1080),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '10M',
            'audio_bitrate': '320k',
            'format': 'mp4',
            'preset': 'medium',
            'crf': 23
        },
        'fast_export': {
            'name': '快速导出',
            'resolution': (1280, 720),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '5M',
            'audio_bitrate': '192k',
            'format': 'mp4',
            'preset': 'veryfast',
            'crf': 28
        },
        
        # 分辨率预设
        '4k': {
            'name': '4K (3840x2160)',
            'resolution': (3840, 2160),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '45M',
            'audio_bitrate': '384k',
            'format': 'mp4',
            'preset': 'slow',
            'crf': 16
        },
        '2k': {
            'name': '2K (2560x1440)',
            'resolution': (2560, 1440),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '25M',
            'audio_bitrate': '320k',
            'format': 'mp4',
            'preset': 'slow',
            'crf': 18
        },
        '1080p': {
            'name': '1080p (1920x1080)',
            'resolution': (1920, 1080),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '12M',
            'audio_bitrate': '320k',
            'format': 'mp4',
            'preset': 'medium',
            'crf': 22
        },
        '720p': {
            'name': '720p (1280x720)',
            'resolution': (1280, 720),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '8M',
            'audio_bitrate': '256k',
            'format': 'mp4',
            'preset': 'medium',
            'crf': 23
        },
        '480p': {
            'name': '480p (854x480)',
            'resolution': (854, 480),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '4M',
            'audio_bitrate': '192k',
            'format': 'mp4',
            'preset': 'fast',
            'crf': 26
        },
        '360p': {
            'name': '360p (640x360)',
            'resolution': (640, 360),
            'fps': 30.0,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_bitrate': '2M',
            'audio_bitrate': '128k',
            'format': 'mp4',
            'preset': 'veryfast',
            'crf': 28
        }
    }

    # 支持的编码器
    SUPPORTED_VIDEO_CODECS = ['libx264', 'libx265', 'mpeg4', 'libvpx']
    SUPPORTED_AUDIO_CODECS = ['aac', 'mp3', 'opus', 'vorbis']
    SUPPORTED_FORMATS = ['mp4', 'avi', 'mov', 'mkv', 'webm', 'flv']

    def __init__(self):
        """
        初始化导出处理器
        """
        if not MOVIEPY_AVAILABLE:
            raise ImportError(
                "moviepy库未安装，请运行: pip install moviepy"
            )
        
        self._progress_callbacks = []
        self._completion_callbacks = []
        self._error_callbacks = []

    def create_profile_from_preset(self, preset_name: str) -> ExportProfile:
        """
        从预设创建导出配置文件
        
        参数:
            preset_name: 预设名称
            
        返回:
            ExportProfile对象
        """
        if preset_name not in self.EXPORT_PRESETS:
            raise ValueError(f"未知的导出预设: {preset_name}。可用预设: {list(self.EXPORT_PRESETS.keys())}")
        
        preset = self.EXPORT_PRESETS[preset_name]
        return ExportProfile(
            name=preset['name'],
            resolution=preset['resolution'],
            fps=preset['fps'],
            video_codec=preset['video_codec'],
            audio_codec=preset['audio_codec'],
            video_bitrate=preset['video_bitrate'],
            audio_bitrate=preset['audio_bitrate'],
            format=preset['format'],
            preset=preset['preset'],
            crf=preset['crf']
        )

    def export_video(self, video_clip, output_path: str, 
                     profile: ExportProfile,
                     progress_callback=None) -> str:
        """
        导出单个视频
        
        参数:
            video_clip: 视频剪辑
            output_path: 输出文件路径
            profile: 导出配置
            progress_callback: 进度回调函数
            
        返回:
            输出文件路径
        """
        # 调整视频分辨率
        processed_clip = self._adjust_resolution(video_clip, profile)
        
        # 调整帧率
        if processed_clip.fps != profile.fps:
            processed_clip = processed_clip.set_fps(profile.fps)
        
        # 准备导出参数
        export_params = {
            'codec': profile.video_codec,
            'audio_codec': profile.audio_codec,
            'audio_bitrate': profile.audio_bitrate,
            'preset': profile.preset,
            'threads': profile.threads,
            'temp_audiofile': 'temp-audio.m4a',
            'remove_temp': True
        }
        
        # 添加视频比特率（如果指定）
        if profile.video_bitrate:
            export_params['bitrate'] = profile.video_bitrate
        else:
            # 使用CRF（恒定质量）模式
            export_params['ffmpeg_params'] = ['-crf', str(profile.crf)]
        
        # 添加进度回调
        if progress_callback:
            export_params['progress_bar'] = False
            export_params['logger'] = self._create_logger(progress_callback)
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # 导出视频
        processed_clip.write_videofile(output_path, **export_params)
        
        return output_path

    def _adjust_resolution(self, clip, profile: ExportProfile):
        """
        调整视频分辨率
        
        参数:
            clip: 视频剪辑
            profile: 导出配置
            
        返回:
            调整分辨率后的视频剪辑
        """
        from moviepy.video.fx.all import resize, crop
        from moviepy.editor import ColorClip, CompositeVideoClip
        
        target_width, target_height = profile.resolution
        current_width, current_height = clip.size
        
        # 如果分辨率相同，直接返回
        if current_width == target_width and current_height == target_height:
            return clip
        
        if profile.keep_aspect_ratio:
            # 保持宽高比
            width_ratio = target_width / current_width
            height_ratio = target_height / current_height
            scale_ratio = min(width_ratio, height_ratio)
            
            # 计算缩放后的尺寸
            scaled_width = int(current_width * scale_ratio)
            scaled_height = int(current_height * scale_ratio)
            
            # 缩放视频
            scaled_clip = resize(clip, (scaled_width, scaled_height))
            
            if profile.letterbox:
                # 添加黑边
                bg_clip = ColorClip(
                    size=(target_width, target_height),
                    color=profile.letterbox_color,
                    ismask=False,
                    duration=clip.duration
                )
                
                # 计算居中位置
                x_offset = (target_width - scaled_width) // 2
                y_offset = (target_height - scaled_height) // 2
                
                # 组合视频和背景
                final_clip = CompositeVideoClip([
                    bg_clip,
                    scaled_clip.set_position((x_offset, y_offset))
                ])
                
                return final_clip
            else:
                # 裁剪到目标尺寸（居中裁剪）
                x1 = (scaled_width - target_width) // 2
                y1 = (scaled_height - target_height) // 2
                x2 = x1 + target_width
                y2 = y1 + target_height
                
                return crop(scaled_clip, x1=x1, y1=y1, x2=x2, y2=y2)
        else:
            # 不保持宽高比，直接拉伸
            return resize(clip, (target_width, target_height))

    def _create_logger(self, progress_callback):
        """
        创建进度日志记录器
        
        参数:
            progress_callback: 进度回调函数
            
        返回:
            日志记录器类
        """
        class ProgressLogger:
            def __init__(self, callback):
                self.callback = callback
            
            def log(self, message):
                if self.callback:
                    self.callback(message)
            
            def bars(self, message):
                pass
            
            def tqdm(self, *args, **kwargs):
                return args[0] if args else None
        
        return ProgressLogger(progress_callback)

    def batch_export(self, video_clips: List, 
                     output_config: BatchExportConfig,
                     filenames: Optional[List[str]] = None) -> Dict[str, List[str]]:
        """
        批量导出视频
        
        参数:
            video_clips: 视频剪辑列表
            output_config: 批量导出配置
            filenames: 文件名列表（可选，用于生成输出文件名）
            
        返回:
            导出结果字典，键为配置名称，值为输出文件路径列表
        """
        if not output_config.profiles:
            raise ValueError("没有指定导出配置文件")
        
        # 确保输出目录存在
        os.makedirs(output_config.output_directory, exist_ok=True)
        
        # 准备导出任务
        export_tasks = []
        results = {profile.name: [] for profile in output_config.profiles}
        
        for clip_idx, video_clip in enumerate(video_clips):
            # 获取基础文件名
            if filenames and clip_idx < len(filenames):
                base_name = os.path.splitext(os.path.basename(filenames[clip_idx]))[0]
            else:
                base_name = f"video_{clip_idx+1}"
            
            for profile in output_config.profiles:
                # 生成输出文件名
                filename = output_config.naming_pattern.format(
                    filename=base_name,
                    profile=profile.name,
                    width=profile.resolution[0],
                    height=profile.resolution[1]
                )
                
                # 添加文件扩展名
                if not filename.endswith(f'.{profile.format}'):
                    filename = f'{filename}.{profile.format}'
                
                # 确定输出路径
                if output_config.create_subdirectories:
                    profile_dir = os.path.join(output_config.output_directory, profile.name)
                    os.makedirs(profile_dir, exist_ok=True)
                    output_path = os.path.join(profile_dir, filename)
                else:
                    output_path = os.path.join(output_config.output_directory, filename)
                
                # 检查是否覆盖
                if not output_config.overwrite_existing and os.path.exists(output_path):
                    results[profile.name].append(output_path)
                    continue
                
                # 添加到任务列表
                export_tasks.append({
                    'clip': video_clip,
                    'output_path': output_path,
                    'profile': profile,
                    'profile_name': profile.name
                })
        
        # 执行导出
        if output_config.parallel_processing and len(export_tasks) > 1:
            # 并行处理
            with ThreadPoolExecutor(max_workers=output_config.max_workers) as executor:
                # 提交所有任务
                future_to_task = {
                    executor.submit(
                        self.export_video,
                        task['clip'],
                        task['output_path'],
                        task['profile']
                    ): task
                    for task in export_tasks
                }
                
                # 处理完成的任务
                for future in as_completed(future_to_task):
                    task = future_to_task[future]
                    try:
                        result = future.result()
                        results[task['profile_name']].append(result)
                        
                        # 调用完成回调
                        for callback in self._completion_callbacks:
                            callback(result)
                    except Exception as e:
                        # 调用错误回调
                        for callback in self._error_callbacks:
                            callback(task['output_path'], str(e))
                        raise
        else:
            # 顺序处理
            for task in export_tasks:
                try:
                    result = self.export_video(
                        task['clip'],
                        task['output_path'],
                        task['profile']
                    )
                    results[task['profile_name']].append(result)
                    
                    # 调用完成回调
                    for callback in self._completion_callbacks:
                        callback(result)
                except Exception as e:
                    # 调用错误回调
                    for callback in self._error_callbacks:
                        callback(task['output_path'], str(e))
                    raise
        
        return results

    def export_to_multiple_resolutions(self, video_clip, 
                                        output_directory: str,
                                        base_filename: str,
                                        resolutions: List[Tuple[int, int]] = None,
                                        presets: List[str] = None) -> List[str]:
        """
        导出视频到多个分辨率
        
        参数:
            video_clip: 视频剪辑
            output_directory: 输出目录
            base_filename: 基础文件名
            resolutions: 分辨率列表（可选）
            presets: 预设名称列表（可选）
            
        返回:
            输出文件路径列表
        """
        profiles = []
        
        # 从预设创建配置
        if presets:
            for preset_name in presets:
                profile = self.create_profile_from_preset(preset_name)
                profiles.append(profile)
        
        # 从分辨率创建配置
        if resolutions:
            for resolution in resolutions:
                profile = ExportProfile(
                    name=f'{resolution[0]}x{resolution[1]}',
                    resolution=resolution,
                    fps=video_clip.fps if hasattr(video_clip, 'fps') else 30.0
                )
                profiles.append(profile)
        
        if not profiles:
            # 默认导出几个常用分辨率
            default_presets = ['1080p', '720p', '480p']
            for preset_name in default_presets:
                profile = self.create_profile_from_preset(preset_name)
                profiles.append(profile)
        
        # 创建批量导出配置
        batch_config = BatchExportConfig(
            output_directory=output_directory,
            profiles=profiles,
            naming_pattern='{filename}_{profile}',
            create_subdirectories=True
        )
        
        # 执行批量导出
        results = self.batch_export([video_clip], batch_config, [base_filename])
        
        # 收集所有输出文件
        all_outputs = []
        for profile_outputs in results.values():
            all_outputs.extend(profile_outputs)
        
        return all_outputs

    def get_available_presets(self) -> dict:
        """
        获取所有可用的导出预设
        
        返回:
            导出预设字典
        """
        return self.EXPORT_PRESETS.copy()

    def add_progress_callback(self, callback):
        """
        添加进度回调函数
        
        参数:
            callback: 回调函数，接收一个消息参数
        """
        self._progress_callbacks.append(callback)

    def add_completion_callback(self, callback):
        """
        添加完成回调函数
        
        参数:
            callback: 回调函数，接收输出文件路径参数
        """
        self._completion_callbacks.append(callback)

    def add_error_callback(self, callback):
        """
        添加错误回调函数
        
        参数:
            callback: 回调函数，接收输出文件路径和错误信息参数
        """
        self._error_callbacks.append(callback)
