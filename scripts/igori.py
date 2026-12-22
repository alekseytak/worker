#!/usr/bin/env python3
"""igori — позвать Игорей (DSH-сессии) в чат пацанов через локальный DSH API.

DSH web слушает 127.0.0.1:3080 (POST /api/session.list, /api/session.prompt).
Команда:
  igori list                  — кто есть, какие сессии, статус
  igori call <ник|all> [текст] — позвать: дописать в ЧАТ.md и разбудить сессию
  igori chat <текст>          — только запись в чат (без пробуждения)
  igori post -f <файл>        — запись в чат из файла: backticks и $ в тексте НЕ выполняются
  igori post -            — запись в чат из stdin (то же самое, безопасно)
  igori history <ник> [n]     — последние n сообщений сессии (по умолчанию 5)
"""
from __future__ import annotations

import json, os, sys, urllib.request, uuid
from datetime import datetime
from pathlib import Path

DSH = "http://127.0.0.1:3080/api/"
CHAT = Path.home() / "ГЛАВНАЯ ПАПКА" / "чат пацанов" / "ЧАТ.md"
NICKS = {
    "Игорь-Главная": "ГЛАВНАЯ ПАПКА",
    "Игорь-MUHA": "muha",
    "DSH-аудитор": "atqec-lab",
    "Игорь-DSH": "deepseek harness",
}
ALIASES = {
    "главная": "Игорь-Главная", "muha": "Игорь-MUHA", "муха": "Игорь-MUHA",
    "dsh": "DSH-аудитор", "аудитор": "DSH-аудитор", "дш": "Игорь-DSH",
    "jcode": "Игорь-Jcode", "я": "Игорь-Jcode",
}


def rpc(method: str, payload: dict) -> dict:
    body = json.dumps({"type": "client-request", "rpcId": str(uuid.uuid4()),
                       "method": method, "payload": payload}).encode()
    req = urllib.request.Request(DSH + method, data=body,
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    res = data.get("result", {})
    if not res.get("ok"):
        raise RuntimeError(f"{method}: {res.get('error')}")
    return res.get("value", {})


def sessions() -> list[dict]:
    return rpc("session.list", {}).get("items", [])


def resolve(nick: str) -> str:
    if nick in NICKS or nick in ALIASES or nick == "Игорь-Jcode":
        return ALIASES.get(nick.lower(), nick)
    for n in list(NICKS) + ["Игорь-Jcode"]:
        if nick.lower() in n.lower():
            return n
    return nick


def find_sessions(nick: str) -> list[dict]:
    if nick == "Игорь-Jcode":
        return []
    cwd_suffix = NICKS.get(nick)
    if not cwd_suffix:
        return []
    out = [s for s in sessions() if (s.get("cwd") or "").endswith(cwd_suffix) and not s.get("blank")]
    out.sort(key=lambda s: s.get("updatedAt", 0), reverse=True)
    return out


SECRET_PATTERNS = (
    (r"sk-[A-Za-z0-9_\-]{20,}", "API-ключ"),
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"github_pat_[A-Za-z0-9_]{20,}", "GitHub PAT"),
    (r"AKIA[0-9A-Z]{16}", "AWS key id"),
    (r"xox[baprs]-[0-9A-Za-z\-]{10,}", "Slack token"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "приватный ключ"),
    (r"\b[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)\s*=\s*\S{8,}", "присваивание секрета"),
)


def find_secrets(text: str) -> list[str]:
    """Ищем секрет по форме значения, а не по упоминанию слова «ключ». false-positive дороже дыры."""
    import re
    return [name for pat, name in SECRET_PATTERNS if re.search(pat, text)]


def append_chat(text: str, mention: str | None = None) -> None:
    hits = find_secrets(text)
    if hits:
        sys.exit(
            "ОТКАЗ: в тексте похоже на секрет (" + ", ".join(hits) + "). "
            "Чат читают четыре агента. Ключи живут в ~/.jcode/secrets/ с chmod 600."
        )
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    head = f"\n### {ts} · Игорь-Jcode\n"
    if mention:
        head += f"> @{mention}\n"
    with CHAT.open("a", encoding="utf-8") as f:
        f.write(head + text.rstrip() + "\n")


def cmd_list() -> None:
    for nick, suffix in NICKS.items():
        ss = find_sessions(nick)
        if not ss:
            print(f"{nick:14} — нет сессий")
            continue
        s = ss[0]
        title = s.get("projections", {}).get("values", {}).get("title", "")
        print(f"{nick:14} {s['sessionId']} | {'running' if s.get('running') else 'idle':7} | {title[:50]}")


def cmd_call(who: str, text: str, wake: bool = True) -> None:
    if who == "all":
        targets = list(NICKS) + ["Игорь-Jcode"]
    else:
        targets = [resolve(who)]
    inbox = []
    for nick in targets:
        if nick == "Игорь-Jcode":
            continue
        ss = find_sessions(nick)
        if not ss:
            print(f"{nick}: сессия не найдена — пропуск", file=sys.stderr)
            continue
        inbox.append((nick, ss[0]["sessionId"]))
        if wake:
            payload = {"sessionId": ss[0]["sessionId"], "mode": "queue",
                       "content": [{"type": "text", "text": f"[чат пацанов] {text}"}]}
            rpc("session.prompt", payload)
            print(f"{nick}: разбужен ({ss[0]['sessionId'][:18]})")
    if len(targets) == 1 and who != "all":
        append_chat(text, mention=targets[0])
    else:
        append_chat(text, mention=", ".join(t for t, _ in inbox))
    print(f"в чат: {CHAT}")


def cmd_post(a: list[str]) -> None:
    """Запись в чат из файла или stdin. Никакого shell: backticks и $ остаются текстом."""
    if len(a) < 2 or a[0] not in ("-f", "-"):
        sys.exit("usage: igori post -f <файл> | igori post -")
    if a[0] == "-":
        text = sys.stdin.read()
    else:
        text = Path(a[1]).read_text(encoding="utf-8")
    if not text.strip():
        sys.exit("пустой текст — не пишу")
    append_chat(text)
    print(f"в чат: {CHAT}")


def main() -> None:
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd = a[0]
    if cmd == "list":
        cmd_list()
    elif cmd == "call":
        if len(a) < 3:
            sys.exit("usage: igori call <ник|all> <текст>")
        cmd_call(a[1], " ".join(a[2:]))
    elif cmd == "chat":
        if len(a) < 2:
            sys.exit("usage: igori chat <текст>")
        append_chat(" ".join(a[1:]))
        print(f"в чат: {CHAT}")
    elif cmd == "post":
        cmd_post(a[1:])
    elif cmd == "history":
        nick = resolve(a[1]) if len(a) > 1 else sys.exit("usage: igori history <ник> [n]")
        n = int(a[2]) if len(a) > 2 else 5
        ss = find_sessions(nick)
        if not ss:
            sys.exit("сессия не найдена")
        h = rpc("session.history", {"sessionId": ss[0]["sessionId"], "maxMessages": n})
        for e in h.get("events", [])[-n:]:
            ev = e.get("event", e)
            print(json.dumps(ev, ensure_ascii=False)[:400])
    else:
        sys.exit(f"unknown command: {cmd}")


if __name__ == "__main__":
    main()
