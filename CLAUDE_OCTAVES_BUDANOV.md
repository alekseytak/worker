# Claude Models → КЭМ Octaves Mapping (Буданов 8-октавная структура)

## Доступные модели через claude-n-codex.com:8443
- `claude-haiku-4-5` / `claude-haiku-4-5-20251001` / `haiku` / `haiku-4.5`
- `claude-opus-4-6` / `opus-4.6`
- `claude-opus-4-7` / `opus-4.7`
- `claude-opus-4-8` / `opus-4.8`
- `claude-opus-5` / `opus-5` / `opus`
- `claude-sonnet-4-6` / `sonnet-4.6`
- `claude-sonnet-5` / `sonnet` / `sonnet-5`

---

## Распределение по 8 октавам КЭМ (из SOUL.md)

### Октава 1: Инстинкт, Выживание, Рефлексы
**Модель:** `haiku-4.5`  
**Роль:** Быстрые операции, простые структурные задачи, парсинг, validation  
**Use cases:** Log parsing, structured extraction, simple tool calls  
**Confidence threshold:** > 0.9 (иначе эскалация)

### Октава 2: Ощущения, Эмоциональный тон, Базовый опыт
**Модель:** `sonnet-4.6`  
**Роль:** Средние задачи, работа с контекстом, анализ sentiment  
**Use cases:** Code review (первый проход), summarization, context retrieval  
**Confidence threshold:** > 0.85

### Октава 3: Представление, Образное мышление, Ассоциации
**Модель:** `sonnet-5`  
**Роль:** Креативные задачи, дизайн, архитектурные решения  
**Use cases:** System design, API design, workflow planning  
**Confidence threshold:** > 0.8

### Октава 4: Правила, Символическая логика, Нормы
**Модель:** `opus-4.6`  
**Роль:** Формальная верификация, policy enforcement, правила глаголов  
**Use cases:** Verb Policy Matrix проверка, ethical gate, security audit  
**Confidence threshold:** > 0.9 (строгая)

### Октава 5: Абстракции, Концепции, Теории
**Модель:** `opus-4.7`  
**Роль:** Концептуальный анализ, теоретические модели, research  
**Use cases:** Deep research, математика, формальные доказательства  
**Confidence threshold:** > 0.85

### Октава 6: Закономерности, Паттерны, Системное мышление
**Модель:** `opus-4.8`  
**Роль:** System-level reasoning, паттерны в data, optimization  
**Use cases:** TDA analysis, pattern recognition, data science  
**Confidence threshold:** > 0.8

### Октава 7: Целостность, Интеграция, Холистический взгляд
**Модель:** `opus-5` (текущая модель)  
**Роль:** Координация агентов, интеграция решений, meta-reasoning  
**Use cases:** Swarm coordinator, initiative management, decision synthesis  
**Confidence threshold:** > 0.75 (может работать с неопределённостью)

### Октава 8: Трансценденция, Выход за пределы системы
**Модель:** `opus-5` + human escalation  
**Роль:** Решения за пределами автоматизации, ethical edge cases, суверенитет  
**Use cases:** Эскалация человеку при ethical dilemma, суверенные решения пользователя  
**Threshold:** Всегда эскалация к человеку

---

## Конфигурация для jcode (multi-profile)

```toml
# ~/.jcode/config.toml

[model]
profile = "octave-7"  # default: координатор (opus-5)

# Octave 1: Инстинкт, рефлексы
[model.octave-1]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "haiku-4.5"
effort = "none"

# Octave 2: Ощущения, эмоции
[model.octave-2]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "sonnet-4.6"
effort = "low"

# Octave 3: Представление, образы
[model.octave-3]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "sonnet-5"
effort = "medium"

# Octave 4: Правила, логика
[model.octave-4]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "opus-4.6"
effort = "medium"

# Octave 5: Абстракции, теории
[model.octave-5]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "opus-4.7"
effort = "high"

# Octave 6: Закономерности, паттерны
[model.octave-6]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "opus-4.8"
effort = "high"

# Octave 7: Целостность, координация (default)
[model.octave-7]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"
model = "opus-5"
effort = "xhigh"
```

---

## Использование в jcode swarm

```bash
# Запуск субагентов на разных октавах
jcode swarm spawn --label "parser" --model "octave-1" --effort "none" \
  --prompt "Parse git log output into structured JSON"

jcode swarm spawn --label "reviewer" --model "octave-2" --effort "low" \
  --prompt "Review code changes for obvious issues"

jcode swarm spawn --label "architect" --model "octave-3" --effort "medium" \
  --prompt "Design API for КЭМ ГЛАГОЛЫ integration"

jcode swarm spawn --label "policy-gate" --model "octave-4" --effort "medium" \
  --prompt "Verify verb execution against Verb Policy Matrix"

jcode swarm spawn --label "researcher" --model "octave-5" --effort "high" \
  --prompt "Deep research on topological data analysis methods"

jcode swarm spawn --label "pattern-finder" --model "octave-6" --effort "high" \
  --prompt "Analyze TDA betti profiles for structural patterns"

# Координатор (octave-7) запускается по умолчанию
jcode  # использует opus-5 как coordinator
```

---

## Автоматическая маршрутизация в swarm-prompt

Добавить в `~/.jcode/swarm-prompt.md`:

```markdown
## КЭМ Octave-based Routing

Route spawned agents to appropriate octaves based on task complexity:

- **Simple parsing/extraction** → octave-1 (haiku-4.5, effort: none)
- **Code review (first pass)** → octave-2 (sonnet-4.6, effort: low)
- **Design/architecture tasks** → octave-3 (sonnet-5, effort: medium)
- **Policy/security verification** → octave-4 (opus-4.6, effort: medium)
- **Deep research/theory** → octave-5 (opus-4.7, effort: high)
- **Pattern analysis/data science** → octave-6 (opus-4.8, effort: high)
- **Coordination/meta-reasoning** → octave-7 (opus-5, effort: xhigh)

When spawning, pass `model: "octave-N"` based on the task's cognitive demand.
```
