# -*- coding: utf-8 -*-
"""
核心模块包 - 包含视频编辑的所有核心功能
"""

from .video_processor import VideoProcessor
from .audio_processor import AudioProcessor
from .subtitle_processor import SubtitleProcessor
from .filter_processor import FilterProcessor
from .export_processor import ExportProcessor
from .task_queue import TaskQueue
from .template_manager import TemplateManager
from .permission_manager import PermissionManager, UserRole, Permission

__all__ = [
    'VideoProcessor', 'AudioProcessor', 'SubtitleProcessor',
    'FilterProcessor', 'ExportProcessor', 'TaskQueue',
    'TemplateManager', 'PermissionManager', 'UserRole', 'Permission'
]
