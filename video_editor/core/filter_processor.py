# -*- coding: utf-8 -*-
"""
滤镜特效模块
实现各种视频滤镜、特效叠加、色彩调整等功能
"""

import os
from typing import List, Tuple, Optional, Union, Dict, Callable
from dataclasses import dataclass, field
from pathlib import Path

# 滤镜处理库导入
try:
    from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip
    from moviepy.video.fx.all import (
        colorx, blackwhite, invert_colors, mirror_x, mirror_y,
        rotate, resize, crop, fadein, fadeout
    )
    import numpy as np
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False


@dataclass
class FilterConfig:
    """
    滤镜配置数据类
    用于存储单个滤镜的配置参数
    """
    name: str  # 滤镜名称
    params: dict = field(default_factory=dict)  # 滤镜参数
    intensity: float = 1.0  # 滤镜强度（0.0-1.0）
    start_time: float = 0.0  # 开始时间（秒）
    end_time: Optional[float] = None  # 结束时间（秒），None表示到视频末尾


@dataclass
class EffectConfig:
    """
    特效配置数据类
    用于存储视频特效的配置参数
    """
    filters: List[FilterConfig] = field(default_factory=list)  # 滤镜列表
    transitions: List[dict] = field(default_factory=list)  # 转场特效列表
    overlays: List[dict] = field(default_factory=list)  # 叠加层列表


