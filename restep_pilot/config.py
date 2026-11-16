"""Cấu hình chung. Mọi đường dẫn có thể ghi đè bằng biến môi trường."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # research_reasoning/


def _load_dotenv(path: Path) -> None:
    """Đọc .env đơn giản (KEY=VALUE). Không ghi đè biến đã có trong môi trường; bỏ qua giá trị rỗng."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if v and k not in os.environ:
            os.environ[k] = v


_load_dotenv(ROOT / ".env")
PAPER = Path(os.getenv("SWEREF_PAPER", ROOT / "data" / "SWE-Refactor_paper"))
BENCH_JSON = PAPER / "pure_refactoring_data.json"
RESULTS_DIR = PAPER / "experimental result"
PROMPT_DIR = PAPER / "code" / "data" / "prompts"
RM_BIN = PAPER / "code" / "data" / "tools" / "RefactoringMiner-3.0.10" / "bin" / "RefactoringMiner"

WORK = Path(os.getenv("RESTEP_WORK", ROOT / "restep_work"))
REPOS_DIR = Path(os.getenv("RESTEP_REPOS", WORK / "repos"))
CACHE_DIR = WORK / "llm_cache"
RUNS_DIR = WORK / "runs"

# JDK theo trường compileJDK của benchmark. RefactoringMiner cần JDK >= 17.
JAVA_HOMES = {
    "1.8": os.getenv("JAVA8_HOME", "/usr/lib/jvm/java-8-openjdk-amd64"),
    "8": os.getenv("JAVA8_HOME", "/usr/lib/jvm/java-8-openjdk-amd64"),
    "11": os.getenv("JAVA11_HOME", "/usr/lib/jvm/java-11-openjdk-amd64"),
    "17": os.getenv("JAVA17_HOME", "/usr/lib/jvm/java-17-openjdk-amd64"),
    "21": os.getenv("JAVA21_HOME", "/usr/lib/jvm/java-21-openjdk-amd64"),
}

# Đường dẫn trong .env có thể là của máy khác (vd macOS). Nếu không tồn tại thì dùng JDK Linux do
# restep_work/setup_linux.sh tải về (restep_work/jdks/linux/<8|11|17|21>).
_LINUX_JDKS = WORK / "jdks" / "linux"
for _k, _v in list(JAVA_HOMES.items()):
    _alt = _LINUX_JDKS / ("8" if _k in ("1.8", "8") else _k)
    if not Path(_v).exists() and (_alt / "bin" / "java").exists():
        JAVA_HOMES[_k] = str(_alt)
RM_JAVA_HOME = JAVA_HOMES["21"]

# Maven do setup_linux.sh tải về: đưa lên PATH nếu máy chưa có mvn.
_MVN_BIN = WORK / "tools" / "maven" / "bin"
if (_MVN_BIN / "mvn").exists() and str(_MVN_BIN) not in os.environ.get("PATH", ""):
    os.environ["PATH"] = f"{_MVN_BIN}:" + os.environ.get("PATH", "")

# Số working tree song song cho mỗi project (git worktree). Build trong cùng project chạy song song được.
SLOTS_PER_PROJECT = int(os.getenv("RESTEP_SLOTS", "4"))

BUILD_TIMEOUT_S = int(os.getenv("RESTEP_BUILD_TIMEOUT", "3600"))
RM_TIMEOUT_S = int(os.getenv("RESTEP_RM_TIMEOUT", "300"))

# Model mặc định: đúng snapshot paper gốc dùng.
DEFAULT_MODEL = os.getenv("RESTEP_MODEL", "gpt-4o-mini-2024-07-18")
# openrouter | mock (mock = trả lời giả, chạy thử pipeline không tốn tiền).
DEFAULT_BACKEND = os.getenv("RESTEP_BACKEND", "openrouter")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")


def openrouter_model(model: str) -> str:
    """Tên model gửi lên OpenRouter. OPENROUTER_MODEL ghi đè; tên không có tiền tố hãng thì thêm 'openai/'.
    Tên trong cache/báo cáo vẫn giữ nguyên (vd gpt-4o-mini-2024-07-18) để so được với các lượt chạy cũ."""
    return os.getenv("OPENROUTER_MODEL") or (model if "/" in model else f"openai/{model}")
# USD / 1M token (input, output). Cập nhật nếu bảng giá đổi.
PRICES = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o-mini-2024-07-18": (0.15, 0.60),
}

REPO_URLS = {
    "checkstyle": "https://github.com/checkstyle/checkstyle.git",
    "commons-lang": "https://github.com/apache/commons-lang.git",
    "commons-io": "https://github.com/apache/commons-io.git",
    "hibernate-orm": "https://github.com/hibernate/hibernate-orm.git",
    "hibernate-search": "https://github.com/hibernate/hibernate-search.git",
    "javaparser": "https://github.com/javaparser/javaparser.git",
    "junit4": "https://github.com/junit-team/junit4.git",
    "junit5": "https://github.com/junit-team/junit5.git",
    "mockito": "https://github.com/mockito/mockito.git",
    "pmd": "https://github.com/pmd/pmd.git",
    "gson": "https://github.com/google/gson.git",
    "guava": "https://github.com/google/guava.git",
    "hertzbeat": "https://github.com/apache/hertzbeat.git",
    "jadx": "https://github.com/skylot/jadx.git",
    "shardingsphere-elasticjob": "https://github.com/apache/shardingsphere-elasticjob.git",
    "shenyu": "https://github.com/apache/shenyu.git",
    "shiro": "https://github.com/apache/shiro.git",
    "zxing": "https://github.com/zxing/zxing.git",
}

MOVE_TYPES = ("Move Method", "Move And Rename Method")
ALL_TYPES = ("Extract Method", "Move Method", "Extract And Move Method",
             "Inline Method", "Move And Rename Method", "Move And Inline Method")
