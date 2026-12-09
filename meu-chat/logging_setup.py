"""Configuração centralizada e segura de logs da aplicação."""

import logging
import re
import sys

_SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|token|authorization|bearer|secret|password)\s*[:=]\s*[^\s,;\"']+"
)


class _SensitiveDataFilter(logging.Filter):
    """Mascara eventuais padrões de credenciais ou segredos nas mensagens de log."""

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        sanitized = _SECRET_PATTERN.sub(r"\1=[REDACTED]", msg)
        if sanitized != msg:
            record.msg = sanitized
            record.args = ()
        return True


def normalize_log_level(raw_level: str | None) -> int:
    """Converte nome de nível de log para constante do módulo logging (padrão: INFO)."""
    candidate = (raw_level or "INFO").strip().upper()
    valid_levels = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    return valid_levels.get(candidate, logging.INFO)


def setup_logging(raw_level: str | None = "INFO") -> logging.Logger:
    """Configura o logger principal enviando para stderr sem duplicar handlers."""
    logger = logging.getLogger("trendsai_fluxo_llm")
    level = normalize_log_level(raw_level)
    logger.setLevel(level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        handler.addFilter(_SensitiveDataFilter())
        logger.addHandler(handler)

    for handler in logger.handlers:
        handler.setLevel(level)

    return logger