class FilterProcessor:
    """
    滤镜处理器类
    提供各种视频滤镜、色彩调整、特效叠加等功能
    """

    # 内置滤镜定义
    FILTERS = {
        # 色彩调整类
        'brightness': {
            'description': '调整亮度',
            'params': {'factor': 1.0},
            'param_ranges': {'factor': (0.0, 3.0)}
        },
        'contrast': {
            'description': '调整对比度',
            'params': {'factor': 1.0},
            'param_ranges': {'factor': (0.0, 3.0)}
        },
        'saturation': {
            'description': '调整饱和度',
            'params': {'factor': 1.0},
            'param_ranges': {'factor': (0.0, 3.0)}
        },
        'sepia': {
            'description': '复古棕褐色滤镜',
            'params': {},
            'param_ranges': {}
        },
        'grayscale': {
            'description': '黑白滤镜',
            'params': {},
            'param_ranges': {}
        },
        'invert': {
            'description': '反色滤镜',
            'params': {},
            'param_ranges': {}
        },
        
        # 几何变换类
        'mirror': {
            'description': '水平镜像',
            'params': {},
            'param_ranges': {}
        },
        'flip': {
            'description': '垂直翻转',
            'params': {},
            'param_ranges': {}
        },
        'rotate': {
            'description': '旋转',
            'params': {'angle': 0.0},
            'param_ranges': {'angle': (-360.0, 360.0)}
        },
        
        # 艺术效果类
        'vignette': {
            'description': '暗角效果',
            'params': {'intensity': 0.5},
            'param_ranges': {'intensity': (0.0, 1.0)}
        },
        'gaussian_blur': {
            'description': '高斯模糊',
            'params': {'radius': 5},
            'param_ranges': {'radius': (1, 50)}
        },
        'sharpen': {
            'description': '锐化',
            'params': {'factor': 1.5},
            'param_ranges': {'factor': (1.0, 5.0)}
        },
        'emboss': {
            'description': '浮雕效果',
            'params': {},
            'param_ranges': {}
        },
        'edge_detect': {
            'description': '边缘检测',
            'params': {},
            'param_ranges': {}
        },
        
        # 转场特效类
        'fade_in': {
            'description': '淡入',
            'params': {'duration': 1.0},
            'param_ranges': {'duration': (0.1, 10.0)}
        },
        'fade_out': {
            'description': '淡出',
            'params': {'duration': 1.0},
            'param_ranges': {'duration': (0.1, 10.0)}
        },
        'crossfade': {
            'description': '交叉淡入淡出',
            'params': {'duration': 1.0},
            'param_ranges': {'duration': (0.1, 5.0)}
        }
    }

    # 滤镜预设组合
    FILTER_PRESETS = {
        'cinematic': {
            'description': '电影感效果',
            'filters': [
                {'name': 'contrast', 'params': {'factor': 1.2}},
                {'name': 'saturation', 'params': {'factor': 0.8}},
                {'name': 'vignette', 'params': {'intensity': 0.3}}
            ]
        },
        'vintage': {
            'description': '复古效果',
            'filters': [
                {'name': 'sepia', 'params': {}},
                {'name': 'contrast', 'params': {'factor': 1.1}},
                {'name': 'vignette', 'params': {'intensity': 0.5}}
            ]
        },
        'dramatic': {
            'description': '戏剧效果',
            'filters': [
                {'name': 'contrast', 'params': {'factor': 1.5}},
                {'name': 'saturation', 'params': {'factor': 1.3}},
                {'name': 'sharpen', 'params': {'factor': 2.0}}
            ]
        },
        'soft': {
            'description': '柔和效果',
            'filters': [
                {'name': 'brightness', 'params': {'factor': 1.1}},
                {'name': 'saturation', 'params': {'factor': 0.9}},
                {'name': 'gaussian_blur', 'params': {'radius': 2}}
            ]
        },
        'night_vision': {
            'description': '夜视效果',
            'filters': [
                {'name': 'grayscale', 'params': {}},
                {'name': 'contrast', 'params': {'factor': 1.3}},
                {'name': 'brightness', 'params': {'factor': 1.2}}
            ]
        },
        'warm': {
            'description': '暖色效果',
            'filters': [
                {'name': 'sepia', 'params': {}},
                {'name': 'brightness', 'params': {'factor': 1.05}}
            ]
        },
        'cool': {
            'description': '冷色效果',
            'filters': [
                {'name': 'saturation', 'params': {'factor': 0.8}},
                {'name': 'contrast', 'params': {'factor': 1.1}}
            ]
        }
    }

    def __init__(self):
        """
        初始化滤镜处理器
        """
        if not MOVIEPY_AVAILABLE:
            raise ImportError(
                "moviepy库未安装，请运行: pip install moviepy"
            )

    def apply_filter(self, clip, filter_config: FilterConfig):
        """
        应用单个滤镜
        
        参数:
            clip: 视频剪辑
            filter_config: 滤镜配置
            
        返回:
            应用滤镜后的视频剪辑
        """
        filter_name = filter_config.name.lower()
        params = filter_config.params
        intensity = filter_config.intensity

        # 确保强度在有效范围内
        intensity = max(0.0, min(1.0, intensity))

        # 应用滤镜
        if filter_name == 'brightness':
            factor = params.get('factor', 1.0) * intensity
            return self._apply_brightness(clip, factor)
        
        elif filter_name == 'contrast':
            factor = params.get('factor', 1.0) * intensity
            return self._apply_contrast(clip, factor)
        
        elif filter_name == 'saturation':
            factor = params.get('factor', 1.0) * intensity
            return self._apply_saturation(clip, factor)
        
        elif filter_name == 'sepia':
            if intensity > 0:
                return self._apply_sepia(clip, intensity)
            return clip
        
        elif filter_name == 'grayscale':
            if intensity > 0:
                return blackwhite(clip)
            return clip
        
        elif filter_name == 'invert':
            if intensity > 0:
                return invert_colors(clip)
            return clip
        
        elif filter_name == 'mirror':
            if intensity > 0:
                return mirror_x(clip)
            return clip
        
        elif filter_name == 'flip':
            if intensity > 0:
                return mirror_y(clip)
            return clip
        
        elif filter_name == 'rotate':
            angle = params.get('angle', 0.0) * intensity
            return rotate(clip, angle)
        
        elif filter_name == 'vignette':
            vignette_intensity = params.get('intensity', 0.5) * intensity
            return self._apply_vignette(clip, vignette_intensity)
        
        elif filter_name == 'gaussian_blur':
            radius = params.get('radius', 5)
            if intensity > 0:
                return self._apply_gaussian_blur(clip, radius, intensity)
            return clip
        
        elif filter_name == 'sharpen':
            factor = params.get('factor', 1.5) * intensity
            return self._apply_sharpen(clip, factor)
        
        elif filter_name == 'fade_in':
            duration = params.get('duration', 1.0)
            return fadein(clip, duration)
        
        elif filter_name == 'fade_out':
            duration = params.get('duration', 1.0)
            return fadeout(clip, duration)
        
        else:
            # 未知滤镜，返回原剪辑
            return clip

    def _apply_brightness(self, clip, factor: float):
        """
        应用亮度调整
        
        参数:
            clip: 视频剪辑
            factor: 亮度因子（1.0为原始亮度）
            
        返回:
            调整后的视频剪辑
        """
        if factor == 1.0:
            return clip
        
        def adjust_brightness(image):
            return np.clip(image * factor, 0, 255).astype(np.uint8)
        
        return clip.fl_image(adjust_brightness)

    def _apply_contrast(self, clip, factor: float):
        """
        应用对比度调整
        
        参数:
            clip: 视频剪辑
            factor: 对比度因子（1.0为原始对比度）
            
        返回:
            调整后的视频剪辑
        """
        if factor == 1.0:
            return clip
        
        def adjust_contrast(image):
            # 对比度调整公式：new = (old - 128) * factor + 128
            return np.clip((image - 128) * factor + 128, 0, 255).astype(np.uint8)
        
        return clip.fl_image(adjust_contrast)

    def _apply_saturation(self, clip, factor: float):
        """
        应用饱和度调整
        
        参数:
            clip: 视频剪辑
            factor: 饱和度因子（1.0为原始饱和度）
            
        返回:
            调整后的视频剪辑
        """
        if factor == 1.0:
            return clip
        
        def adjust_saturation(image):
            # 转换到YUV色彩空间
            if len(image.shape) == 3 and image.shape[2] == 3:
                # RGB到YUV的近似转换
                r = image[:, :, 0].astype(float)
                g = image[:, :, 1].astype(float)
                b = image[:, :, 2].astype(float)
                
                y = 0.299 * r + 0.587 * g + 0.114 * b
                u = -0.147 * r - 0.289 * g + 0.436 * b
                v = 0.615 * r - 0.515 * g - 0.100 * b
                
                # 调整饱和度（缩放UV分量）
                u = u * factor
                v = v * factor
                
                # 转换回RGB
                r = y + 1.140 * v
                g = y - 0.395 * u - 0.581 * v
                b = y + 2.032 * u
                
                return np.clip(np.stack([r, g, b], axis=2), 0, 255).astype(np.uint8)
            return image
        
        return clip.fl_image(adjust_saturation)

    def _apply_sepia(self, clip, intensity: float = 1.0):
        """
        应用棕褐色滤镜
        
        参数:
            clip: 视频剪辑
            intensity: 滤镜强度
            
        返回:
            调整后的视频剪辑
        """
        def apply_sepia(image):
            if len(image.shape) == 3 and image.shape[2] == 3:
                r = image[:, :, 0].astype(float)
                g = image[:, :, 1].astype(float)
                b = image[:, :, 2].astype(float)
                
                # 棕褐色转换
                tr = 0.393 * r + 0.769 * g + 0.189 * b
                tg = 0.349 * r + 0.686 * g + 0.168 * b
                tb = 0.272 * r + 0.534 * g + 0.131 * b
                
                # 混合原始和棕褐色
                tr = r * (1 - intensity) + tr * intensity
                tg = g * (1 - intensity) + tg * intensity
                tb = b * (1 - intensity) + tb * intensity
                
                return np.clip(np.stack([tr, tg, tb], axis=2), 0, 255).astype(np.uint8)
            return image
        
        return clip.fl_image(apply_sepia)

    def _apply_vignette(self, clip, intensity: float = 0.5):
        """
        应用暗角效果
        
        参数:
            clip: 视频剪辑
            intensity: 暗角强度
            
        返回:
            调整后的视频剪辑
        """
        def apply_vignette(image):
            rows, cols = image.shape[:2]
            
            # 创建中心到边缘的距离矩阵
            x = np.linspace(-1, 1, cols)
            y = np.linspace(-1, 1, rows)
            xx, yy = np.meshgrid(x, y)
            dist = np.sqrt(xx**2 + yy**2)
            
            # 创建暗角遮罩（中心亮，边缘暗）
            mask = 1 - (dist * intensity)
            mask = np.clip(mask, 0, 1)
            
            # 应用遮罩
            if len(image.shape) == 3:
                mask = np.stack([mask] * image.shape[2], axis=2)
            
            return (image * mask).astype(np.uint8)
        
        return clip.fl_image(apply_vignette)

    def _apply_gaussian_blur(self, clip, radius: int = 5, intensity: float = 1.0):
        """
        应用高斯模糊
        
        参数:
            clip: 视频剪辑
            radius: 模糊半径
            intensity: 模糊强度
            
        返回:
            调整后的视频剪辑
        """
        try:
            from scipy.ndimage import gaussian_filter
            
            def apply_blur(image):
                if intensity == 0:
                    return image
                
                # 应用高斯模糊
                sigma = radius * intensity
                blurred = gaussian_filter(image, sigma=sigma)
                
                # 混合原始和模糊图像
                result = image * (1 - intensity) + blurred * intensity
                return result.astype(np.uint8)
            
            return clip.fl_image(apply_blur)
        except ImportError:
            # 如果没有scipy，返回原剪辑
            return clip

    def _apply_sharpen(self, clip, factor: float = 1.5):
        """
        应用锐化效果
        
        参数:
            clip: 视频剪辑
            factor: 锐化因子
            
        返回:
            调整后的视频剪辑
        """
        try:
            from scipy.ndimage import convolve
            
            # 锐化卷积核
            kernel = np.array([
                [-1, -1, -1],
                [-1,  9, -1],
                [-1, -1, -1]
            ])
            
            def apply_sharpen(image):
                if len(image.shape) == 3:
                    # 对每个通道应用锐化
                    result = np.zeros_like(image)
                    for i in range(image.shape[2]):
                        result[:, :, i] = convolve(image[:, :, i], kernel)
                    
                    # 限制值范围
                    result = np.clip(result, 0, 255)
                    
                    # 混合原始和锐化图像
                    blend = factor - 1
                    result = image * (1 - blend) + result * blend
                    return np.clip(result, 0, 255).astype(np.uint8)
                return image
            
            return clip.fl_image(apply_sharpen)
        except ImportError:
            # 如果没有scipy，返回原剪辑
            return clip

    def apply_multiple_filters(self, clip, filters: List[FilterConfig]):
        """
        应用多个滤镜
        
        参数:
            clip: 视频剪辑
            filters: 滤镜配置列表
            
        返回:
            应用滤镜后的视频剪辑
        """
        result = clip
        
        for filter_config in filters:
            # 检查滤镜是否有时间限制
            if filter_config.start_time > 0 or filter_config.end_time is not None:
                # 分段应用滤镜
                result = self._apply_filter_with_timing(result, filter_config)
            else:
                # 全程应用滤镜
                result = self.apply_filter(result, filter_config)
        
        return result

    def _apply_filter_with_timing(self, clip, filter_config: FilterConfig):
        """
        在指定时间范围内应用滤镜
        
        参数:
            clip: 视频剪辑
            filter_config: 滤镜配置
            
        返回:
            应用滤镜后的视频剪辑
        """
        from moviepy.editor import concatenate_videoclips
        
        start = filter_config.start_time
        end = filter_config.end_time if filter_config.end_time is not None else clip.duration
        
        # 确保时间范围有效
        if start >= end or start >= clip.duration:
            return clip
        
        # 分割视频
        clips = []
        
        # 滤镜前的部分
        if start > 0:
            pre_clip = clip.subclip(0, start)
            clips.append(pre_clip)
        
        # 滤镜部分
        filter_clip = clip.subclip(start, end)
        filter_clip = self.apply_filter(filter_clip, filter_config)
        clips.append(filter_clip)
        
        # 滤镜后的部分
        if end < clip.duration:
            post_clip = clip.subclip(end, clip.duration)
            clips.append(post_clip)
        
        # 连接所有部分
        return concatenate_videoclips(clips)

    def apply_preset(self, clip, preset_name: str):
        """
        应用滤镜预设
        
        参数:
            clip: 视频剪辑
            preset_name: 预设名称
            
        返回:
            应用预设后的视频剪辑
        """
        if preset_name not in self.FILTER_PRESETS:
            raise ValueError(f"未知的滤镜预设: {preset_name}。可用预设: {list(self.FILTER_PRESETS.keys())}")
        
        preset = self.FILTER_PRESETS[preset_name]
        filter_configs = []
        
        for filter_info in preset['filters']:
            filter_config = FilterConfig(
                name=filter_info['name'],
                params=filter_info['params'],
                intensity=1.0
            )
            filter_configs.append(filter_config)
        
        return self.apply_multiple_filters(clip, filter_configs)

    def get_available_filters(self) -> dict:
        """
        获取所有可用的滤镜
        
        返回:
            滤镜信息字典
        """
        return self.FILTERS.copy()

    def get_available_presets(self) -> dict:
        """
        获取所有可用的滤镜预设
        
        返回:
            滤镜预设字典
        """
        return self.FILTER_PRESETS.copy()

    def create_filter_config(self, name: str, params: dict = None,
                              intensity: float = 1.0,
                              start_time: float = 0.0,
                              end_time: float = None) -> FilterConfig:
        """
        创建滤镜配置
        
        参数:
            name: 滤镜名称
            params: 滤镜参数
            intensity: 滤镜强度
            start_time: 开始时间
            end_time: 结束时间
            
        返回:
            FilterConfig对象
        """
        if name not in self.FILTERS:
            raise ValueError(f"未知的滤镜名称: {name}。可用滤镜: {list(self.FILTERS.keys())}")
        
        default_params = self.FILTERS[name]['params'].copy()
        if params:
            default_params.update(params)
        
        return FilterConfig(
            name=name,
            params=default_params,
            intensity=intensity,
            start_time=start_time,
            end_time=end_time
        )
