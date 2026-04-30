# -*- coding: utf-8 -*-
"""
音频处理模块
实现背景音乐批量配音、音频混合、音量调节等功能
"""

import os
from typing import List, Tuple, Optional, Union
from dataclasses import dataclass, field
from pathlib import Path

# 音频处理库导入
try:
    from moviepy.editor import (
        AudioFileClip, CompositeAudioClip,
        concatenate_audioclips
    )
    from moviepy.audio.fx.all import volumex, audio_fadein, audio_fadeout
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False


@dataclass
class AudioTrack:
    """
    音频轨道数据类
    用于存储单个音频轨道的信息和处理参数
    """
    file_path: str  # 音频文件路径
    start_time: float = 0.0  # 开始时间（秒）
    end_time: Optional[float] = None  # 结束时间（秒），None表示到音频末尾
    volume: float = 1.0  # 音量（0.0-2.0，1.0为原始音量）
    fade_in: float = 0.0  # 淡入时长（秒）
    fade_out: float = 0.0  # 淡出时长（秒）
    loop: bool = False  # 是否循环播放
    loop_count: Optional[int] = None  # 循环次数（None表示无限循环）


@dataclass
class AudioComposition:
    """
    音频组合配置类
    用于配置多个音频轨道的混合方式
    """
    tracks: List[AudioTrack] = field(default_factory=list)  # 音频轨道列表
    master_volume: float = 1.0  # 主音量（0.0-2.0）
    output_format: str = 'mp3'  # 输出格式：'mp3', 'wav', 'aac' 等
    sample_rate: int = 44100  # 采样率
    channels: int = 2  # 声道数（1为单声道，2为立体声）


