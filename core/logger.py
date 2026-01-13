"""
日志模块
提供统一的日志记录功能
"""
import logging
import sys
import os
from logging.handlers import RotatingFileHandler
from typing import Optional, Union
from datetime import datetime

class LoggerConfig:
    """日志配置类"""

    def __init__(self):
        self.default_level = logging.DEBUG
        self.default_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        self.default_datefmt = '%Y-%m-%d %H:%M:%S'
        self.log_dir = "logs"
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.backup_count = 5
        self.encoding = 'utf-8'

class LoggerFactory:
    """日志工厂类"""

    def __init__(self, config: Optional[LoggerConfig] = None):
        self.config = config or LoggerConfig()
        self._loggers = {}

    def get_logger(self,name: str = 'core',level: Union[int, str] = None,log_file: Optional[str] = None,console_output: bool = True) -> logging.Logger:
        """
        获取或创建日志记录器

        Args:
            name: 日志记录器名称
            level: 日志级别，如 logging.INFO, 'INFO' 等
            log_file: 日志文件路径，如果为None则不写入文件
            console_output: 是否输出到控制台

        Returns:
            logging.Logger: 配置好的日志记录器
        """
        # 如果已经存在，直接返回
        if name in self._loggers:
            return self._loggers[name]

        # 创建新的日志记录器
        logger = logging.getLogger(name)

        # 设置日志级别
        if level is None:
            level = self.config.default_level
        elif isinstance(level, str):
            level = getattr(logging, level.upper())

        logger.setLevel(level)

        # 避免重复添加handler
        if logger.handlers:
            self._loggers[name] = logger
            return logger

        # 创建formatter
        formatter = logging.Formatter(
            self.config.default_format,
            datefmt=self.config.default_datefmt
        )

        # 控制台handler
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # 文件handler
        if log_file:
            # 确保日志目录存在
            log_dir = os.path.dirname(log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir)

            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=self.config.max_file_size,
                backupCount=self.config.backup_count,
                encoding=self.config.encoding
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        self._loggers[name] = logger
        return logger

    def setup_default_loggers(self):
        """设置默认的日志记录器"""
        # 确保日志目录存在
        if not os.path.exists(self.config.log_dir):
            os.makedirs(self.config.log_dir)

        # 创建按日期命名的日志文件
        date_str = datetime.now().strftime('%Y-%m-%d')
        log_file = os.path.join(self.config.log_dir, f'app_{date_str}.log')

        # 设置核心日志记录器
        self.get_logger(
            name='core',
            level=self.config.default_level,
            log_file=log_file,
            console_output=True
        )

        # 设置API日志记录器
        self.get_logger(
            name='api',
            level=self.config.default_level,
            log_file=log_file,
            console_output=True
        )

        # 设置数据库日志记录器
        self.get_logger(
            name='database',
            level=logging.WARNING,
            log_file=log_file,
            console_output=False
        )


def setup_logger(name: str = 'core',level: Union[int, str] = logging.INFO,log_file: Optional[str] = None,console_output: bool = True) -> logging.Logger:
    """
    快速设置日志记录器（兼容性函数）

    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 日志文件路径
        console_output: 是否输出到控制台

    Returns:
        logging.Logger: 配置好的日志记录器
    """
    return _factory.get_logger(name, level, log_file, console_output)


def get_logger(name: str = 'core') -> logging.Logger:
    """
    快速获取日志记录器（简便函数）

    Args:
        name: 日志记录器名称

    Returns:
        logging.Logger: 日志记录器
    """
    return _factory.get_logger(name)


def init_logging(config: Optional[LoggerConfig] = None):
    """
    初始化日志系统

    Args:
        config: 日志配置
    """
    global _factory
    _factory = LoggerFactory(config)
    _factory.setup_default_loggers()

# 默认日志级别映射
LOG_LEVELS = {
    'DEBUG': logging.DEBUG,
    'INFO': logging.INFO,
    'WARNING': logging.WARNING,
    'ERROR': logging.ERROR,
    'CRITICAL': logging.CRITICAL,
}

def get_log_level(level_str: str) -> int:
    """
    获取日志级别

    Args:
        level_str: 日志级别字符串

    Returns:
        int: 日志级别常量
    """
    return LOG_LEVELS.get(level_str.upper(), logging.INFO)

# 实用装饰器
def log_function_call(logger_name: str = 'core'):
    """
    记录函数调用的装饰器

    Args:
        logger_name: 使用的日志记录器名称
    """

    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = get_logger(logger_name)
            logger.debug(f"调用函数: {func.__name__}, 参数: args={args}, kwargs={kwargs}")
            try:
                result = func(*args, **kwargs)
                logger.debug(f"函数 {func.__name__} 执行成功")
                return result
            except Exception as e:
                logger.error(f"函数 {func.__name__} 执行失败: {e}", exc_info=True)
                raise

        return wrapper

    return decorator


def log_execution_time(logger_name: str = 'core'):
    """
    记录函数执行时间的装饰器

    Args:
        logger_name: 使用的日志记录器名称
    """

    def decorator(func):
        def wrapper(*args, **kwargs):
            import time
            logger = get_logger(logger_name)
            start_time = time.time()

            try:
                result = func(*args, **kwargs)
                elapsed_time = time.time() - start_time
                logger.info(f"函数 {func.__name__} 执行时间: {elapsed_time:.3f}秒")
                return result
            except Exception as e:
                logger.error(f"函数 {func.__name__} 执行失败: {e}")
                raise

        return wrapper

    return decorator


# 初始化默认日志工厂
_factory = LoggerFactory()

# 设置默认日志记录器
try:
    _factory.setup_default_loggers()
except Exception as e:
    print(f"初始化日志系统失败: {e}")

# 导出常用函数和类
__all__ = [
    'setup_logger',
    'get_logger',
    'init_logging',
    'LoggerConfig',
    'LoggerFactory',
    'log_function_call',
    'log_execution_time',
    'get_log_level',
    'LOG_LEVELS',
]

# 默认日志记录器
default_logger = get_logger('core')