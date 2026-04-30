# -*- coding: utf-8 -*-
"""
模板管理模块
实现剪辑模板的保存、加载、管理等功能
"""

import os
import json
import copy
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
import uuid


@dataclass
class VideoSegmentTemplate:
    """
    视频片段模板数据类
    """
    segment_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    file_pattern: str = ''  # 文件匹配模式（支持通配符）
    start_time: float = 0.0
    end_time: Optional[float] = None
    speed: float = 1.0
    volume: float = 1.0
    crop_params: Optional[Dict[str, Any]] = None
    resize_params: Optional[Dict[str, Any]] = None
    transition: Optional[str] = None
    transition_duration: float = 1.0
    filters: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AudioTrackTemplate:
    """
    音频轨道模板数据类
    """
    track_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    file_path: str = ''
    start_time: float = 0.0
    end_time: Optional[float] = None
    volume: float = 1.0
    fade_in: float = 0.0
    fade_out: float = 0.0
    loop: bool = False
    loop_count: Optional[int] = None


@dataclass
class SubtitleTemplate:
    """
    字幕模板数据类
    """
    subtitle_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    file_path: Optional[str] = None
    items: List[Dict[str, Any]] = field(default_factory=list)
    style: Dict[str, Any] = field(default_factory=dict)
    language: str = 'zh-CN'
    delay: float = 0.0


@dataclass
class ExportProfileTemplate:
    """
    导出配置模板数据类
    """
    profile_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ''
    resolution: tuple = (1920, 1080)
    fps: float = 30.0
    video_codec: str = 'libx264'
    audio_codec: str = 'aac'
    video_bitrate: Optional[str] = None
    audio_bitrate: str = '192k'
    format: str = 'mp4'
    preset: str = 'medium'
    crf: int = 23
    keep_aspect_ratio: bool = True
    letterbox: bool = True


