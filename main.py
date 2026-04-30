#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
短视频素材批量剪辑与自动混剪工具
Video Editor - 主程序入口

功能说明：
- 多视频片段自动拼接
- 画面裁剪缩放
- 背景音乐批量配音
- 字幕批量自动添加
- 滤镜特效叠加
- 批量导出不同分辨率
- 任务队列处理
- 剪辑模板保存复用
- 权限分级管理

作者：Video Editor Team
版本：1.0.0
"""

import os
import sys
import argparse
from typing import List, Optional
from pathlib import Path

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from video_editor.core import (
    VideoProcessor, AudioProcessor, SubtitleProcessor,
    FilterProcessor, ExportProcessor, TaskQueue,
    TemplateManager, PermissionManager,
    VideoSegment, VideoComposition,
    AudioTrack, AudioComposition,
    SubtitleConfig, SubtitleStyle,
    FilterConfig,
    ExportProfile, BatchExportConfig,
    Task, TaskStatus, TaskPriority,
    EditTemplate,
    User, UserRole, Permission
)


class VideoEditorApp:
    """
    视频编辑器应用主类
    整合所有功能模块，提供统一的接口
    """

    def __init__(self):
        """
        初始化视频编辑器应用
        """
        # 检查依赖
        self._check_dependencies()

        # 初始化各模块
        self.video_processor = VideoProcessor()
        self.audio_processor = AudioProcessor()
        self.subtitle_processor = SubtitleProcessor()
        self.filter_processor = FilterProcessor()
        self.export_processor = ExportProcessor()
        self.task_queue = TaskQueue(max_workers=2)
        self.template_manager = TemplateManager()
        self.permission_manager = PermissionManager()

        # 应用状态
        self.current_project = None
        self.is_running = False

    def _check_dependencies(self):
        """
        检查依赖库是否安装
        """
        try:
            import moviepy
        except ImportError:
            print("错误: 缺少必要的依赖库")
            print("请运行: pip install -r requirements.txt")
            print("或者: pip install moviepy numpy Pillow")
            sys.exit(1)

    # ==================== 用户认证方法 ====================

    def login(self, username: str, password: str) -> bool:
        """
        用户登录
        
        参数:
            username: 用户名或邮箱
            password: 密码
            
        返回:
            是否登录成功
        """
        user = self.permission_manager.authenticate(username, password)
        if user:
            print(f"登录成功！欢迎回来，{user.display_name}")
            print(f"用户角色: {user.role.value}")
            return True
        else:
            print("登录失败：用户名或密码错误")
            return False

    def logout(self):
        """
        用户登出
        """
        self.permission_manager.logout()
        print("已登出")

    def get_current_user(self) -> Optional[User]:
        """
        获取当前登录用户
        
        返回:
            当前用户对象或None
        """
        return self.permission_manager.get_current_user()

    # ==================== 视频处理方法 ====================

    def create_video_composition(self, video_files: List[str],
                                  output_resolution: tuple = (1920, 1080),
                                  fps: float = 30.0):
        """
        创建视频组合
        
        参数:
            video_files: 视频文件路径列表
            output_resolution: 输出分辨率
            fps: 帧率
            
        返回:
            处理后的视频剪辑
        """
        # 创建视频片段
        segments = []
        for file_path in video_files:
            segment = VideoSegment(file_path=file_path)
            segments.append(segment)

        # 创建视频组合配置
        composition = VideoComposition(
            segments=segments,
            output_resolution=output_resolution,
            output_fps=fps
        )

        # 处理视频
        return self.video_processor.create_composition(composition)

    def concat_videos(self, video_files: List[str],
                      output_file: str,
                      resolution: tuple = (1920, 1080),
                      fps: float = 30.0):
        """
        拼接多个视频
        
        参数:
            video_files: 视频文件路径列表
            output_file: 输出文件路径
            resolution: 输出分辨率
            fps: 帧率
        """
        print(f"开始拼接 {len(video_files)} 个视频...")
        
        # 创建视频组合
        video_clip = self.create_video_composition(
            video_files, resolution, fps
        )

        # 导出视频
        video_clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            fps=fps,
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"视频已保存到: {output_file}")
        video_clip.close()

    def crop_video(self, input_file: str, output_file: str,
                   x1: int = 0, y1: int = 0,
                   x2: int = None, y2: int = None):
        """
        裁剪视频
        
        参数:
            input_file: 输入文件路径
            output_file: 输出文件路径
            x1, y1: 裁剪区域左上角坐标
            x2, y2: 裁剪区域右下角坐标
        """
        print(f"开始裁剪视频: {input_file}")
        
        # 创建裁剪参数
        crop_params = {'x1': x1, 'y1': y1}
        if x2 is not None:
            crop_params['x2'] = x2
        if y2 is not None:
            crop_params['y2'] = y2

        # 创建视频片段
        segment = VideoSegment(
            file_path=input_file,
            crop_params=crop_params
        )

        # 处理视频
        video_clip = self.video_processor.process_segment(segment)

        # 导出视频
        video_clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"裁剪后的视频已保存到: {output_file}")
        video_clip.close()

    def resize_video(self, input_file: str, output_file: str,
                     width: int = None, height: int = None,
                     scale: float = None):
        """
        缩放视频
        
        参数:
            input_file: 输入文件路径
            output_file: 输出文件路径
            width: 目标宽度
            height: 目标高度
            scale: 缩放比例
        """
        print(f"开始缩放视频: {input_file}")
        
        # 创建缩放参数
        resize_params = {}
        if scale is not None:
            resize_params['scale'] = scale
        else:
            if width:
                resize_params['width'] = width
            if height:
                resize_params['height'] = height

        # 创建视频片段
        segment = VideoSegment(
            file_path=input_file,
            resize_params=resize_params
        )

        # 处理视频
        video_clip = self.video_processor.process_segment(segment)

        # 导出视频
        video_clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"缩放后的视频已保存到: {output_file}")
        video_clip.close()

    # ==================== 音频处理方法 ====================

    def add_background_music(self, video_file: str, music_file: str,
                              output_file: str, volume: float = 0.3,
                              fade_in: float = 2.0, fade_out: float = 2.0,
                              loop: bool = True):
        """
        为视频添加背景音乐
        
        参数:
            video_file: 视频文件路径
            music_file: 音乐文件路径
            output_file: 输出文件路径
            volume: 音乐音量（相对于视频原音）
            fade_in: 淡入时长
            fade_out: 淡出时长
            loop: 是否循环播放
        """
        print(f"开始为视频添加背景音乐...")
        print(f"视频: {video_file}")
        print(f"音乐: {music_file}")
        
        # 加载视频
        video_clip = self.video_processor.load_video(video_file)

        # 添加背景音乐
        video_with_music = self.audio_processor.add_background_music(
            video_clip, music_file, volume, fade_in, fade_out, loop
        )

        # 导出视频
        video_with_music.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"添加音乐后的视频已保存到: {output_file}")
        video_clip.close()
        video_with_music.close()

    def batch_add_music(self, video_files: List[str], music_files: List[str],
                         output_dir: str, volume: float = 0.3):
        """
        批量为视频添加背景音乐
        
        参数:
            video_files: 视频文件路径列表
            music_files: 音乐文件路径列表
            output_dir: 输出目录
            volume: 音乐音量
        """
        print(f"开始批量处理 {len(video_files)} 个视频...")
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        # 批量添加音乐
        output_files = self.audio_processor.batch_add_background_music(
            video_files, music_files, output_dir, volume
        )

        print(f"批量处理完成！")
        print(f"输出文件: {output_files}")
        return output_files

    # ==================== 字幕处理方法 ====================

    def add_subtitles(self, video_file: str, subtitle_file: str,
                      output_file: str, style_preset: str = 'default'):
        """
        为视频添加字幕
        
        参数:
            video_file: 视频文件路径
            subtitle_file: 字幕文件路径（SRT/VTT格式）
            output_file: 输出文件路径
            style_preset: 字幕样式预设
        """
        print(f"开始为视频添加字幕...")
        print(f"视频: {video_file}")
        print(f"字幕: {subtitle_file}")
        
        # 加载视频
        video_clip = self.video_processor.load_video(video_file)

        # 获取字幕样式
        style = self.subtitle_processor.get_style_preset(style_preset)

        # 创建字幕配置
        config = SubtitleConfig(
            file_path=subtitle_file,
            style=style
        )

        # 添加字幕
        video_with_subtitles = self.subtitle_processor.add_subtitles_to_video(
            video_clip, config
        )

        # 导出视频
        video_with_subtitles.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"添加字幕后的视频已保存到: {output_file}")
        video_clip.close()
        video_with_subtitles.close()

    # ==================== 滤镜特效方法 ====================

    def apply_filter(self, input_file: str, output_file: str,
                     filter_name: str, **kwargs):
        """
        为视频应用滤镜
        
        参数:
            input_file: 输入文件路径
            output_file: 输出文件路径
            filter_name: 滤镜名称
            **kwargs: 滤镜参数
        """
        print(f"开始为视频应用滤镜: {filter_name}")
        
        # 加载视频
        video_clip = self.video_processor.load_video(input_file)

        # 创建滤镜配置
        filter_config = self.filter_processor.create_filter_config(
            name=filter_name,
            params=kwargs
        )

        # 应用滤镜
        filtered_clip = self.filter_processor.apply_filter(
            video_clip, filter_config
        )

        # 导出视频
        filtered_clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"应用滤镜后的视频已保存到: {output_file}")
        video_clip.close()
        filtered_clip.close()

    def apply_filter_preset(self, input_file: str, output_file: str,
                             preset_name: str):
        """
        应用滤镜预设
        
        参数:
            input_file: 输入文件路径
            output_file: 输出文件路径
            preset_name: 预设名称
        """
        print(f"开始应用滤镜预设: {preset_name}")
        
        # 加载视频
        video_clip = self.video_processor.load_video(input_file)

        # 应用滤镜预设
        filtered_clip = self.filter_processor.apply_preset(
            video_clip, preset_name
        )

        # 导出视频
        filtered_clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"应用滤镜预设后的视频已保存到: {output_file}")
        video_clip.close()
        filtered_clip.close()

    # ==================== 导出方法 ====================

    def export_to_multiple_resolutions(self, input_file: str,
                                        output_dir: str,
                                        resolutions: List[tuple] = None,
                                        presets: List[str] = None):
        """
        导出视频到多个分辨率
        
        参数:
            input_file: 输入文件路径
            output_dir: 输出目录
            resolutions: 分辨率列表
            presets: 预设名称列表
        """
        print(f"开始导出视频到多个分辨率...")
        
        # 加载视频
        video_clip = self.video_processor.load_video(input_file)

        # 获取基础文件名
        base_name = os.path.splitext(os.path.basename(input_file))[0]

        # 导出到多个分辨率
        output_files = self.export_processor.export_to_multiple_resolutions(
            video_clip, output_dir, base_name, resolutions, presets
        )

        print(f"导出完成！")
        print(f"输出文件: {output_files}")
        video_clip.close()
        return output_files

    # ==================== 任务队列方法 ====================

    def create_edit_task(self, task_type: str, name: str,
                         parameters: dict, priority: TaskPriority = TaskPriority.NORMAL) -> Task:
        """
        创建编辑任务
        
        参数:
            task_type: 任务类型
            name: 任务名称
            parameters: 任务参数
            priority: 任务优先级
            
        返回:
            创建的任务对象
        """
        task = Task(
            name=name,
            task_type=task_type,
            priority=priority,
            parameters=parameters
        )

        task_id = self.task_queue.add_task(task)
        print(f"任务已创建，ID: {task_id}")

        return task

    def start_task_queue(self):
        """
        启动任务队列
        """
        self.task_queue.start()
        print("任务队列已启动")

    def stop_task_queue(self):
        """
        停止任务队列
        """
        self.task_queue.stop()
        print("任务队列已停止")

    def get_task_status(self, task_id: str) -> Optional[Task]:
        """
        获取任务状态
        
        参数:
            task_id: 任务ID
            
        返回:
            任务对象或None
        """
        return self.task_queue.get_task(task_id)

    def get_all_tasks(self) -> List[Task]:
        """
        获取所有任务
        
        返回:
            任务列表
        """
        return self.task_queue.get_all_tasks()

    # ==================== 模板管理方法 ====================

    def list_templates(self, category: str = None) -> List[EditTemplate]:
        """
        列出模板
        
        参数:
            category: 分类（可选）
            
        返回:
            模板列表
        """
        if category:
            return self.template_manager.get_templates_by_category(category)
        else:
            return self.template_manager.get_all_templates()

    def use_template(self, template_id: str, video_files: List[str],
                     output_file: str):
        """
        使用模板
        
        参数:
            template_id: 模板ID
            video_files: 视频文件列表
            output_file: 输出文件路径
        """
        template = self.template_manager.get_template(template_id)
        if not template:
            raise ValueError(f"模板不存在: {template_id}")

        print(f"使用模板: {template.name}")
        print(f"描述: {template.description}")

        # 创建视频组合
        segments = []
        for file_path in video_files:
            segment = VideoSegment(
                file_path=file_path,
                # 可以从模板中获取更多参数
            )
            segments.append(segment)

        composition = VideoComposition(
            segments=segments,
            output_resolution=template.output_resolution,
            output_fps=template.output_fps
        )

        video_clip = self.video_processor.create_composition(composition)

        # 导出视频
        video_clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )

        print(f"使用模板生成的视频已保存到: {output_file}")
        video_clip.close()

        # 增加使用计数
        self.template_manager.increment_usage(template_id)

    # ==================== 工具方法 ====================

    def get_video_info(self, file_path: str) -> dict:
        """
        获取视频信息
        
        参数:
            file_path: 视频文件路径
            
        返回:
            视频信息字典
        """
        return self.video_processor.get_video_info(file_path)

    def get_available_resolutions(self) -> dict:
        """
        获取可用的分辨率预设
        
        返回:
            分辨率预设字典
        """
        return self.video_processor.get_available_resolutions()

    def get_available_filters(self) -> dict:
        """
        获取可用的滤镜
        
        返回:
            滤镜字典
        """
        return self.filter_processor.get_available_filters()

    def get_available_filter_presets(self) -> dict:
        """
        获取可用的滤镜预设
        
        返回:
            滤镜预设字典
        """
        return self.filter_processor.get_available_presets()

    def get_available_export_presets(self) -> dict:
        """
        获取可用的导出预设
        
        返回:
            导出预设字典
        """
        return self.export_processor.get_available_presets()


# ==================== 命令行接口 ====================

def main():
    """
    主函数 - 命令行入口
    """
    parser = argparse.ArgumentParser(
        description='短视频素材批量剪辑与自动混剪工具 (Video Editor v1.0.0)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 拼接多个视频
  python main.py concat --videos video1.mp4 video2.mp4 --output output.mp4
  
  # 添加背景音乐
  python main.py add_music --video input.mp4 --music bgm.mp3 --output output.mp4
  
  # 添加字幕
  python main.py add_subtitles --video input.mp4 --subtitle subtitle.srt --output output.mp4
  
  # 应用滤镜
  python main.py apply_filter --video input.mp4 --filter sepia --output output.mp4
  
  # 批量导出不同分辨率
  python main.py export_multi --video input.mp4 --output_dir ./output
  
  # 用户登录
  python main.py login --username admin --password admin123
        '''
    )

    # 子命令解析器
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # ==================== 登录命令 ====================
    login_parser = subparsers.add_parser('login', help='用户登录')
    login_parser.add_argument('--username', required=True, help='用户名')
    login_parser.add_argument('--password', required=True, help='密码')

    # ==================== 视频拼接命令 ====================
    concat_parser = subparsers.add_parser('concat', help='拼接多个视频')
    concat_parser.add_argument('--videos', required=True, nargs='+', help='视频文件列表')
    concat_parser.add_argument('--output', required=True, help='输出文件路径')
    concat_parser.add_argument('--resolution', default='1920x1080', help='输出分辨率 (默认: 1920x1080)')
    concat_parser.add_argument('--fps', type=float, default=30.0, help='帧率 (默认: 30)')

    # ==================== 视频裁剪命令 ====================
    crop_parser = subparsers.add_parser('crop', help='裁剪视频')
    crop_parser.add_argument('--video', required=True, help='输入视频文件')
    crop_parser.add_argument('--output', required=True, help='输出文件路径')
    crop_parser.add_argument('--x1', type=int, default=0, help='裁剪区域左上角X坐标')
    crop_parser.add_argument('--y1', type=int, default=0, help='裁剪区域左上角Y坐标')
    crop_parser.add_argument('--x2', type=int, default=None, help='裁剪区域右下角X坐标')
    crop_parser.add_argument('--y2', type=int, default=None, help='裁剪区域右下角Y坐标')

    # ==================== 视频缩放命令 ====================
    resize_parser = subparsers.add_parser('resize', help='缩放视频')
    resize_parser.add_argument('--video', required=True, help='输入视频文件')
    resize_parser.add_argument('--output', required=True, help='输出文件路径')
    resize_parser.add_argument('--width', type=int, help='目标宽度')
    resize_parser.add_argument('--height', type=int, help='目标高度')
    resize_parser.add_argument('--scale', type=float, help='缩放比例')

    # ==================== 添加背景音乐命令 ====================
    music_parser = subparsers.add_parser('add_music', help='添加背景音乐')
    music_parser.add_argument('--video', required=True, help='输入视频文件')
    music_parser.add_argument('--music', required=True, help='背景音乐文件')
    music_parser.add_argument('--output', required=True, help='输出文件路径')
    music_parser.add_argument('--volume', type=float, default=0.3, help='音乐音量 (0.0-1.0, 默认: 0.3)')
    music_parser.add_argument('--fade_in', type=float, default=2.0, help='淡入时长 (秒, 默认: 2)')
    music_parser.add_argument('--fade_out', type=float, default=2.0, help='淡出时长 (秒, 默认: 2)')
    music_parser.add_argument('--no_loop', action='store_true', help='不循环播放音乐')

    # ==================== 添加字幕命令 ====================
    subtitle_parser = subparsers.add_parser('add_subtitles', help='添加字幕')
    subtitle_parser.add_argument('--video', required=True, help='输入视频文件')
    subtitle_parser.add_argument('--subtitle', required=True, help='字幕文件 (SRT/VTT格式)')
    subtitle_parser.add_argument('--output', required=True, help='输出文件路径')
    subtitle_parser.add_argument('--style', default='default', help='字幕样式预设 (默认: default)')

    # ==================== 应用滤镜命令 ====================
    filter_parser = subparsers.add_parser('apply_filter', help='应用滤镜')
    filter_parser.add_argument('--video', required=True, help='输入视频文件')
    filter_parser.add_argument('--filter', required=True, help='滤镜名称')
    filter_parser.add_argument('--output', required=True, help='输出文件路径')
    filter_parser.add_argument('--params', nargs='*', help='滤镜参数 (格式: key=value)')

    # ==================== 应用滤镜预设命令 ====================
    filter_preset_parser = subparsers.add_parser('apply_filter_preset', help='应用滤镜预设')
    filter_preset_parser.add_argument('--video', required=True, help='输入视频文件')
    filter_preset_parser.add_argument('--preset', required=True, help='滤镜预设名称')
    filter_preset_parser.add_argument('--output', required=True, help='输出文件路径')

    # ==================== 多分辨率导出命令 ====================
    export_parser = subparsers.add_parser('export_multi', help='导出到多个分辨率')
    export_parser.add_argument('--video', required=True, help='输入视频文件')
    export_parser.add_argument('--output_dir', required=True, help='输出目录')
    export_parser.add_argument('--resolutions', nargs='*', help='分辨率列表 (格式: 1920x1080)')
    export_parser.add_argument('--presets', nargs='*', help='导出预设名称列表')

    # ==================== 查看视频信息命令 ====================
    info_parser = subparsers.add_parser('video_info', help='查看视频信息')
    info_parser.add_argument('--video', required=True, help='视频文件路径')

    # ==================== 列出可用预设命令 ====================
    list_parser = subparsers.add_parser('list', help='列出可用预设')
    list_parser.add_argument('--type', required=True, choices=['resolutions', 'filters', 'filter_presets', 'export_presets', 'templates'],
                              help='预设类型')

    # ==================== 解析参数 ====================
    args = parser.parse_args()

    # 创建应用实例
    app = VideoEditorApp()

    # 执行命令
    if args.command == 'login':
        # 登录命令
        success = app.login(args.username, args.password)
        if not success:
            sys.exit(1)

    elif args.command == 'concat':
        # 视频拼接命令
        # 解析分辨率
        resolution_parts = args.resolution.split('x')
        resolution = (int(resolution_parts[0]), int(resolution_parts[1]))
        
        app.concat_videos(
            video_files=args.videos,
            output_file=args.output,
            resolution=resolution,
            fps=args.fps
        )

    elif args.command == 'crop':
        # 视频裁剪命令
        app.crop_video(
            input_file=args.video,
            output_file=args.output,
            x1=args.x1,
            y1=args.y1,
            x2=args.x2,
            y2=args.y2
        )

    elif args.command == 'resize':
        # 视频缩放命令
        app.resize_video(
            input_file=args.video,
            output_file=args.output,
            width=args.width,
            height=args.height,
            scale=args.scale
        )

    elif args.command == 'add_music':
        # 添加背景音乐命令
        app.add_background_music(
            video_file=args.video,
            music_file=args.music,
            output_file=args.output,
            volume=args.volume,
            fade_in=args.fade_in,
            fade_out=args.fade_out,
            loop=not args.no_loop
        )

    elif args.command == 'add_subtitles':
        # 添加字幕命令
        app.add_subtitles(
            video_file=args.video,
            subtitle_file=args.subtitle,
            output_file=args.output,
            style_preset=args.style
        )

    elif args.command == 'apply_filter':
        # 应用滤镜命令
        # 解析滤镜参数
        filter_params = {}
        if args.params:
            for param in args.params:
                key, value = param.split('=')
                # 尝试转换为数字
                try:
                    if '.' in value:
                        filter_params[key] = float(value)
                    else:
                        filter_params[key] = int(value)
                except ValueError:
                    filter_params[key] = value
        
        app.apply_filter(
            input_file=args.video,
            output_file=args.output,
            filter_name=args.filter,
            **filter_params
        )

    elif args.command == 'apply_filter_preset':
        # 应用滤镜预设命令
        app.apply_filter_preset(
            input_file=args.video,
            output_file=args.output,
            preset_name=args.preset
        )

    elif args.command == 'export_multi':
        # 多分辨率导出命令
        # 解析分辨率列表
        resolutions = None
        if args.resolutions:
            resolutions = []
            for res in args.resolutions:
                parts = res.split('x')
                resolutions.append((int(parts[0]), int(parts[1])))
        
        app.export_to_multiple_resolutions(
            input_file=args.video,
            output_dir=args.output_dir,
            resolutions=resolutions,
            presets=args.presets
        )

    elif args.command == 'video_info':
        # 查看视频信息命令
        info = app.get_video_info(args.video)
        print("\n视频信息:")
        print("=" * 50)
        for key, value in info.items():
            print(f"{key}: {value}")

    elif args.command == 'list':
        # 列出预设命令
        if args.type == 'resolutions':
            resolutions = app.get_available_resolutions()
            print("\n可用分辨率预设:")
            print("=" * 50)
            for name, res in resolutions.items():
                print(f"{name}: {res[0]}x{res[1]}")

        elif args.type == 'filters':
            filters = app.get_available_filters()
            print("\n可用滤镜:")
            print("=" * 50)
            for name, info in filters.items():
                print(f"\n{name}:")
                print(f"  描述: {info['description']}")
                if info['params']:
                    print(f"  参数: {info['params']}")

        elif args.type == 'filter_presets':
            presets = app.get_available_filter_presets()
            print("\n可用滤镜预设:")
            print("=" * 50)
            for name, info in presets.items():
                print(f"\n{name}:")
                print(f"  描述: {info['description']}")

        elif args.type == 'export_presets':
            presets = app.get_available_export_presets()
            print("\n可用导出预设:")
            print("=" * 50)
            for name, info in presets.items():
                print(f"\n{name}:")
                print(f"  分辨率: {info['resolution']}")
                print(f"  帧率: {info['fps']}")
                print(f"  视频比特率: {info['video_bitrate']}")

        elif args.type == 'templates':
            templates = app.list_templates()
            print("\n可用模板:")
            print("=" * 50)
            for template in templates:
                print(f"\n{template.name} (ID: {template.template_id})")
                print(f"  分类: {template.category}")
                print(f"  描述: {template.description}")
                print(f"  分辨率: {template.output_resolution}")
                print(f"  系统预设: {'是' if template.is_system else '否'}")

    else:
        # 没有提供命令，显示帮助
        parser.print_help()


if __name__ == '__main__':
    main()
