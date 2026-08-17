import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
log_dir = Path("logs")
BASE_DIR = Path(__file__).parent
log_dir = BASE_DIR / "logs"
log_dir.mkdir(exist_ok= True)
logger = logging.getLogger("mcp")
logger.setLevel(logging.INFO)
logger.propagate = False

handler = TimedRotatingFileHandler(
    filename=str(log_dir / "mcp.log"),
    when = "H",
    interval = 24,
    backupCount=24,
    encoding = "utf-8",
)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(handler)

logger.info("Logger initialized")


