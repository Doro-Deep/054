# -*- coding: utf-8 -*-
"""
权限管理模块
实现用户角色管理、权限分级、访问控制等功能
"""

import os
import json
import hashlib
from typing import List, Dict, Optional, Set, Any
from dataclasses import dataclass, field, asdict
from enum import Enum, auto
from datetime import datetime
from pathlib import Path
import uuid


class Permission(Enum):
    """
    权限枚举
    定义系统中的所有权限
    """
    # 视频编辑权限
    VIDEO_EDIT = 'video:edit'  # 视频编辑
    VIDEO_CROP = 'video:crop'  # 视频裁剪
    VIDEO_RESIZE = 'video:resize'  # 视频缩放
    VIDEO_CONCAT = 'video:concat'  # 视频拼接
    VIDEO_TRANSITION = 'video:transition'  # 转场效果
    
    # 音频处理权限
    AUDIO_EDIT = 'audio:edit'  # 音频编辑
    AUDIO_MIX = 'audio:mix'  # 音频混合
    AUDIO_VOLUME = 'audio:volume'  # 音量调节
    AUDIO_FADES = 'audio:fades'  # 淡入淡出
    
    # 字幕处理权限
    SUBTITLE_EDIT = 'subtitle:edit'  # 字幕编辑
    SUBTITLE_ADD = 'subtitle:add'  # 添加字幕
    SUBTITLE_STYLE = 'subtitle:style'  # 字幕样式
    
    # 滤镜特效权限
    FILTER_APPLY = 'filter:apply'  # 应用滤镜
    FILTER_CUSTOM = 'filter:custom'  # 自定义滤镜
    FILTER_PRESET = 'filter:preset'  # 滤镜预设
    
    # 导出权限
    EXPORT_BASIC = 'export:basic'  # 基础导出
    EXPORT_PREMIUM = 'export:premium'  # 高级导出（4K等）
    EXPORT_BATCH = 'export:batch'  # 批量导出
    EXPORT_CUSTOM = 'export:custom'  # 自定义导出配置
    
    # 模板权限
    TEMPLATE_VIEW = 'template:view'  # 查看模板
    TEMPLATE_USE = 'template:use'  # 使用模板
    TEMPLATE_CREATE = 'template:create'  # 创建模板
    TEMPLATE_EDIT = 'template:edit'  # 编辑模板
    TEMPLATE_DELETE = 'template:delete'  # 删除模板
    TEMPLATE_SHARE = 'template:share'  # 分享模板
    
    # 任务权限
    TASK_VIEW = 'task:view'  # 查看任务
    TASK_CREATE = 'task:create'  # 创建任务
    TASK_EDIT = 'task:edit'  # 编辑任务
    TASK_DELETE = 'task:delete'  # 删除任务
    TASK_PRIORITY = 'task:priority'  # 设置任务优先级
    TASK_BATCH = 'task:batch'  # 批量任务处理
    
    # 系统权限
    SYSTEM_VIEW = 'system:view'  # 查看系统信息
    SYSTEM_CONFIG = 'system:config'  # 系统配置
    SYSTEM_USER = 'system:user'  # 用户管理
    SYSTEM_LOG = 'system:log'  # 日志查看


class UserRole(Enum):
    """
    用户角色枚举
    定义系统中的用户角色
    """
    GUEST = 'guest'  # 访客
    USER = 'user'  # 普通用户
    EDITOR = 'editor'  # 编辑者
    PROFESSIONAL = 'professional'  # 专业版用户
    ADMIN = 'admin'  # 管理员
    SUPER_ADMIN = 'super_admin'  # 超级管理员


