import logging
import sys

def setup_logger():
    """初始化全局日志配置"""
    logger = logging.getLogger("med_rag_api")
    logger.setLevel(logging.INFO)

    # 避免重复绑定 handler
    if not logger.handlers:
        # 控制台输出 handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # 格式化输出：时间 - 级别 - 文件名:行号 - 消息
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(filename)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger

# 暴露出单例 logger 供全局使用
logger = setup_logger()