class AudioProcessor:
    """
    音频处理器类
    提供音频混合、音量调节、淡入淡出等核心功能
    """

    # 支持的音频格式
    SUPPORTED_FORMATS = ['.mp3', '.wav', '.aac', '.ogg', '.flac', '.m4a']

    # 音频预设配置
    PRESETS = {
        'background_music': {
            'volume': 0.3,
            'fade_in': 2.0,
            'fade_out': 2.0,
            'loop': True
        },
        'voice_over': {
            'volume': 1.0,
            'fade_in': 0.5,
            'fade_out': 0.5,
            'loop': False
        },
        'sound_effect': {
            'volume': 0.8,
            'fade_in': 0.1,
            'fade_out': 0.1,
            'loop': False
        }
    }

    def __init__(self):
        """
        初始化音频处理器
        """
        if not MOVIEPY_AVAILABLE:
            raise ImportError(
                "moviepy库未安装，请运行: pip install moviepy"
            )

    def load_audio(self, file_path: str) -> AudioFileClip:
        """
        加载音频文件
        
        参数:
            file_path: 音频文件路径
            
        返回:
            AudioFileClip对象
            
        异常:
            FileNotFoundError: 文件不存在
            ValueError: 不支持的格式
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"音频文件不存在: {file_path}")

        # 检查文件格式
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"不支持的音频格式: {file_ext}。支持的格式: {self.SUPPORTED_FORMATS}"
            )

        # 加载音频
        return AudioFileClip(file_path)

    def process_track(self, track: AudioTrack, 
                      target_duration: Optional[float] = None) -> AudioFileClip:
        """
        处理单个音频轨道
        应用音量调节、淡入淡出、循环等效果
        
        参数:
            track: 音频轨道配置
            target_duration: 目标时长（用于循环播放时的时长限制）
            
        返回:
            处理后的AudioFileClip对象
        """
        # 加载音频
        clip = self.load_audio(track.file_path)

        # 裁剪时间段
        if track.end_time is not None:
            clip = clip.subclip(track.start_time, track.end_time)
        elif track.start_time > 0:
            clip = clip.subclip(track.start_time)

        # 循环播放处理
        if track.loop:
            clip = self._apply_loop(clip, track, target_duration)

        # 调整音量
        if track.volume != 1.0:
            clip = clip.fx(volumex, track.volume)

        # 淡入效果
        if track.fade_in > 0:
            clip = clip.fx(audio_fadein, track.fade_in)

        # 淡出效果
        if track.fade_out > 0:
            clip = clip.fx(audio_fadeout, track.fade_out)

        return clip

    def _apply_loop(self, clip: AudioFileClip, track: AudioTrack,
                    target_duration: Optional[float] = None) -> AudioFileClip:
        """
        应用循环播放效果
        
        参数:
            clip: 音频片段
            track: 音频轨道配置
            target_duration: 目标时长
            
        返回:
            循环后的音频片段
        """
        clip_duration = clip.duration
        
        # 确定循环次数
        if track.loop_count is not None:
            # 指定循环次数
            clips = [clip] * track.loop_count
            return concatenate_audioclips(clips)
        
        elif target_duration is not None:
            # 根据目标时长计算循环次数
            loop_count = int(target_duration / clip_duration) + 1
            clips = [clip] * loop_count
            looped_clip = concatenate_audioclips(clips)
            # 裁剪到目标时长
            return looped_clip.subclip(0, target_duration)
        
        else:
            # 无限循环（返回原始片段，由调用者处理）
            return clip

    def mix_tracks(self, tracks: List[AudioTrack], 
                   composition: AudioComposition,
                   video_duration: Optional[float] = None) -> CompositeAudioClip:
        """
        混合多个音频轨道
        
        参数:
            tracks: 音频轨道列表
            composition: 音频组合配置
            video_duration: 视频时长（用于确定音频总时长）
            
        返回:
            混合后的CompositeAudioClip对象
        """
        if not tracks:
            raise ValueError("没有提供音频轨道")

        # 处理所有音频轨道
        processed_tracks = []
        max_duration = 0

        for track in tracks:
            # 处理音频轨道
            clip = self.process_track(track, video_duration)
            
            # 设置开始时间
            if track.start_time > 0:
                clip = clip.set_start(track.start_time)
            
            processed_tracks.append(clip)
            
            # 计算最大时长
            track_end = track.start_time + clip.duration
            if track_end > max_duration:
                max_duration = track_end

        # 混合所有轨道
        final_audio = CompositeAudioClip(processed_tracks)

        # 应用主音量
        if composition.master_volume != 1.0:
            final_audio = final_audio.fx(volumex, composition.master_volume)

        # 如果指定了视频时长，裁剪音频到视频时长
        if video_duration is not None and final_audio.duration > video_duration:
            final_audio = final_audio.subclip(0, video_duration)

        return final_audio

    def add_background_music(self, video_clip, music_file: str,
                              volume: float = 0.3, fade_in: float = 2.0,
                              fade_out: float = 2.0, loop: bool = True):
        """
        为视频添加背景音乐
        
        参数:
            video_clip: 视频片段
            music_file: 背景音乐文件路径
            volume: 背景音乐音量（相对于视频原音）
            fade_in: 淡入时长（秒）
            fade_out: 淡出时长（秒）
            loop: 是否循环播放
            
        返回:
            添加音乐后的视频片段
        """
        # 获取视频时长
        video_duration = video_clip.duration

        # 创建音频轨道
        music_track = AudioTrack(
            file_path=music_file,
            volume=volume,
            fade_in=fade_in,
            fade_out=fade_out,
            loop=loop
        )

        # 创建音频组合
        composition = AudioComposition(
            tracks=[music_track],
            master_volume=1.0
        )

        # 混合音频
        music_audio = self.mix_tracks([music_track], composition, video_duration)

        # 如果视频已有音频，混合两个音频
        if video_clip.audio is not None:
            # 创建视频原音轨道
            original_audio = video_clip.audio
            original_audio = original_audio.set_start(0)
            
            # 混合原音和背景音乐
            mixed_audio = CompositeAudioClip([original_audio, music_audio])
            final_video = video_clip.set_audio(mixed_audio)
        else:
            # 视频没有原音，直接使用背景音乐
            final_video = video_clip.set_audio(music_audio)

        return final_video

    def batch_add_background_music(self, video_files: List[str], 
                                    music_files: List[str],
                                    output_dir: str,
                                    volume: float = 0.3,
                                    fade_in: float = 2.0,
                                    fade_out: float = 2.0,
                                    loop: bool = True) -> List[str]:
        """
        批量为视频添加背景音乐
        
        参数:
            video_files: 视频文件路径列表
            music_files: 音乐文件路径列表（如果数量少于视频文件，将循环使用）
            output_dir: 输出目录
            volume: 背景音乐音量
            fade_in: 淡入时长
            fade_out: 淡出时长
            loop: 是否循环播放
            
        返回:
            输出文件路径列表
        """
        # 尝试导入 VideoProcessor
        # 注意: 这里使用相对导入，需要完整的包结构才能工作
        # 如果单独运行此文件，会导入失败
        try:
            from .video_processor import VideoProcessor
        except ImportError as e:
            # 相对导入失败，可能是单独运行此文件
            # 尝试其他导入方式，或提供友好的错误提示
            try:
                # 尝试从 video_editor.core 导入
                from video_editor.core.video_processor import VideoProcessor
            except ImportError:
                raise ImportError(
                    f"无法导入 VideoProcessor: {str(e)}\n"
                    "请确保：\n"
                    "1. 完整的包结构存在（video_editor/core/ 目录）\n"
                    "2. 从项目根目录运行程序\n"
                    "3. 或者使用 main.py 作为入口点"
                )

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        video_processor = VideoProcessor()
        output_files = []

        # 处理每个视频
        for i, video_file in enumerate(video_files):
            # 选择音乐文件（循环使用）
            music_index = i % len(music_files)
            music_file = music_files[music_index]

            # 加载视频
            video_clip = video_processor.load_video(video_file)

            # 添加背景音乐
            video_with_music = self.add_background_music(
                video_clip, music_file, volume, fade_in, fade_out, loop
            )

            # 生成输出文件名
            base_name = os.path.basename(video_file)
            name, ext = os.path.splitext(base_name)
            output_file = os.path.join(output_dir, f"{name}_with_music{ext}")

            # 导出视频
            video_with_music.write_videofile(
                output_file,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )

            output_files.append(output_file)

            # 释放资源
            video_clip.close()
            video_with_music.close()

        return output_files

    def adjust_volume(self, audio_clip, volume_factor: float):
        """
        调整音频音量
        
        参数:
            audio_clip: 音频片段
            volume_factor: 音量因子（1.0为原始音量）
            
        返回:
            调整音量后的音频片段
        """
        return audio_clip.fx(volumex, volume_factor)

    def extract_audio_from_video(self, video_file: str, 
                                  output_file: str) -> str:
        """
        从视频中提取音频
        
        参数:
            video_file: 视频文件路径
            output_file: 输出音频文件路径
            
        返回:
            输出文件路径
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

        video_processor = VideoProcessor()
        video_clip = video_processor.load_video(video_file)

        if video_clip.audio is None:
            raise ValueError("视频中没有音频轨道")

        # 提取音频
        audio_clip = video_clip.audio

        # 导出音频
        audio_clip.write_audiofile(output_file)

        # 释放资源
        audio_clip.close()
        video_clip.close()

        return output_file

    def get_audio_info(self, file_path: str) -> dict:
        """
        获取音频文件信息
        
        参数:
            file_path: 音频文件路径
            
        返回:
            包含音频信息的字典
        """
        clip = self.load_audio(file_path)
        
        info = {
            'file_path': file_path,
            'duration': clip.duration,
            'fps': clip.fps if hasattr(clip, 'fps') else 44100,
            'nchannels': clip.nchannels if hasattr(clip, 'nchannels') else 2,
            'file_size': os.path.getsize(file_path) if os.path.exists(file_path) else 0,
        }
        
        clip.close()
        return info

    def get_available_presets(self) -> dict:
        """
        获取所有可用的音频预设
        
        返回:
            音频预设字典
        """
        return self.PRESETS.copy()

    def create_track_from_preset(self, file_path: str, 
                                  preset_name: str) -> AudioTrack:
        """
        根据预设创建音频轨道
        
        参数:
            file_path: 音频文件路径
            preset_name: 预设名称
            
        返回:
            AudioTrack对象
        """
        if preset_name not in self.PRESETS:
            raise ValueError(f"未知的预设名称: {preset_name}。可用预设: {list(self.PRESETS.keys())}")

        preset = self.PRESETS[preset_name]
        return AudioTrack(
            file_path=file_path,
            volume=preset['volume'],
            fade_in=preset['fade_in'],
            fade_out=preset['fade_out'],
            loop=preset['loop']
        )
