# Opensource Alternatives Research

**Дата:** 11.08.2026  
**Источник:** opensourcealternatives.to  
**Цель:** Найти opensource-инструменты для интеграции с КЭМ 4.0 и jcode, особенно Buzz для коммуникации агентов

---

## 🔥 Buzz — Workspace для людей и AI-агентов

**GitHub:** https://github.com/block/buzz  
**Stars:** 26.2K ⭐ | 3.1K forks  
**Лицензия:** Apache 2.0  
**Компания:** Block, Inc. (Square)  

**Описание:** A workspace where humans and agents build together, on a relay you own.

### Архитектура
- **Nostr-based event log** — каждое сообщение, реакция, workflow step, git event = signed event
- **Rust-based relay** (`buzz-relay`) + Postgres (events + FTS) + Redis (pub/sub) + S3/MinIO (Blossom media)
- **Multi-community mode** — один relay может хостить несколько команд (tenant-scoped)
- **WebSocket + REST API** для клиентов и агентов

### Что умеет
✅ **Channels, threads, DMs, canvases, media, search, audit log**  
✅ **Mobile clients** (iOS + Android, Flutter)  
✅ **Desktop app** (Tauri + React)  
✅ **buzz-cli** (agent-first CLI, JSON in/out)  
✅ **ACP harness** для Goose, Codex, Claude Code  
🚧 **Workflow approval gates**  
🚧 **Git hosting backend** (NIP-34: patches, repo announcements, status)  
💭 **Huddle lifecycle events**

### Почему важен для КЭМ ГЛАГОЛЫ
1. **Agents as members, not bots** — агенты = полноправные участники с собственными ключами и audit trail
2. **One event log for all** — люди, агенты, workflows, git events в одном протоколе (Nostr)
3. **YAML workflows** с триггерами: message / reaction / schedule / webhook
4. **Agent shell tool** — агенты могут запускать bash-команды (как jcode swarm)
5. **Scoped permissions** — по identity (как КЭМ глаголы), не по permission flags

### Интеграция с КЭМ
- **КЭМ ГЛАГОЛЫ → Buzz workflows** — каждый глагол = Nostr event kind
- **buzz-cli + needle** — lightweight subagent для simple tasks (confidence <0.8 → escalate)
- **Workflow YAML → Verb Policy Matrix** — правила исполнения глаголов
- **Audit log → КЭМ trace** — объяснение + метаданные исполнения (⟨S, a, O, D, C, R, T, P⟩)

### Quick Start
```bash
git clone https://github.com/block/buzz.git && cd buzz
. ./bin/activate-hermit   # Hermit toolchain
just setup && just build
just dev   # relay ws://localhost:3000 + desktop app
```

### Клиенты
- Desktop: macOS (Apple Silicon / Intel), Linux (AppImage/deb), Windows (unsigned)
- Mobile: iOS, Android (Flutter)
- CLI: `buzz-cli` (JSON in/out для LLM tool calls)

### Deploying
- **Railway** — one-click deploy (см. Block engineering blog)
- **Docker Compose** — production bundle в `deploy/compose/` (Postgres, Redis, MinIO, Caddy/TLS)
- **VPS single-node** — работает из коробки

### Агентский интерфейс
- `buzz-acp` — ACP harness (Agent Communication Protocol)
- `buzz-agent` — ACP agent (см. VISION_AGENT.md)
- `buzz-dev-mcp` — shell + file-edit tools
- `buzz-workflow` — YAML automation
- `buzz-persona` — agent persona packs
- `git-sign-nostr` / `git-credential-nostr` — nostr-signed git commits

---

## 📊 Другие релевантные инструменты

### Hermes Agent
**Stars:** 227.9K ⭐  
**Описание:** Self-hosted AI agent with persistent memory, multi-channel chat, and model choice across OpenAI, OpenRouter, and custom endpoints  
**Теги:** AI Agents, LLM, Self Hosted  
**Связь с КЭМ:** Persistent memory = RAG + LoRA (SOUL.md архитектура), multi-channel = ГЛАГОЛЫ координация

### n8n
**Stars:** 199.6K ⭐  
**Описание:** Self-hosted workflow automation with 400+ node connectors  
**Теги:** Workflow Automation, Self Hosted, Low-code  
**Связь с КЭМ:** ГЛАГОЛЫ можно мапить на n8n nodes, 400+ коннекторов = расширение каталога глаголов

### ECC (Reusable Workflows for Coding Agents)
**Stars:** 239K ⭐  
**Описание:** Run reusable workflows across coding agents  
**Связь с КЭМ:** Прямое попадание — workflow = ГЛАГОЛЫ, coding agents = jcode swarm

### superpowers
**Stars:** 269.7K ⭐  
**Описание:** Skill-based workflows for coding agents  
**Связь с КЭМ:** Skill-based = ГЛАГОЛЫ, workflows = лупы и swarm-координация

### OpenCode
**Stars:** 194.3K ⭐  
**Описание:** Open-source AI coding agent  
**Теги:** AI Coding Assistant, LLM, Self Hosted  
**Связь с КЭМ:** Альтернатива jcode для swarm-архитектуры?

### Open WebUI
**Stars:** 148.1K ⭐  
**Описание:** Chat interface for Ollama and any OpenAI API, with RAG support  
**Связь с КЭМ:** RAG support = КЭМ 4.0 RAG-слой, UI для needle subagents

---

## 🎯 Приоритеты интеграции

1. **Buzz** — главный кандидат для swarm-коммуникации (заменит/дополнит jcode swarm dm/broadcast)
2. **ECC + superpowers** — изучить для улучшения архитектуры ГЛАГОЛОВ
3. **n8n** — для расширения каталога глаголов через 400+ коннекторов
4. **Open WebUI** — UI для needle (легковесный subagent для простых задач)
5. **Hermes Agent** — сравнить с jcode по persistent memory и multi-channel

---

## 📝 Next Steps

- [ ] Найти GitHub Buzz и прочитать README
- [ ] Проверить ECC и superpowers — есть ли пересечение с КЭМ ГЛАГОЛЫ?
- [ ] Установить needle (см. `NEEDLE_INTEGRATION.md`)
- [ ] Создать mapping: ГЛАГОЛЫ → n8n nodes
- [ ] Проверить Open WebUI для needle UI
