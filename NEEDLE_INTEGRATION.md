# needle Integration Plan для jcode Subagents

## Концепт: Легковесные субагенты на needle

**Проблема:**  
Запуск полноценного Claude/GPT субагента для простых задач (парсинг, structured extraction, простые tool calls) избыточен по ресурсам и времени.

**Решение:**  
Использовать `cactus-needle` — локальную модель ~28 МБ с:
- Grammar-constrained decoding (всегда валидный JSON)
- Confidence score (auto-escalation к полноценному агенту при низкой уверенности)
- LoRA fine-tuning под конкретные task schemas

---

## Use Cases для needle-субагентов

### 1. Structured Extraction (парсинг логов, выставок, email)
```python
from pydantic import BaseModel
import needle

class LogEntry(BaseModel):
    timestamp: str
    level: str
    message: str
    error_code: int | None

log = needle.extract(raw_log_line, LogEntry)
if log.level == "ERROR":
    escalate_to_main_agent(log)
```

### 2. Simple Tool Calling (файловые операции, git commands)
```python
@needle.tool
def git_status() -> dict:
    """Get current git status"""
    result = subprocess.run(["git", "status", "--short"], capture_output=True, text=True)
    return {"output": result.stdout, "changed_files": result.stdout.count('\n')}

@needle.tool
def list_files(path: str = ".") -> list[str]:
    """List files in directory"""
    return os.listdir(path)

agent = needle.Needle(tools=[git_status, list_files])
result = agent.run("show me git status and list files in src/")
```

### 3. Confidence-Based Escalation
```python
def handle_request(user_text: str):
    result = needle_agent.complete(user_text)
    
    if result.get("confidence", 0) < 0.8:
        # Low confidence → escalate to main Claude agent
        return main_agent.handle(user_text)
    
    calls = result.get("function_calls") or []
    if calls:
        return execute_tool_call(calls[0])
    
    return result.get("response")
```

---

## Интеграция с jcode

### Архитектура
```
┌─────────────────────────────────────────┐
│   Main Agent (Claude Opus 5)           │
│   - Сложные задачи                      │
│   - Контекстное рассуждение             │
│   - Ethical reasoning (КЭМ 4.0)         │
└──────────────┬──────────────────────────┘
               │
               │ spawns (для простых задач)
               ↓
┌─────────────────────────────────────────┐
│   needle Subagent (28 МБ local)         │
│   - Парсинг & extraction                │
│   - Простые tool calls                  │
│   - Confidence < 0.8 → escalate up      │
└─────────────────────────────────────────┘
```

### Пример workflow: Обработка batch логов
```python
# Main agent получает задачу: "Parse 500 log files and find errors"
# Вместо обработки каждого файла самостоятельно:

for log_file in log_files:
    # Spawn needle subagent for each file
    result = needle_agent.extract(log_file, LogEntry)
    
    if result.level == "ERROR":
        # Только ошибки отправляем main agent для анализа
        main_agent.analyze_error(result)
```

**Профит:**
- 500 файлов × 2 секунды needle = 17 минут
- vs 500 файлов × 15 секунд Claude API = 2+ часа + $$$ cost

---

## Установка и Setup

```bash
# Install
pip install cactus-needle

# Download base model (one-time, ~28 МБ)
needle download

# Optional: Fine-tune на custom schemas
needle generate-data --tools my_tools.json --num-samples 500
needle finetune data.jsonl --epochs 3 --lora-rank 16
needle build checkpoints/needle2.pkl --lora checkpoints/needle_lora.pkl --out custom.cact
```

---

## Roadmap

### Phase 1: Proof of Concept (текущая)
- [ ] Установить needle
- [ ] Создать 3 базовых tool (git_status, list_files, read_file)
- [ ] Тест на простых командах
- [ ] Измерить latency vs Claude API

### Phase 2: Integration
- [ ] Создать `needle_subagent.py` wrapper для jcode
- [ ] Добавить confidence-based escalation
- [ ] Интеграция с swarm spawn mechanism

### Phase 3: Fine-tuning
- [ ] Собрать dataset из реальных jcode tool calls
- [ ] Fine-tune LoRA адаптер на jcode-specific schemas
- [ ] Deploy как default для простых задач

---

## Примечания

**Когда НЕ использовать needle:**
- Этические дилеммы (требуется КЭМ 4.0 reasoning)
- Сложный контекст > 4K tokens
- Креативные задачи (генерация кода, архитектурные решения)

**Когда ИСПОЛЬЗОВАТЬ needle:**
- Structured parsing (JSON, logs, CSVs)
- Простые file/git operations
- Batch processing (100+ однотипных задач)
- Rapid prototyping tool schemas (дешевле чем API calls для экспериментов)

---

## Вопросы к пользователю

1. Какие конкретные задачи делегировать needle в первую очередь?
2. Нужно ли автоматическое переключение (needle → Claude) или явный выбор?
3. Установить needle в текущий venv или отдельный?
