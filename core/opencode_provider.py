"""OpenCode CLI provayderi (`opencode run --format json`).

Tekshirilgan xatti-harakat (opencode v2.5.0):
- `opencode run --format json -m <model> "<prompt>"` har qatorida JSON chiqaradi:
  `step_start`, `text` (part.text — javob), `step_finish`.
- Noma'lum model ham exit 0 bilan `Error: Model unavailable: ...` matnini beradi.
  Shuning uchun faqat exit code'ga ishonib bo'lmaydi — matn ham tekshiriladi.
- Streaming bayrog'i yo'q: javob bitta `text` hodisasida keladi.
- `--file <path>` bilan rasm yuborish ishlaydi (vision model bilan sinalgan).

Xavfsizlik: `shell=True` ishlatilmaydi, argumentlar ro'yxati bilan uzatiladi.
Ish papkasi — bo'sh `data/workspace`, shunda model loyiha fayllariga tegmaydi.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

from core.config import DATA_DIR
from core.model_manager import ModelManager
from core.provider_interface import (
    Message,
    ModelCapabilities,
    ProviderError,
    ProviderInterface,
)

WORKSPACE_DIR = DATA_DIR / "workspace"


class CommandResult:
    """`subprocess.run` natijasining test qilish uchun yengil ko'rinishi."""

    def __init__(self, returncode: int, stdout: str, stderr: str) -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


Runner = Callable[[Sequence[str], Path, float], CommandResult]


def _default_runner(args: Sequence[str], cwd: Path, timeout: float) -> CommandResult:
    result = subprocess.run(
        list(args),
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    return CommandResult(result.returncode, result.stdout, result.stderr)


class OpenCodeProvider(ProviderInterface):
    name = "opencode"

    def __init__(
        self,
        runner: Runner | None = None,
        model_manager: ModelManager | None = None,
        executable: str = "opencode",
    ) -> None:
        self._runner = runner or _default_runner
        self._executable = executable
        self._models = model_manager or ModelManager()

    # --- Holat ----------------------------------------------------------
    def is_available(self) -> bool:
        return shutil.which(self._executable) is not None

    def list_models(self) -> list[str]:
        return self._models.available_models()

    def capabilities(self, model: str) -> ModelCapabilities:
        return self._models.capabilities(model)

    # --- So'rov ---------------------------------------------------------
    def build_command(
        self, model: str, prompt: str, attachments: Sequence[Path] = ()
    ) -> list[str]:
        args = [
            self._executable,
            "run",
            "--format",
            "json",
            "--model",
            model,
        ]
        for attachment in attachments:
            args.extend(["--file", str(attachment)])
        args.append(prompt)
        return args

    def complete(
        self,
        messages: list[Message],
        model: str,
        timeout: float = 120.0,
        attachments: Sequence[Path] = (),
    ) -> str:
        if not messages:
            raise ProviderError("Bo'sh so'rov yuborilmaydi.")

        prompt = self._to_prompt(messages)
        args = self.build_command(model, prompt, attachments)
        WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

        try:
            result = self._runner(args, WORKSPACE_DIR, timeout)
        except subprocess.TimeoutExpired as exc:
            raise ProviderError(
                f"AI javobi {int(timeout)} soniyada kelmadi (timeout).",
                f"Model: {model}. Qayta urinib ko'ring yoki boshqa model tanlang.",
            ) from exc
        except FileNotFoundError as exc:
            raise ProviderError(
                "`opencode` CLI topilmadi.",
                "Tekshirish: which opencode. O'rnatish hujjati: docs/CURRENT_STATE.md.",
            ) from exc
        except OSError as exc:
            raise ProviderError("AI jarayonini ishga tushirishda xato.", str(exc)) from exc

        return self._parse_result(result, model)

    def _to_prompt(self, messages: list[Message]) -> str:
        """Suhbat tarixini bitta matnli promptga aylantiradi."""
        lines = [
            "Siz Linux AI Assistant — Kali Linux (XFCE, X11) uchun ish stoli yordamchisiz.",
            "Javobni foydalanuvchi tilida, qisqa va amaliy bering.",
            "Xavfli buyruq (sudo, o'chirish, o'rnatish) taklif qilsangiz, avval ogohlantiring.",
            "",
            "Suhbat:",
        ]
        for message in messages:
            label = {"user": "Foydalanuvchi", "assistant": "Assistant", "system": "Tizim"}[
                message.role
            ]
            lines.append(f"{label}: {message.content}")
        lines.append("Assistant:")
        return "\n".join(lines)

    def _parse_result(self, result: CommandResult, model: str) -> str:
        texts: list[str] = []
        errors: list[str] = []

        for raw_line in result.stdout.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("Error:"):
                errors.append(line)
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                # JSON bo'lmagan chiqish (masalan, eski versiya) — zaxira sifatida olinadi.
                errors.append(line)
                continue
            if not isinstance(event, dict):
                continue
            part = event.get("part")
            if event.get("type") == "text" and isinstance(part, dict):
                text = part.get("text")
                if isinstance(text, str) and text.strip():
                    texts.append(text.strip())
            elif event.get("type") == "error":
                errors.append(str(event.get("error") or event))

        stderr = result.stderr.strip()
        if stderr and not texts:
            errors.append(stderr)

        if result.returncode != 0:
            detail = (errors[-1] if errors else stderr or "Noma'lum xato").strip()
            raise ProviderError(
                f"AI jarayoni xato bilan tugadi (kod {result.returncode}).",
                f"Model: {model}\n{detail}",
            )

        if errors and not texts:
            raise ProviderError(
                "AI model javob bermadi.",
                f"Model: {model}\n{errors[-1]}",
            )

        answer = "\n".join(texts).strip()
        if not answer:
            raise ProviderError(
                "AI bo'sh javob qaytardi.",
                f"Model: {model}. Boshqa model tanlab ko'ring.",
            )
        return answer
