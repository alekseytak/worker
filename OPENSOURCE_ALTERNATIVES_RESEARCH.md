# Opensource Alternatives Research

**Дата:** 11.08.2026  
**Источник:** opensourcealternatives.to  
**Цель:** Найти opensource-инструменты для интеграции с КЭМ 4.0 и jcode, особенно Buzz для коммуникации агентов

---

## 🔥 Buzz — Team Chat для людей и AI-агентов

**GitHub:** 24.3K ⭐ | 2.8K forks  
**Описание:** Self-hosted team chat where people and AI agents work together  
**Теги:** Chat, Self Hosted, Workflow Automation  

**Почему важен для КЭМ ГЛАГОЛЫ:**
- Первый в списке opensource-альтернатив на главной странице
- **AI-агенты + люди в одном чате** — точное попадание в swarm-архитектуру КЭМ
- Self-hosted — полный контроль над данными и интеграциями
- Workflow Automation — можно связать с ГЛАГОЛАМИ и лупами

**TODO:**
1. Найти GitHub-репозиторий Buzz (поиск по "buzz self-hosted team chat AI agents")
2. Изучить API для интеграции с jcode swarm
3. Проверить, можно ли использовать вместо swarm/dm в jcode
4. Посмотреть на архитектуру: webhook, WebSocket, MCP-совместимость?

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