@dataclass
class EditTemplate:
    """
    剪辑模板数据类
    完整的视频编辑配置模板
    """
    template_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ''
    description: str = ''
    category: str = 'general'  # 分类：'social_media', 'education', 'marketing', 'vlog', 'general'
    version: str = '1.0.0'
    author: str = ''
    
    # 视频配置
    video_segments: List[VideoSegmentTemplate] = field(default_factory=list)
    output_resolution: tuple = (1920, 1080)
    output_fps: float = 30.0
    background_color: tuple = (0, 0, 0)
    
    # 音频配置
    audio_tracks: List[AudioTrackTemplate] = field(default_factory=list)
    master_volume: float = 1.0
    
    # 字幕配置
    subtitles: List[SubtitleTemplate] = field(default_factory=list)
    
    # 滤镜配置
    global_filters: List[Dict[str, Any]] = field(default_factory=list)
    
    # 导出配置
    export_profiles: List[ExportProfileTemplate] = field(default_factory=list)
    
    # 元数据
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    usage_count: int = 0
    tags: List[str] = field(default_factory=list)
    is_favorite: bool = False
    is_system: bool = False  # 是否为系统预设模板

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        返回:
            字典表示
        """
        return {
            'template_id': self.template_id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'version': self.version,
            'author': self.author,
            'video_segments': [
                {
                    'segment_id': seg.segment_id,
                    'file_pattern': seg.file_pattern,
                    'start_time': seg.start_time,
                    'end_time': seg.end_time,
                    'speed': seg.speed,
                    'volume': seg.volume,
                    'crop_params': seg.crop_params,
                    'resize_params': seg.resize_params,
                    'transition': seg.transition,
                    'transition_duration': seg.transition_duration,
                    'filters': seg.filters
                }
                for seg in self.video_segments
            ],
            'output_resolution': list(self.output_resolution),
            'output_fps': self.output_fps,
            'background_color': list(self.background_color),
            'audio_tracks': [
                {
                    'track_id': track.track_id,
                    'file_path': track.file_path,
                    'start_time': track.start_time,
                    'end_time': track.end_time,
                    'volume': track.volume,
                    'fade_in': track.fade_in,
                    'fade_out': track.fade_out,
                    'loop': track.loop,
                    'loop_count': track.loop_count
                }
                for track in self.audio_tracks
            ],
            'master_volume': self.master_volume,
            'subtitles': [
                {
                    'subtitle_id': sub.subtitle_id,
                    'file_path': sub.file_path,
                    'items': sub.items,
                    'style': sub.style,
                    'language': sub.language,
                    'delay': sub.delay
                }
                for sub in self.subtitles
            ],
            'global_filters': self.global_filters,
            'export_profiles': [
                {
                    'profile_id': prof.profile_id,
                    'name': prof.name,
                    'resolution': list(prof.resolution),
                    'fps': prof.fps,
                    'video_codec': prof.video_codec,
                    'audio_codec': prof.audio_codec,
                    'video_bitrate': prof.video_bitrate,
                    'audio_bitrate': prof.audio_bitrate,
                    'format': prof.format,
                    'preset': prof.preset,
                    'crf': prof.crf,
                    'keep_aspect_ratio': prof.keep_aspect_ratio,
                    'letterbox': prof.letterbox
                }
                for prof in self.export_profiles
            ],
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'usage_count': self.usage_count,
            'tags': self.tags,
            'is_favorite': self.is_favorite,
            'is_system': self.is_system
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EditTemplate':
        """
        从字典创建模板
        
        参数:
            data: 字典数据
            
        返回:
            EditTemplate对象
        """
        # 解析视频片段
        video_segments = []
        for seg_data in data.get('video_segments', []):
            segment = VideoSegmentTemplate(
                segment_id=seg_data.get('segment_id', str(uuid.uuid4())[:8]),
                file_pattern=seg_data.get('file_pattern', ''),
                start_time=seg_data.get('start_time', 0.0),
                end_time=seg_data.get('end_time'),
                speed=seg_data.get('speed', 1.0),
                volume=seg_data.get('volume', 1.0),
                crop_params=seg_data.get('crop_params'),
                resize_params=seg_data.get('resize_params'),
                transition=seg_data.get('transition'),
                transition_duration=seg_data.get('transition_duration', 1.0),
                filters=seg_data.get('filters', [])
            )
            video_segments.append(segment)
        
        # 解析音频轨道
        audio_tracks = []
        for track_data in data.get('audio_tracks', []):
            track = AudioTrackTemplate(
                track_id=track_data.get('track_id', str(uuid.uuid4())[:8]),
                file_path=track_data.get('file_path', ''),
                start_time=track_data.get('start_time', 0.0),
                end_time=track_data.get('end_time'),
                volume=track_data.get('volume', 1.0),
                fade_in=track_data.get('fade_in', 0.0),
                fade_out=track_data.get('fade_out', 0.0),
                loop=track_data.get('loop', False),
                loop_count=track_data.get('loop_count')
            )
            audio_tracks.append(track)
        
        # 解析字幕
        subtitles = []
        for sub_data in data.get('subtitles', []):
            subtitle = SubtitleTemplate(
                subtitle_id=sub_data.get('subtitle_id', str(uuid.uuid4())[:8]),
                file_path=sub_data.get('file_path'),
                items=sub_data.get('items', []),
                style=sub_data.get('style', {}),
                language=sub_data.get('language', 'zh-CN'),
                delay=sub_data.get('delay', 0.0)
            )
            subtitles.append(subtitle)
        
        # 解析导出配置
        export_profiles = []
        for prof_data in data.get('export_profiles', []):
            profile = ExportProfileTemplate(
                profile_id=prof_data.get('profile_id', str(uuid.uuid4())[:8]),
                name=prof_data.get('name', ''),
                resolution=tuple(prof_data.get('resolution', [1920, 1080])),
                fps=prof_data.get('fps', 30.0),
                video_codec=prof_data.get('video_codec', 'libx264'),
                audio_codec=prof_data.get('audio_codec', 'aac'),
                video_bitrate=prof_data.get('video_bitrate'),
                audio_bitrate=prof_data.get('audio_bitrate', '192k'),
                format=prof_data.get('format', 'mp4'),
                preset=prof_data.get('preset', 'medium'),
                crf=prof_data.get('crf', 23),
                keep_aspect_ratio=prof_data.get('keep_aspect_ratio', True),
                letterbox=prof_data.get('letterbox', True)
            )
            export_profiles.append(profile)
        
        return cls(
            template_id=data.get('template_id', str(uuid.uuid4())[:8]),
            name=data.get('name', ''),
            description=data.get('description', ''),
            category=data.get('category', 'general'),
            version=data.get('version', '1.0.0'),
            author=data.get('author', ''),
            video_segments=video_segments,
            output_resolution=tuple(data.get('output_resolution', [1920, 1080])),
            output_fps=data.get('output_fps', 30.0),
            background_color=tuple(data.get('background_color', [0, 0, 0])),
            audio_tracks=audio_tracks,
            master_volume=data.get('master_volume', 1.0),
            subtitles=subtitles,
            global_filters=data.get('global_filters', []),
            export_profiles=export_profiles,
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now(),
            usage_count=data.get('usage_count', 0),
            tags=data.get('tags', []),
            is_favorite=data.get('is_favorite', False),
            is_system=data.get('is_system', False)
        )


class TemplateManager:
    """
    模板管理器类
    管理剪辑模板的保存、加载、搜索等功能
    """

    # 系统预设模板
    SYSTEM_PRESETS = {
        'tiktok_short': {
            'name': 'TikTok短视频',
            'description': '适用于TikTok的竖屏短视频模板，包含快速剪辑和背景音乐',
            'category': 'social_media',
            'output_resolution': (1080, 1920),
            'output_fps': 30.0,
            'video_segments': [],
            'audio_tracks': [],
            'export_profiles': [
                {
                    'name': 'TikTok',
                    'resolution': (1080, 1920),
                    'fps': 30.0,
                    'video_bitrate': '8M',
                    'format': 'mp4'
                }
            ]
        },
        'youtube_1080p': {
            'name': 'YouTube 1080p',
            'description': '标准YouTube视频模板，1080p分辨率，高质量导出',
            'category': 'social_media',
            'output_resolution': (1920, 1080),
            'output_fps': 30.0,
            'video_segments': [],
            'audio_tracks': [],
            'export_profiles': [
                {
                    'name': 'YouTube 1080p',
                    'resolution': (1920, 1080),
                    'fps': 30.0,
                    'video_bitrate': '12M',
                    'format': 'mp4'
                }
            ]
        },
        'instagram_post': {
            'name': 'Instagram帖子',
            'description': '正方形视频模板，适合Instagram帖子',
            'category': 'social_media',
            'output_resolution': (1080, 1080),
            'output_fps': 30.0,
            'video_segments': [],
            'audio_tracks': [],
            'export_profiles': [
                {
                    'name': 'Instagram',
                    'resolution': (1080, 1080),
                    'fps': 30.0,
                    'video_bitrate': '10M',
                    'format': 'mp4'
                }
            ]
        },
        'education_course': {
            'name': '教育课程',
            'description': '教育视频模板，包含字幕和清晰的画面设置',
            'category': 'education',
            'output_resolution': (1920, 1080),
            'output_fps': 30.0,
            'video_segments': [],
            'audio_tracks': [],
            'subtitles': [
                {
                    'style': {
                        'font_size': 48,
                        'font_color': 'white',
                        'stroke_color': 'black',
                        'stroke_width': 2,
                        'position': 'bottom'
                    }
                }
            ],
            'export_profiles': [
                {
                    'name': '高质量',
                    'resolution': (1920, 1080),
                    'fps': 30.0,
                    'crf': 18,
                    'format': 'mp4'
                },
                {
                    'name': '平衡',
                    'resolution': (1920, 1080),
                    'fps': 30.0,
                    'crf': 23,
                    'format': 'mp4'
                }
            ]
        },
        'product_promo': {
            'name': '产品宣传',
            'description': '产品宣传视频模板，包含滤镜特效和快速转场',
            'category': 'marketing',
            'output_resolution': (1920, 1080),
            'output_fps': 30.0,
            'video_segments': [],
            'audio_tracks': [],
            'global_filters': [
                {'name': 'contrast', 'params': {'factor': 1.2}, 'intensity': 1.0},
                {'name': 'saturation', 'params': {'factor': 1.1}, 'intensity': 1.0}
            ],
            'export_profiles': [
                {
                    'name': '高质量',
                    'resolution': (1920, 1080),
                    'fps': 30.0,
                    'crf': 16,
                    'format': 'mp4'
                }
            ]
        },
        'vlog_style': {
            'name': 'Vlog风格',
            'description': '日常Vlog模板，包含背景音乐和简单的转场效果',
            'category': 'vlog',
            'output_resolution': (1920, 1080),
            'output_fps': 30.0,
            'video_segments': [],
            'audio_tracks': [],
            'export_profiles': [
                {
                    'name': '1080p',
                    'resolution': (1920, 1080),
                    'fps': 30.0,
                    'format': 'mp4'
                },
                {
                    'name': '720p',
                    'resolution': (1280, 720),
                    'fps': 30.0,
                    'format': 'mp4'
                }
            ]
        }
    }

    # 分类定义
    CATEGORIES = {
        'social_media': '社交媒体',
        'education': '教育',
        'marketing': '营销',
        'vlog': 'Vlog',
        'general': '通用'
    }

    def __init__(self, template_dir: str = None):
        """
        初始化模板管理器
        
        参数:
            template_dir: 模板存储目录
        """
        self.template_dir = template_dir or os.path.join(
            os.path.expanduser('~'), '.video_editor', 'templates'
        )
        
        # 确保目录存在
        os.makedirs(self.template_dir, exist_ok=True)
        
        # 模板缓存
        self._templates: Dict[str, EditTemplate] = {}
        
        # 加载模板
        self._load_templates()

    def _load_templates(self):
        """
        加载所有模板
        """
        # 首先加载系统预设模板
        self._load_system_presets()
        
        # 然后加载用户自定义模板
        self._load_user_templates()

    def _load_system_presets(self):
        """
        加载系统预设模板
        """
        for preset_id, preset_data in self.SYSTEM_PRESETS.items():
            # 创建模板对象
            template = EditTemplate(
                template_id=preset_id,
                name=preset_data['name'],
                description=preset_data['description'],
                category=preset_data['category'],
                output_resolution=tuple(preset_data['output_resolution']),
                output_fps=preset_data['output_fps'],
                is_system=True
            )
            
            # 添加到缓存
            self._templates[preset_id] = template

    def _load_user_templates(self):
        """
        加载用户自定义模板
        """
        if not os.path.exists(self.template_dir):
            return
        
        # 遍历模板目录
        for filename in os.listdir(self.template_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(self.template_dir, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    template = EditTemplate.from_dict(data)
                    self._templates[template.template_id] = template
                except Exception as e:
                    # 忽略加载失败的模板
                    continue

    def save_template(self, template: EditTemplate) -> str:
        """
        保存模板
        
        参数:
            template: 模板对象
            
        返回:
            模板ID
        """
        # 更新时间戳
        template.updated_at = datetime.now()
        
        # 添加到缓存
        self._templates[template.template_id] = template
        
        # 保存到文件（如果不是系统模板）
        if not template.is_system:
            file_path = os.path.join(self.template_dir, f'{template.template_id}.json')
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(template.to_dict(), f, ensure_ascii=False, indent=2)
            except Exception as e:
                raise IOError(f"保存模板失败: {str(e)}")
        
        return template.template_id

    def get_template(self, template_id: str) -> Optional[EditTemplate]:
        """
        获取模板
        
        参数:
            template_id: 模板ID
            
        返回:
            EditTemplate对象或None
        """
        return self._templates.get(template_id)

    def get_all_templates(self) -> List[EditTemplate]:
        """
        获取所有模板
        
        返回:
            模板列表
        """
        return list(self._templates.values())

    def get_templates_by_category(self, category: str) -> List[EditTemplate]:
        """
        按分类获取模板
        
        参数:
            category: 分类名称
            
        返回:
            符合条件的模板列表
        """
        return [
            template for template in self._templates.values()
            if template.category == category
        ]

    def get_favorite_templates(self) -> List[EditTemplate]:
        """
        获取收藏的模板
        
        返回:
            收藏的模板列表
        """
        return [
            template for template in self._templates.values()
            if template.is_favorite
        ]

    def get_user_templates(self) -> List[EditTemplate]:
        """
        获取用户自定义模板
        
        返回:
            用户模板列表
        """
        return [
            template for template in self._templates.values()
            if not template.is_system
        ]

    def get_system_templates(self) -> List[EditTemplate]:
        """
        获取系统预设模板
        
        返回:
            系统模板列表
        """
        return [
            template for template in self._templates.values()
            if template.is_system
        ]

    def search_templates(self, keyword: str) -> List[EditTemplate]:
        """
        搜索模板
        
        参数:
            keyword: 搜索关键词
            
        返回:
            匹配的模板列表
        """
        keyword = keyword.lower()
        results = []
        
        for template in self._templates.values():
            # 搜索名称、描述、标签
            if (keyword in template.name.lower() or
                keyword in template.description.lower() or
                any(keyword in tag.lower() for tag in template.tags)):
                results.append(template)
        
        return results

    def delete_template(self, template_id: str) -> bool:
        """
        删除模板
        
        参数:
            template_id: 模板ID
            
        返回:
            是否成功删除
        """
        template = self._templates.get(template_id)
        if not template:
            return False
        
        # 不能删除系统模板
        if template.is_system:
            raise ValueError("不能删除系统预设模板")
        
        # 从缓存移除
        del self._templates[template_id]
        
        # 从文件删除
        file_path = os.path.join(self.template_dir, f'{template_id}.json')
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        
        return True

    def duplicate_template(self, template_id: str, new_name: str = None) -> EditTemplate:
        """
        复制模板
        
        参数:
            template_id: 源模板ID
            new_name: 新模板名称（可选）
            
        返回:
            新模板对象
        """
        source = self._templates.get(template_id)
        if not source:
            raise ValueError(f"模板不存在: {template_id}")
        
        # 创建副本
        new_template = copy.deepcopy(source)
        new_template.template_id = str(uuid.uuid4())[:8]
        new_template.name = new_name or f'{source.name} (副本)'
        new_template.is_system = False
        new_template.created_at = datetime.now()
        new_template.updated_at = datetime.now()
        new_template.usage_count = 0
        
        # 保存新模板
        self.save_template(new_template)
        
        return new_template

    def update_template(self, template_id: str, **kwargs) -> EditTemplate:
        """
        更新模板
        
        参数:
            template_id: 模板ID
            **kwargs: 要更新的字段
            
        返回:
            更新后的模板对象
        """
        template = self._templates.get(template_id)
        if not template:
            raise ValueError(f"模板不存在: {template_id}")
        
        # 不能修改系统模板
        if template.is_system:
            raise ValueError("不能修改系统预设模板")
        
        # 更新字段
        for key, value in kwargs.items():
            if hasattr(template, key):
                setattr(template, key, value)
        
        # 保存
        self.save_template(template)
        
        return template

    def toggle_favorite(self, template_id: str) -> bool:
        """
        切换收藏状态
        
        参数:
            template_id: 模板ID
            
        返回:
            新的收藏状态
        """
        template = self._templates.get(template_id)
        if not template:
            raise ValueError(f"模板不存在: {template_id}")
        
        template.is_favorite = not template.is_favorite
        self.save_template(template)
        
        return template.is_favorite

    def increment_usage(self, template_id: str):
        """
        增加使用计数
        
        参数:
            template_id: 模板ID
        """
        template = self._templates.get(template_id)
        if template:
            template.usage_count += 1
            self.save_template(template)

    def get_categories(self) -> Dict[str, str]:
        """
        获取所有分类
        
        返回:
            分类字典（键为分类ID，值为分类名称）
        """
        return self.CATEGORIES.copy()

    def get_most_used_templates(self, limit: int = 10) -> List[EditTemplate]:
        """
        获取最常用的模板
        
        参数:
            limit: 返回数量限制
            
        返回:
            按使用次数排序的模板列表
        """
        templates = sorted(
            self._templates.values(),
            key=lambda t: t.usage_count,
            reverse=True
        )
        return templates[:limit]

    def get_recent_templates(self, limit: int = 10) -> List[EditTemplate]:
        """
        获取最近更新的模板
        
        参数:
            limit: 返回数量限制
            
        返回:
            按更新时间排序的模板列表
        """
        templates = sorted(
            self._templates.values(),
            key=lambda t: t.updated_at,
            reverse=True
        )
        return templates[:limit]

    def export_template(self, template_id: str, export_path: str):
        """
        导出模板到文件
        
        参数:
            template_id: 模板ID
            export_path: 导出路径
        """
        template = self._templates.get(template_id)
        if not template:
            raise ValueError(f"模板不存在: {template_id}")
        
        # 确保目录存在
        export_dir = os.path.dirname(export_path)
        if export_dir and not os.path.exists(export_dir):
            os.makedirs(export_dir, exist_ok=True)
        
        # 导出到文件
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(template.to_dict(), f, ensure_ascii=False, indent=2)

    def import_template(self, import_path: str) -> EditTemplate:
        """
        从文件导入模板
        
        参数:
            import_path: 导入文件路径
            
        返回:
            导入的模板对象
        """
        if not os.path.exists(import_path):
            raise FileNotFoundError(f"模板文件不存在: {import_path}")
        
        # 读取文件
        with open(import_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 创建模板
        template = EditTemplate.from_dict(data)
        template.is_system = False  # 导入的模板都是用户模板
        
        # 生成新的ID（避免冲突）
        if template.template_id in self._templates:
            template.template_id = str(uuid.uuid4())[:8]
        
        # 保存
        self.save_template(template)
        
        return template