# 角色权限映射
ROLE_PERMISSIONS = {
    UserRole.GUEST: {
        Permission.TEMPLATE_VIEW,
        Permission.SYSTEM_VIEW,
    },
    UserRole.USER: {
        # 视频编辑
        Permission.VIDEO_EDIT,
        Permission.VIDEO_CROP,
        Permission.VIDEO_RESIZE,
        # 音频处理
        Permission.AUDIO_EDIT,
        Permission.AUDIO_VOLUME,
        # 字幕
        Permission.SUBTITLE_ADD,
        Permission.SUBTITLE_STYLE,
        # 滤镜
        Permission.FILTER_APPLY,
        Permission.FILTER_PRESET,
        # 导出
        Permission.EXPORT_BASIC,
        # 模板
        Permission.TEMPLATE_VIEW,
        Permission.TEMPLATE_USE,
        # 任务
        Permission.TASK_VIEW,
        Permission.TASK_CREATE,
        # 系统
        Permission.SYSTEM_VIEW,
    },
    UserRole.EDITOR: {
        # 继承USER的所有权限
        *ROLE_PERMISSIONS[UserRole.USER],
        # 视频编辑增强
        Permission.VIDEO_CONCAT,
        Permission.VIDEO_TRANSITION,
        # 音频处理增强
        Permission.AUDIO_MIX,
        Permission.AUDIO_FADES,
        # 字幕增强
        Permission.SUBTITLE_EDIT,
        # 滤镜增强
        Permission.FILTER_CUSTOM,
        # 导出增强
        Permission.EXPORT_BATCH,
        # 模板增强
        Permission.TEMPLATE_CREATE,
        Permission.TEMPLATE_EDIT,
        # 任务增强
        Permission.TASK_EDIT,
        Permission.TASK_DELETE,
    },
    UserRole.PROFESSIONAL: {
        # 继承EDITOR的所有权限
        *ROLE_PERMISSIONS[UserRole.EDITOR],
        # 高级导出
        Permission.EXPORT_PREMIUM,
        Permission.EXPORT_CUSTOM,
        # 高级模板
        Permission.TEMPLATE_DELETE,
        Permission.TEMPLATE_SHARE,
        # 高级任务
        Permission.TASK_PRIORITY,
        Permission.TASK_BATCH,
    },
    UserRole.ADMIN: {
        # 继承PROFESSIONAL的所有权限
        *ROLE_PERMISSIONS[UserRole.PROFESSIONAL],
        # 系统管理
        Permission.SYSTEM_CONFIG,
        Permission.SYSTEM_USER,
        Permission.SYSTEM_LOG,
    },
    UserRole.SUPER_ADMIN: {
        # 所有权限
        *{p for p in Permission},
    },
}


