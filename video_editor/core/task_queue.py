# -*- coding: utf-8 -*-
"""
任务队列处理模块
实现任务队列管理、任务调度、进度跟踪等功能
"""

import os
import time
import threading
import json
from typing import List, Dict, Optional, Callable, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, Future
import uuid


class TaskStatus(Enum):
    """
    任务状态枚举
    """
    PENDING = 'pending'  # 等待中
    QUEUED = 'queued'  # 已加入队列
    RUNNING = 'running'  # 运行中
    PAUSED = 'paused'  # 已暂停
    COMPLETED = 'completed'  # 已完成
    FAILED = 'failed'  # 失败
    CANCELLED = 'cancelled'  # 已取消


class TaskPriority(Enum):
    """
    任务优先级枚举
    """
    LOW = 0  # 低优先级
    NORMAL = 1  # 正常优先级
    HIGH = 2  # 高优先级
    URGENT = 3  # 紧急优先级


@dataclass
class TaskProgress:
    """
    任务进度数据类
    """
    current: int = 0  # 当前进度
    total: int = 100  # 总进度
    percentage: float = 0.0  # 进度百分比
    message: str = ''  # 进度消息
    start_time: Optional[datetime] = None  # 开始时间
    end_time: Optional[datetime] = None  # 结束时间
    elapsed_seconds: float = 0.0  # 已用时间（秒）
    estimated_remaining: float = 0.0  # 预计剩余时间（秒）


