import json
import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.core.config import settings


def _parse_size(size_str: str) -> int:
    """将 '100 MB' 这类字符串解析为字节数"""
    match = re.match(r"(\d+)\s*(MB|KB|GB)", size_str.strip(), re.IGNORECASE)
    if not match:
        return 10 * 1024 * 1024  # 默认 10 MB
    value = int(match.group(1))
    unit = match.group(2).upper()
    multipliers = {"KB": 1024, "MB": 1024**2, "GB": 1024**3}
    return value * multipliers[unit]


def _parse_days(retention_str: str) -> int:
    """将 '30 days' 解析为天数，用作轮转保留文件数"""
    match = re.match(r"(\d+)\s*days?", retention_str.strip(), re.IGNORECASE)
    return int(match.group(1)) if match else 30


class JsonFormatter(logging.Formatter):
    """JSON 格式日志，便于接入 ELK / 日志平台"""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "line": record.lineno,
        }
        if record.exc_info and record.exc_info[0]:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging() -> None:
    """
    初始化日志系统

    流程：
    1. 确保日志目录存在
    2. 根据 settings.LOG_FORMAT 选择文本/JSON 格式
    3. 创建三个 handler：
       - 控制台：开发时终端查看
       - 全量日志文件：按大小轮转
       - 错误日志文件：只记录 ERROR 及以上，单独存放
    4. 所有 handler 挂到 "app" logger 上，propagate=False 避免重复
    """
    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)

    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # 格式选择
    if settings.LOG_FORMAT.lower() == "json":
        formatter = JsonFormatter()
    else:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
        )

    app_logger = logging.getLogger("app")
    app_logger.setLevel(level)
    app_logger.propagate = False

    # 幂等：避免多次调用时重复添加 handler
    if app_logger.handlers:
        return

    max_bytes = _parse_size(settings.LOG_ROTATION)
    backup_count = _parse_days(settings.LOG_RETENTION)

    # 控制台
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    app_logger.addHandler(console_handler)

    # 全量日志
    file_handler = RotatingFileHandler(
        log_dir / settings.LOG_FILE,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    app_logger.addHandler(file_handler)

    # 错误日志
    error_handler = RotatingFileHandler(
        log_dir / "error.log",
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    app_logger.addHandler(error_handler)

    app_logger.info("日志系统初始化完成 | level=%s format=%s dir=%s", settings.LOG_LEVEL, settings.LOG_FORMAT, log_dir)