@dataclass
class User:
    """
    用户数据类
    """
    user_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    username: str = ''
    email: str = ''
    password_hash: str = ''  # 密码哈希值
    role: UserRole = UserRole.USER
    display_name: str = ''
    avatar: str = ''
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    custom_permissions: Set[Permission] = field(default_factory=set)
    quota: Dict[str, Any] = field(default_factory=lambda: {
        'max_projects': 10,  # 最大项目数
        'max_storage_mb': 1024,  # 最大存储空间（MB）
        'max_export_resolution': (1920, 1080),  # 最大导出分辨率
        'daily_export_count': 10,  # 每日导出次数
    })
    settings: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)

    def get_all_permissions(self) -> Set[Permission]:
        """
        获取用户的所有权限（角色权限 + 自定义权限）
        
        返回:
            权限集合
        """
        role_permissions = ROLE_PERMISSIONS.get(self.role, set())
        return role_permissions.union(self.custom_permissions)

    def has_permission(self, permission: Permission) -> bool:
        """
        检查用户是否拥有某个权限
        
        参数:
            permission: 要检查的权限
            
        返回:
            是否拥有权限
        """
        # 超级管理员拥有所有权限
        if self.role == UserRole.SUPER_ADMIN:
            return True
        
        all_permissions = self.get_all_permissions()
        return permission in all_permissions

    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """
        检查用户是否拥有任一权限
        
        参数:
            permissions: 权限列表
            
        返回:
            是否拥有任一权限
        """
        return any(self.has_permission(p) for p in permissions)

    def has_all_permissions(self, permissions: List[Permission]) -> bool:
        """
        检查用户是否拥有所有权限
        
        参数:
            permissions: 权限列表
            
        返回:
            是否拥有所有权限
        """
        return all(self.has_permission(p) for p in permissions)

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        返回:
            字典表示
        """
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'password_hash': self.password_hash,
            'role': self.role.value,
            'display_name': self.display_name,
            'avatar': self.avatar,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'custom_permissions': [p.value for p in self.custom_permissions],
            'quota': self.quota,
            'settings': self.settings,
            'tags': self.tags
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """
        从字典创建用户
        
        参数:
            data: 字典数据
            
        返回:
            User对象
        """
        custom_permissions = set()
        for perm_value in data.get('custom_permissions', []):
            try:
                custom_permissions.add(Permission(perm_value))
            except ValueError:
                continue
        
        return cls(
            user_id=data.get('user_id', str(uuid.uuid4())[:8]),
            username=data.get('username', ''),
            email=data.get('email', ''),
            password_hash=data.get('password_hash', ''),
            role=UserRole(data.get('role', UserRole.USER.value)),
            display_name=data.get('display_name', ''),
            avatar=data.get('avatar', ''),
            is_active=data.get('is_active', True),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now(),
            last_login=datetime.fromisoformat(data['last_login']) if data.get('last_login') else None,
            custom_permissions=custom_permissions,
            quota=data.get('quota', {
                'max_projects': 10,
                'max_storage_mb': 1024,
                'max_export_resolution': (1920, 1080),
                'daily_export_count': 10,
            }),
            settings=data.get('settings', {}),
            tags=data.get('tags', [])
        )


class PermissionManager:
    """
    权限管理器类
    管理用户、角色、权限的核心类
    """

    def __init__(self, data_dir: str = None):
        """
        初始化权限管理器
        
        参数:
            data_dir: 数据存储目录
        """
        self.data_dir = data_dir or os.path.join(
            os.path.expanduser('~'), '.video_editor', 'permissions'
        )
        
        # 确保目录存在
        os.makedirs(self.data_dir, exist_ok=True)
        
        # 用户存储
        self._users: Dict[str, User] = {}
        self._username_index: Dict[str, str] = {}  # username -> user_id
        self._email_index: Dict[str, str] = {}  # email -> user_id
        
        # 当前登录用户
        self._current_user: Optional[User] = None
        
        # 加载用户数据
        self._load_users()
        
        # 如果没有用户，创建默认管理员
        self._create_default_admin()

    def _load_users(self):
        """
        加载用户数据
        """
        users_file = os.path.join(self.data_dir, 'users.json')
        
        if not os.path.exists(users_file):
            return
        
        try:
            with open(users_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for user_data in data.get('users', []):
                user = User.from_dict(user_data)
                self._users[user.user_id] = user
                self._username_index[user.username] = user.user_id
                if user.email:
                    self._email_index[user.email] = user.user_id
                    
        except Exception as e:
            # 加载失败，静默处理
            pass

    def _save_users(self):
        """
        保存用户数据
        """
        users_file = os.path.join(self.data_dir, 'users.json')
        
        try:
            data = {
                'users': [user.to_dict() for user in self._users.values()],
                'saved_at': datetime.now().isoformat()
            }
            
            with open(users_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            raise IOError(f"保存用户数据失败: {str(e)}")

    def _create_default_admin(self):
        """
        创建默认管理员账户
        """
        if self._users:
            return
        
        # 创建默认管理员
        admin_user = User(
            user_id='admin_001',
            username='admin',
            email='admin@videoeditor.com',
            password_hash=self._hash_password('admin123'),
            role=UserRole.SUPER_ADMIN,
            display_name='系统管理员',
            is_active=True
        )
        
        # 创建默认普通用户
        guest_user = User(
            user_id='guest_001',
            username='guest',
            email='guest@videoeditor.com',
            password_hash=self._hash_password('guest123'),
            role=UserRole.GUEST,
            display_name='访客用户',
            is_active=True
        )
        
        # 添加到存储
        self._users[admin_user.user_id] = admin_user
        self._users[guest_user.user_id] = guest_user
        self._username_index[admin_user.username] = admin_user.user_id
        self._username_index[guest_user.username] = guest_user.user_id
        self._email_index[admin_user.email] = admin_user.user_id
        self._email_index[guest_user.email] = guest_user.user_id
        
        # 保存
        self._save_users()

    def _hash_password(self, password: str) -> str:
        """
        哈希密码
        
        参数:
            password: 原始密码
            
        返回:
            密码哈希值
        """
        # 使用SHA-256哈希
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def _verify_password(self, password: str, password_hash: str) -> bool:
        """
        验证密码
        
        参数:
            password: 原始密码
            password_hash: 密码哈希值
            
        返回:
            密码是否匹配
        """
        return self._hash_password(password) == password_hash

    def create_user(self, username: str, password: str, 
                     email: str = '', role: UserRole = UserRole.USER,
                     display_name: str = '') -> User:
        """
        创建新用户
        
        参数:
            username: 用户名
            password: 密码
            email: 邮箱
            role: 角色
            display_name: 显示名称
            
        返回:
            创建的User对象
        """
        # 检查用户名是否已存在
        if username in self._username_index:
            raise ValueError(f"用户名已存在: {username}")
        
        # 检查邮箱是否已存在
        if email and email in self._email_index:
            raise ValueError(f"邮箱已被注册: {email}")
        
        # 创建用户
        user = User(
            username=username,
            email=email,
            password_hash=self._hash_password(password),
            role=role,
            display_name=display_name or username
        )
        
        # 添加到存储
        self._users[user.user_id] = user
        self._username_index[user.username] = user.user_id
        if user.email:
            self._email_index[user.email] = user.user_id
        
        # 保存
        self._save_users()
        
        return user

    def get_user(self, user_id: str) -> Optional[User]:
        """
        根据ID获取用户
        
        参数:
            user_id: 用户ID
            
        返回:
            User对象或None
        """
        return self._users.get(user_id)

    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        根据用户名获取用户
        
        参数:
            username: 用户名
            
        返回:
            User对象或None
        """
        user_id = self._username_index.get(username)
        return self._users.get(user_id) if user_id else None

    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        根据邮箱获取用户
        
        参数:
            email: 邮箱
            
        返回:
            User对象或None
        """
        user_id = self._email_index.get(email)
        return self._users.get(user_id) if user_id else None

    def get_all_users(self) -> List[User]:
        """
        获取所有用户
        
        返回:
            用户列表
        """
        return list(self._users.values())

    def update_user(self, user_id: str, **kwargs) -> User:
        """
        更新用户信息
        
        参数:
            user_id: 用户ID
            **kwargs: 要更新的字段
            
        返回:
            更新后的User对象
        """
        user = self._users.get(user_id)
        if not user:
            raise ValueError(f"用户不存在: {user_id}")
        
        # 处理特殊字段
        if 'password' in kwargs:
            user.password_hash = self._hash_password(kwargs.pop('password'))
        
        # 处理角色更改
        if 'role' in kwargs:
            new_role = kwargs['role']
            if isinstance(new_role, str):
                kwargs['role'] = UserRole(new_role)
        
        # 处理自定义权限
        if 'custom_permissions' in kwargs:
            perms = kwargs['custom_permissions']
            if isinstance(perms, list):
                kwargs['custom_permissions'] = set(
                    Permission(p) if isinstance(p, str) else p for p in perms
                )
        
        # 更新字段
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        # 更新时间戳
        user.updated_at = datetime.now()
        
        # 保存
        self._save_users()
        
        return user

    def delete_user(self, user_id: str) -> bool:
        """
        删除用户
        
        参数:
            user_id: 用户ID
            
        返回:
            是否成功删除
        """
        user = self._users.get(user_id)
        if not user:
            return False
        
        # 不能删除最后一个超级管理员
        if user.role == UserRole.SUPER_ADMIN:
            super_admin_count = sum(
                1 for u in self._users.values() 
                if u.role == UserRole.SUPER_ADMIN
            )
            if super_admin_count <= 1:
                raise ValueError("不能删除最后一个超级管理员账户")
        
        # 从索引移除
        if user.username in self._username_index:
            del self._username_index[user.username]
        if user.email and user.email in self._email_index:
            del self._email_index[user.email]
        
        # 从存储移除
        del self._users[user_id]
        
        # 保存
        self._save_users()
        
        return True

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        用户认证
        
        参数:
            username: 用户名或邮箱
            password: 密码
            
        返回:
            认证成功返回User对象，否则返回None
        """
        # 尝试按用户名查找
        user = self.get_user_by_username(username)
        
        # 如果没找到，尝试按邮箱查找
        if not user:
            user = self.get_user_by_email(username)
        
        if not user:
            return None
        
        # 检查账户是否激活
        if not user.is_active:
            return None
        
        # 验证密码
        if not self._verify_password(password, user.password_hash):
            return None
        
        # 更新登录时间
        user.last_login = datetime.now()
        user.updated_at = datetime.now()
        self._save_users()
        
        # 设置为当前用户
        self._current_user = user
        
        return user

    def logout(self):
        """
        登出当前用户
        """
        self._current_user = None

    def get_current_user(self) -> Optional[User]:
        """
        获取当前登录用户
        
        返回:
            当前用户或None
        """
        return self._current_user

    def require_permission(self, permission: Permission, user: User = None):
        """
        权限检查装饰器（用于方法）
        
        参数:
            permission: 需要的权限
            user: 用户（默认使用当前用户）
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                check_user = user or self._current_user
                
                if not check_user:
                    raise PermissionError("用户未登录")
                
                if not check_user.has_permission(permission):
                    raise PermissionError(
                        f"权限不足。需要权限: {permission.value}"
                    )
                
                return func(*args, **kwargs)
            return wrapper
        return decorator

    def check_permission(self, permission: Permission, user: User = None) -> bool:
        """
        检查权限
        
        参数:
            permission: 权限
            user: 用户（默认使用当前用户）
            
        返回:
            是否有权限
        """
        check_user = user or self._current_user
        
        if not check_user:
            return False
        
        return check_user.has_permission(permission)

    def get_role_permissions(self, role: UserRole) -> Set[Permission]:
        """
        获取角色的权限
        
        参数:
            role: 用户角色
            
        返回:
            权限集合
        """
        return ROLE_PERMISSIONS.get(role, set())

    def get_all_roles(self) -> Dict[UserRole, str]:
        """
        获取所有角色及其描述
        
        返回:
            角色字典
        """
        role_descriptions = {
            UserRole.GUEST: '访客用户 - 仅可查看模板',
            UserRole.USER: '普通用户 - 基础视频编辑功能',
            UserRole.EDITOR: '编辑者 - 增强编辑功能',
            UserRole.PROFESSIONAL: '专业版用户 - 全部编辑功能',
            UserRole.ADMIN: '管理员 - 用户管理权限',
            UserRole.SUPER_ADMIN: '超级管理员 - 全部权限',
        }
        return role_descriptions

    def get_all_permissions(self) -> Dict[Permission, str]:
        """
        获取所有权限及其描述
        
        返回:
            权限字典
        """
        permission_descriptions = {
            # 视频编辑
            Permission.VIDEO_EDIT: '视频编辑',
            Permission.VIDEO_CROP: '视频裁剪',
            Permission.VIDEO_RESIZE: '视频缩放',
            Permission.VIDEO_CONCAT: '视频拼接',
            Permission.VIDEO_TRANSITION: '转场效果',
            
            # 音频处理
            Permission.AUDIO_EDIT: '音频编辑',
            Permission.AUDIO_MIX: '音频混合',
            Permission.AUDIO_VOLUME: '音量调节',
            Permission.AUDIO_FADES: '淡入淡出',
            
            # 字幕
            Permission.SUBTITLE_EDIT: '字幕编辑',
            Permission.SUBTITLE_ADD: '添加字幕',
            Permission.SUBTITLE_STYLE: '字幕样式',
            
            # 滤镜
            Permission.FILTER_APPLY: '应用滤镜',
            Permission.FILTER_CUSTOM: '自定义滤镜',
            Permission.FILTER_PRESET: '滤镜预设',
            
            # 导出
            Permission.EXPORT_BASIC: '基础导出',
            Permission.EXPORT_PREMIUM: '高级导出',
            Permission.EXPORT_BATCH: '批量导出',
            Permission.EXPORT_CUSTOM: '自定义导出配置',
            
            # 模板
            Permission.TEMPLATE_VIEW: '查看模板',
            Permission.TEMPLATE_USE: '使用模板',
            Permission.TEMPLATE_CREATE: '创建模板',
            Permission.TEMPLATE_EDIT: '编辑模板',
            Permission.TEMPLATE_DELETE: '删除模板',
            Permission.TEMPLATE_SHARE: '分享模板',
            
            # 任务
            Permission.TASK_VIEW: '查看任务',
            Permission.TASK_CREATE: '创建任务',
            Permission.TASK_EDIT: '编辑任务',
            Permission.TASK_DELETE: '删除任务',
            Permission.TASK_PRIORITY: '设置任务优先级',
            Permission.TASK_BATCH: '批量任务处理',
            
            # 系统
            Permission.SYSTEM_VIEW: '查看系统信息',
            Permission.SYSTEM_CONFIG: '系统配置',
            Permission.SYSTEM_USER: '用户管理',
            Permission.SYSTEM_LOG: '日志查看',
        }
        return permission_descriptions

    def add_custom_permission(self, user_id: str, permission: Permission) -> bool:
        """
        为用户添加自定义权限
        
        参数:
            user_id: 用户ID
            permission: 权限
            
        返回:
            是否成功添加
        """
        user = self._users.get(user_id)
        if not user:
            return False
        
        user.custom_permissions.add(permission)
        user.updated_at = datetime.now()
        self._save_users()
        
        return True

    def remove_custom_permission(self, user_id: str, permission: Permission) -> bool:
        """
        移除用户的自定义权限
        
        参数:
            user_id: 用户ID
            permission: 权限
            
        返回:
            是否成功移除
        """
        user = self._users.get(user_id)
        if not user:
            return False
        
        if permission in user.custom_permissions:
            user.custom_permissions.remove(permission)
            user.updated_at = datetime.now()
            self._save_users()
            return True
        
        return False

    def change_user_role(self, user_id: str, new_role: UserRole) -> User:
        """
        更改用户角色
        
        参数:
            user_id: 用户ID
            new_role: 新角色
            
        返回:
            更新后的User对象
        """
        user = self._users.get(user_id)
        if not user:
            raise ValueError(f"用户不存在: {user_id}")
        
        # 不能降级最后一个超级管理员
        if user.role == UserRole.SUPER_ADMIN and new_role != UserRole.SUPER_ADMIN:
            super_admin_count = sum(
                1 for u in self._users.values() 
                if u.role == UserRole.SUPER_ADMIN
            )
            if super_admin_count <= 1:
                raise ValueError("不能降级最后一个超级管理员账户")
        
        user.role = new_role
        user.updated_at = datetime.now()
        self._save_users()
        
        return user

    def activate_user(self, user_id: str) -> bool:
        """
        激活用户
        
        参数:
            user_id: 用户ID
            
        返回:
            是否成功激活
        """
        user = self._users.get(user_id)
        if not user:
            return False
        
        user.is_active = True
        user.updated_at = datetime.now()
        self._save_users()
        
        return True

    def deactivate_user(self, user_id: str) -> bool:
        """
        禁用用户
        
        参数:
            user_id: 用户ID
            
        返回:
            是否成功禁用
        """
        user = self._users.get(user_id)
        if not user:
            return False
        
        # 不能禁用最后一个超级管理员
        if user.role == UserRole.SUPER_ADMIN:
            super_admin_count = sum(
                1 for u in self._users.values() 
                if u.role == UserRole.SUPER_ADMIN and u.is_active
            )
            if super_admin_count <= 1:
                raise ValueError("不能禁用最后一个超级管理员账户")
        
        user.is_active = False
        user.updated_at = datetime.now()
        self._save_users()
        
        return True