@dataclass
class Task:
    """
    任务数据类
    表示一个待执行的编辑任务
    """
    task_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])  # 任务ID
    name: str = ''  # 任务名称
    description: str = ''  # 任务描述
    task_type: str = ''  # 任务类型：'video_edit', 'audio_edit', 'subtitle_add', 'export', 'batch_process'
    priority: TaskPriority = TaskPriority.NORMAL  # 优先级
    status: TaskStatus = TaskStatus.PENDING  # 状态
    progress: TaskProgress = field(default_factory=TaskProgress)  # 进度
    parameters: Dict[str, Any] = field(default_factory=dict)  # 任务参数
    result: Dict[str, Any] = field(default_factory=dict)  # 执行结果
    error_message: str = ''  # 错误信息
    created_at: datetime = field(default_factory=datetime.now)  # 创建时间
    updated_at: datetime = field(default_factory=datetime.now)  # 更新时间
    dependencies: List[str] = field(default_factory=list)  # 依赖任务ID列表
    tags: List[str] = field(default_factory=list)  # 标签列表

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        返回:
            字典表示
        """
        return {
            'task_id': self.task_id,
            'name': self.name,
            'description': self.description,
            'task_type': self.task_type,
            'priority': self.priority.value,
            'status': self.status.value,
            'progress': {
                'current': self.progress.current,
                'total': self.progress.total,
                'percentage': self.progress.percentage,
                'message': self.progress.message,
                'start_time': self.progress.start_time.isoformat() if self.progress.start_time else None,
                'end_time': self.progress.end_time.isoformat() if self.progress.end_time else None,
                'elapsed_seconds': self.progress.elapsed_seconds,
                'estimated_remaining': self.progress.estimated_remaining
            },
            'parameters': self.parameters,
            'result': self.result,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'dependencies': self.dependencies,
            'tags': self.tags
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """
        从字典创建任务
        
        参数:
            data: 字典数据
            
        返回:
            Task对象
        """
        progress_data = data.get('progress', {})
        progress = TaskProgress(
            current=progress_data.get('current', 0),
            total=progress_data.get('total', 100),
            percentage=progress_data.get('percentage', 0.0),
            message=progress_data.get('message', ''),
            start_time=datetime.fromisoformat(progress_data['start_time']) if progress_data.get('start_time') else None,
            end_time=datetime.fromisoformat(progress_data['end_time']) if progress_data.get('end_time') else None,
            elapsed_seconds=progress_data.get('elapsed_seconds', 0.0),
            estimated_remaining=progress_data.get('estimated_remaining', 0.0)
        )

        return cls(
            task_id=data.get('task_id', str(uuid.uuid4())[:8]),
            name=data.get('name', ''),
            description=data.get('description', ''),
            task_type=data.get('task_type', ''),
            priority=TaskPriority(data.get('priority', TaskPriority.NORMAL.value)),
            status=TaskStatus(data.get('status', TaskStatus.PENDING.value)),
            progress=progress,
            parameters=data.get('parameters', {}),
            result=data.get('result', {}),
            error_message=data.get('error_message', ''),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now(),
            dependencies=data.get('dependencies', []),
            tags=data.get('tags', [])
        )


class TaskQueue:
    """
    任务队列类
    管理视频编辑任务的调度和执行
    """

    def __init__(self, max_workers: int = 2, 
                 auto_save: bool = True,
                 save_path: str = None):
        """
        初始化任务队列
        
        参数:
            max_workers: 最大并行工作线程数
            auto_save: 是否自动保存队列状态
            save_path: 保存路径
        """
        self.max_workers = max_workers
        self.auto_save = auto_save
        self.save_path = save_path or os.path.join(os.path.expanduser('~'), '.video_editor', 'task_queue.json')
        
        # 任务存储
        self._tasks: Dict[str, Task] = {}  # 所有任务
        self._queue: List[str] = []  # 待执行队列（按优先级排序）
        self._running_tasks: Dict[str, Future] = {}  # 正在运行的任务
        
        # 执行器
        self._executor: Optional[ThreadPoolExecutor] = None
        
        # 回调函数
        self._task_callbacks: Dict[str, List[Callable]] = {
            'status_change': [],
            'progress_update': [],
            'completed': [],
            'failed': [],
            'cancelled': []
        }
        
        # 锁
        self._lock = threading.RLock()
        
        # 运行状态
        self._is_running = False
        self._monitor_thread: Optional[threading.Thread] = None

        # 加载已保存的队列
        self._load_queue()

    def add_task(self, task: Task) -> str:
        """
        添加任务到队列
        
        参数:
            task: 任务对象
            
        返回:
            任务ID
        """
        with self._lock:
            # 检查任务是否已存在
            if task.task_id in self._tasks:
                raise ValueError(f"任务ID已存在: {task.task_id}")
            
            # 存储任务
            task.status = TaskStatus.QUEUED
            task.updated_at = datetime.now()
            self._tasks[task.task_id] = task
            
            # 按优先级插入队列
            self._insert_into_queue(task.task_id, task.priority)
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发状态变更回调
            self._trigger_callbacks('status_change', task)
        
        return task.task_id

    def add_tasks(self, tasks: List[Task]) -> List[str]:
        """
        批量添加任务
        
        参数:
            tasks: 任务列表
            
        返回:
            任务ID列表
        """
        task_ids = []
        for task in tasks:
            task_id = self.add_task(task)
            task_ids.append(task_id)
        return task_ids

    def _insert_into_queue(self, task_id: str, priority: TaskPriority):
        """
        按优先级将任务插入队列
        
        参数:
            task_id: 任务ID
            priority: 优先级
        """
        # 找到插入位置（高优先级在前）
        insert_index = 0
        for i, queued_id in enumerate(self._queue):
            queued_task = self._tasks.get(queued_id)
            if queued_task and queued_task.priority.value > priority.value:
                insert_index = i + 1
            else:
                break
        
        self._queue.insert(insert_index, task_id)

    def get_task(self, task_id: str) -> Optional[Task]:
        """
        获取任务
        
        参数:
            task_id: 任务ID
            
        返回:
            Task对象或None
        """
        with self._lock:
            return self._tasks.get(task_id)

    def get_all_tasks(self) -> List[Task]:
        """
        获取所有任务
        
        返回:
            任务列表
        """
        with self._lock:
            return list(self._tasks.values())

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        """
        按状态获取任务
        
        参数:
            status: 任务状态
            
        返回:
            符合条件的任务列表
        """
        with self._lock:
            return [task for task in self._tasks.values() if task.status == status]

    def get_tasks_by_type(self, task_type: str) -> List[Task]:
        """
        按类型获取任务
        
        参数:
            task_type: 任务类型
            
        返回:
            符合条件的任务列表
        """
        with self._lock:
            return [task for task in self._tasks.values() if task.task_type == task_type]

    def update_task_progress(self, task_id: str, 
                             current: int = None,
                             total: int = None,
                             message: str = None):
        """
        更新任务进度
        
        参数:
            task_id: 任务ID
            current: 当前进度
            total: 总进度
            message: 进度消息
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return
            
            # 更新进度
            if current is not None:
                task.progress.current = current
            if total is not None:
                task.progress.total = total
            
            # 计算百分比
            if task.progress.total > 0:
                task.progress.percentage = (task.progress.current / task.progress.total) * 100
            
            # 更新消息
            if message is not None:
                task.progress.message = message
            
            # 计算已用时间
            if task.progress.start_time:
                task.progress.elapsed_seconds = (datetime.now() - task.progress.start_time).total_seconds()
            
            # 计算预计剩余时间
            if task.progress.percentage > 0 and task.progress.elapsed_seconds > 0:
                total_estimated = task.progress.elapsed_seconds / (task.progress.percentage / 100)
                task.progress.estimated_remaining = total_estimated - task.progress.elapsed_seconds
            
            task.updated_at = datetime.now()
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发进度更新回调
            self._trigger_callbacks('progress_update', task)

    def cancel_task(self, task_id: str) -> bool:
        """
        取消任务
        
        参数:
            task_id: 任务ID
            
        返回:
            是否成功取消
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return False
            
            # 检查任务状态
            if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
                return False
            
            # 从队列移除
            if task_id in self._queue:
                self._queue.remove(task_id)
            
            # 取消运行中的任务
            if task_id in self._running_tasks:
                future = self._running_tasks[task_id]
                future.cancel()
                del self._running_tasks[task_id]
            
            # 更新状态
            task.status = TaskStatus.CANCELLED
            task.updated_at = datetime.now()
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发回调
            self._trigger_callbacks('status_change', task)
            self._trigger_callbacks('cancelled', task)
            
            return True

    def pause_task(self, task_id: str) -> bool:
        """
        暂停任务
        
        参数:
            task_id: 任务ID
            
        返回:
            是否成功暂停
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return False
            
            if task.status != TaskStatus.RUNNING:
                return False
            
            task.status = TaskStatus.PAUSED
            task.updated_at = datetime.now()
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发回调
            self._trigger_callbacks('status_change', task)
            
            return True

    def resume_task(self, task_id: str) -> bool:
        """
        恢复暂停的任务
        
        参数:
            task_id: 任务ID
            
        返回:
            是否成功恢复
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return False
            
            if task.status != TaskStatus.PAUSED:
                return False
            
            # 重新加入队列
            task.status = TaskStatus.QUEUED
            self._insert_into_queue(task_id, task.priority)
            task.updated_at = datetime.now()
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发回调
            self._trigger_callbacks('status_change', task)
            
            return True

    def retry_task(self, task_id: str) -> bool:
        """
        重试失败的任务
        
        参数:
            task_id: 任务ID
            
        返回:
            是否成功重试
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return False
            
            if task.status != TaskStatus.FAILED:
                return False
            
            # 重置任务状态
            task.status = TaskStatus.QUEUED
            task.progress = TaskProgress()
            task.error_message = ''
            task.result = {}
            self._insert_into_queue(task_id, task.priority)
            task.updated_at = datetime.now()
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发回调
            self._trigger_callbacks('status_change', task)
            
            return True

    def remove_task(self, task_id: str) -> bool:
        """
        移除任务
        
        参数:
            task_id: 任务ID
            
        返回:
            是否成功移除
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return False
            
            # 取消任务（如果正在运行）
            if task.status == TaskStatus.RUNNING:
                self.cancel_task(task_id)
            
            # 从队列移除
            if task_id in self._queue:
                self._queue.remove(task_id)
            
            # 从存储移除
            del self._tasks[task_id]
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            return True

    def clear_completed(self) -> int:
        """
        清除已完成的任务
        
        返回:
            清除的任务数量
        """
        with self._lock:
            completed_ids = [
                task_id for task_id, task in self._tasks.items()
                if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
            ]
            
            for task_id in completed_ids:
                del self._tasks[task_id]
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            return len(completed_ids)

    def start(self):
        """
        启动任务队列处理
        """
        if self._is_running:
            return
        
        self._is_running = True
        self._executor = ThreadPoolExecutor(max_workers=self.max_workers)
        
        # 启动监控线程
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop(self):
        """
        停止任务队列处理
        """
        self._is_running = False
        
        # 关闭执行器
        if self._executor:
            self._executor.shutdown(wait=False)
            self._executor = None

    def _monitor_loop(self):
        """
        监控循环
        检查队列并提交任务执行
        """
        while self._is_running:
            try:
                self._process_queue()
            except Exception as e:
                # 记录错误但继续运行
                pass
            
            # 等待一段时间再检查
            time.sleep(0.5)

    def _process_queue(self):
        """
        处理队列中的任务
        """
        with self._lock:
            # 检查是否有可用的工作线程
            if len(self._running_tasks) >= self.max_workers:
                return
            
            # 检查队列是否为空
            if not self._queue:
                return
            
            # 获取下一个任务
            task_id = self._queue.pop(0)
            task = self._tasks.get(task_id)
            
            if not task:
                return
            
            # 检查依赖
            if not self._check_dependencies(task):
                # 依赖未完成，重新加入队列末尾
                self._queue.append(task_id)
                return
            
            # 更新任务状态
            task.status = TaskStatus.RUNNING
            task.progress.start_time = datetime.now()
            task.updated_at = datetime.now()
            
            # 提交任务执行
            future = self._executor.submit(self._execute_task, task)
            self._running_tasks[task_id] = future
            
            # 添加完成回调
            future.add_done_callback(lambda f, tid=task_id: self._on_task_complete(tid, f))
            
            # 保存队列
            if self.auto_save:
                self._save_queue()
            
            # 触发回调
            self._trigger_callbacks('status_change', task)

    def _check_dependencies(self, task: Task) -> bool:
        """
        检查任务依赖是否完成
        
        参数:
            task: 任务对象
            
        返回:
            所有依赖是否已完成
        """
        for dep_id in task.dependencies:
            dep_task = self._tasks.get(dep_id)
            if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                return False
        return True

    def _execute_task(self, task: Task) -> Dict[str, Any]:
        """
        执行任务
        
        参数:
            task: 任务对象
            
        返回:
            执行结果
        """
        # 这里只是一个框架，实际的任务执行逻辑
        # 应该根据任务类型调用相应的处理器
        
        # 更新初始进度
        self.update_task_progress(
            task.task_id,
            current=0,
            total=100,
            message=f"开始执行任务: {task.name}"
        )
        
        try:
            # 模拟任务执行（实际应该调用相应的处理器）
            result = self._run_task_logic(task)
            
            # 更新进度
            self.update_task_progress(
                task.task_id,
                current=100,
                total=100,
                message=f"任务完成: {task.name}"
            )
            
            return result
            
        except Exception as e:
            raise

    def _run_task_logic(self, task: Task) -> Dict[str, Any]:
        """
        运行任务逻辑
        
        参数:
            task: 任务对象
            
        返回:
            执行结果
        """
        # 这是一个占位方法，实际实现应该根据任务类型
        # 调用相应的视频编辑处理器
        
        # 模拟进度更新
        for i in range(1, 101, 10):
            time.sleep(0.1)
            self.update_task_progress(
                task.task_id,
                current=i,
                total=100,
                message=f"处理中... {i}%"
            )
        
        return {
            'success': True,
            'task_type': task.task_type,
            'parameters': task.parameters
        }

    def _on_task_complete(self, task_id: str, future: Future):
        """
        任务完成回调
        
        参数:
            task_id: 任务ID
            future: Future对象
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return
            
            # 从运行中移除
            if task_id in self._running_tasks:
                del self._running_tasks[task_id]
            
            try:
                # 获取结果
                result = future.result()
                
                # 更新任务状态
                task.status = TaskStatus.COMPLETED
                task.result = result
                task.progress.end_time = datetime.now()
                task.updated_at = datetime.now()
                
                # 触发回调
                self._trigger_callbacks('status_change', task)
                self._trigger_callbacks('completed', task)
                
            except Exception as e:
                # 任务失败
                task.status = TaskStatus.FAILED
                task.error_message = str(e)
                task.progress.end_time = datetime.now()
                task.updated_at = datetime.now()
                
                # 触发回调
                self._trigger_callbacks('status_change', task)
                self._trigger_callbacks('failed', task, str(e))
            
            # 保存队列
            if self.auto_save:
                self._save_queue()

    def add_callback(self, event: str, callback: Callable):
        """
        添加事件回调
        
        参数:
            event: 事件类型：'status_change', 'progress_update', 'completed', 'failed', 'cancelled'
            callback: 回调函数
        """
        if event in self._task_callbacks:
            self._task_callbacks[event].append(callback)

    def remove_callback(self, event: str, callback: Callable):
        """
        移除事件回调
        
        参数:
            event: 事件类型
            callback: 回调函数
        """
        if event in self._task_callbacks and callback in self._task_callbacks[event]:
            self._task_callbacks[event].remove(callback)

    def _trigger_callbacks(self, event: str, task: Task, *args):
        """
        触发事件回调
        
        参数:
            event: 事件类型
            task: 任务对象
            *args: 额外参数
        """
        callbacks = self._task_callbacks.get(event, [])
        for callback in callbacks:
            try:
                callback(task, *args)
            except:
                # 忽略回调中的错误
                pass

    def _save_queue(self):
        """
        保存队列状态到文件
        """
        try:
            # 确保目录存在
            save_dir = os.path.dirname(self.save_path)
            if save_dir and not os.path.exists(save_dir):
                os.makedirs(save_dir, exist_ok=True)
            
            # 转换为可序列化的格式
            data = {
                'tasks': [task.to_dict() for task in self._tasks.values()],
                'queue': self._queue,
                'saved_at': datetime.now().isoformat()
            }
            
            # 写入文件
            with open(self.save_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            # 保存失败，静默处理
            pass

    def _load_queue(self):
        """
        从文件加载队列状态
        """
        if not os.path.exists(self.save_path):
            return
        
        try:
            with open(self.save_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 加载任务
            tasks_data = data.get('tasks', [])
            for task_data in tasks_data:
                task = Task.from_dict(task_data)
                self._tasks[task.task_id] = task
            
            # 加载队列
            self._queue = data.get('queue', [])
            
            # 重置运行中任务的状态
            for task_id, task in self._tasks.items():
                if task.status == TaskStatus.RUNNING:
                    task.status = TaskStatus.QUEUED
            
        except Exception as e:
            # 加载失败，静默处理
            pass

    def get_queue_stats(self) -> Dict[str, Any]:
        """
        获取队列统计信息
        
        返回:
            统计信息字典
        """
        with self._lock:
            stats = {
                'total_tasks': len(self._tasks),
                'queued': len([t for t in self._tasks.values() if t.status == TaskStatus.QUEUED]),
                'running': len([t for t in self._tasks.values() if t.status == TaskStatus.RUNNING]),
                'paused': len([t for t in self._tasks.values() if t.status == TaskStatus.PAUSED]),
                'completed': len([t for t in self._tasks.values() if t.status == TaskStatus.COMPLETED]),
                'failed': len([t for t in self._tasks.values() if t.status == TaskStatus.FAILED]),
                'cancelled': len([t for t in self._tasks.values() if t.status == TaskStatus.CANCELLED]),
                'max_workers': self.max_workers,
                'is_running': self._is_running
            }
            
            return stats
