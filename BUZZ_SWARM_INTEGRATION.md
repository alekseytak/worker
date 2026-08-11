# Buzz + КЭМ ГЛАГОЛЫ + Haiku 4.5 Swarm Integration Plan

## Status: Частично готово (pending Docker Desktop)

### Выполнено:

1. ✅ **Claude octaves mapping** → 7 профилей в `~/.jcode/config.toml`
   - Октава 1 (haiku-4.5) → инстинкт, парсинг
   - Октава 2 (sonnet-4.6) → ощущения, sentiment
   - Октава 3 (sonnet-5) → представление, дизайн
   - Октава 4 (opus-4.6) → правила, policy gate
   - Октава 5 (opus-4.7) → абстракции, research
   - Октава 6 (opus-4.8) → паттерны, data science
   - Октава 7 (opus-5) → целостность, координация (default)

2. ✅ **Buzz repo cloned** → `~/buzz/`
   - Hermit toolchain установлен
   - Rust 1.95.0 + cargo готов
   - Node 24.15.0 готов
   - `just` commands доступны

3. ⏸️ **Buzz setup** → остановлен на Docker requirement
   - Нужен Docker Desktop для запуска relay + Postgres + Redis + MinIO

---

## Next Steps:

### 1. Завершить установку Buzz (для Игоря)

```bash
# Установить Docker Desktop (если нет)
# https://www.docker.com/products/docker-desktop/

# После установки Docker Desktop:
cd ~/buzz
export PATH="$HOME/bin:$PATH"
. ./bin/activate-hermit
just setup         # докончит setup (Docker services + migrations)
just dev           # запустит relay (ws://localhost:3000) + desktop app
```

### 2. Создать сеть субагентов с КЭМ ГЛАГОЛЫ ролями

#### Архитектура:
```
                    [Octave 7: opus-5 Coordinator]
                              |
        +---------------------+---------------------+
        |                     |                     |
 [Octave 1: haiku-4.5]  [Octave 4: opus-4.6]  [Octave 5: opus-4.7]
    ГЛАГОЛ: извлекать      ГЛАГОЛ: проверять     ГЛАГОЛ: исследовать
    (extract, parse)       (verify, attest)      (analyze, synthesize)
        |                     |                     |
    Buzz channel:        Buzz channel:         Buzz channel:
    #data-intake         #policy-gate          #research-hub
```

#### Создать файл `~/worker/buzz_swarm_init.sh`:

```bash
#!/bin/bash
# Buzz swarm initialization with КЭМ ГЛАГОЛЫ roles

# Prerequisites: Buzz relay running on ws://localhost:3000

export BUZZ_RELAY_URL="ws://localhost:3000"
export BUZZ_PRIVATE_KEY="<generate via buzz-cli keygen>"

# Spawn agents via jcode swarm to Buzz channels

# 1. Octave 1 agent (haiku-4.5): ГЛАГОЛ "извлекать"
jcode swarm spawn \
  --label "extractor-haiku" \
  --model "octave-1" \
  --effort "none" \
  --prompt "
  Ты агент-экстрактор (ГЛАГОЛ: извлекать).
  Работаешь в Buzz channel #data-intake.
  Задачи:
  - Парсинг входящих сообщений в structured JSON
  - Извлечение entity из текста (material_id, timestamps, error codes)
  - Confidence threshold > 0.9 (иначе эскалация octave-7)
  - Используй unda_kem_materials_lab для validation
  "

# 2. Octave 4 agent (opus-4.6): ГЛАГОЛ "проверять"
jcode swarm spawn \
  --label "policy-gate-opus" \
  --model "octave-4" \
  --effort "medium" \
  --prompt "
  Ты агент верификации (ГЛАГОЛ: проверять).
  Работаешь в Buzz channel #policy-gate.
  Задачи:
  - Проверка действий других агентов против Verb Policy Matrix
  - Ethical gate (используй 4 агента из SOUL.md: Deontologist, Utilitarian, Virtue, Empath)
  - Security audit перед исполнением
  - Эскалация human при ethical edge case
  Читай KEM_GLAGOLY_COMPLETE.md → раздел 'Verb Policy Matrix'
  "

# 3. Octave 5 agent (opus-4.7): ГЛАГОЛ "исследовать"
jcode swarm spawn \
  --label "researcher-opus" \
  --model "octave-5" \
  --effort "high" \
  --prompt "
  Ты агент исследователя (ГЛАГОЛ: исследовать).
  Работаешь в Buzz channel #research-hub.
  Задачи:
  - Deep research на научные вопросы (TDA, flat-band topology)
  - Анализ TDA backend результатов (Betti numbers, persistence diagrams)
  - Synthesis выводов в structured reports
  - Работаешь с unda_kem_materials_lab.tda.backend
  "

# 4. Octave 7 coordinator (opus-5, default) — уже работает в jcode
# Роль: оркестрация субагентов, meta-reasoning, human interface

echo "✅ Swarm initialized in Buzz workspace"
echo "Channels: #data-intake, #policy-gate, #research-hub"
echo "Coordinator running in current jcode session (opus-5)"
```

### 3. Интеграция haiku-4.5 для быстрых операций

#### Файл `~/worker/haiku_fast_ops.py`:

```python
"""haiku-4.5 fast operations for Buzz swarm (Octave 1)."""

import os
import subprocess
from typing import Any

import requests

BUZZ_API = os.getenv("BUZZ_RELAY_URL", "http://localhost:3000")
CLAUDE_API = "https://claude-n-codex.com:8443/v1/chat/completions"
API_KEY = "sk-myapi_yTw-SdZrH3_SzesKxFNbbbbIgA0z5PEjMPmo7VsZXXrldU50-DRHOA"


def call_haiku(prompt: str, system: str = "") -> dict[str, Any]:
    """Call haiku-4.5 (Octave 1) for fast structured extraction."""
    resp = requests.post(
        CLAUDE_API,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": "haiku-4.5",
            "messages": [{"role": "user", "content": prompt}],
            "system": system,
            "max_tokens": 1024,
        },
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    return {
        "content": data["choices"][0]["message"]["content"],
        "model": data["model"],
        "usage": data.get("usage", {}),
    }


def extract_git_log() -> dict:
    """ГЛАГОЛ: извлекать — parse git log into structured data."""
    result = subprocess.run(
        ["git", "log", "--oneline", "-10"],
        capture_output=True,
        text=True,
        check=True,
    )
    prompt = f"""
    Parse this git log into JSON array of commits:
    ```
    {result.stdout}
    ```
    
    Return JSON: {{"commits": [{{"hash": "...", "message": "..."}}, ...]}}
    """
    
    response = call_haiku(prompt, system="You are a structured data extractor.")
    return {"raw": result.stdout, "parsed": response}


if __name__ == "__main__":
    print("Testing haiku-4.5 (Octave 1) fast extraction...")
    res = extract_git_log()
    print(f"Model: {res['parsed']['model']}")
    print(f"Usage: {res['parsed']['usage']}")
    print(f"Result: {res['parsed']['content'][:200]}...")
```

---

## Предложения для финального шага:

### А. Создать AGENTS.md для Buzz workspace (как в block/buzz)

Структура агентов в `~/buzz/workspace/AGENTS.md`:

```markdown
# КЭМ ГЛАГОЛЫ Agents in Buzz Workspace

## Active Agents

### 1. Extractor (Octave 1, haiku-4.5)
**Channel:** #data-intake  
**ГЛАГОЛ:** извлекать (extract)  
**Capabilities:**
- Parse incoming messages into structured JSON
- Extract entities: material_id, timestamps, error codes
- Validate against unda_kem_materials_lab schemas
**Confidence threshold:** > 0.9 → escalate to coordinator

### 2. Policy Gate (Octave 4, opus-4.6)
**Channel:** #policy-gate  
**ГЛАГОЛ:** проверять (verify)  
**Capabilities:**
- Verify actions against Verb Policy Matrix
- Run ethical gate (4 internal agents: Deontologist, Utilitarian, Virtue, Empath)
- Security audit before execution
- Escalate ethical edge cases to human
**Authority:** DENY-capable (can block unsafe actions)

### 3. Researcher (Octave 5, opus-4.7)
**Channel:** #research-hub  
**ГЛАГОЛ:** исследовать (research)  
**Capabilities:**
- Deep research on scientific questions (TDA, topology)
- Analyze TDA backend results (Betti numbers, persistence)
- Synthesize structured reports
- Work with unda_kem_materials_lab.tda.backend

### 4. Coordinator (Octave 7, opus-5)
**Channel:** #general (root)  
**ГЛАГОЛ:** координировать (orchestrate)  
**Capabilities:**
- Swarm orchestration and meta-reasoning
- Human interface and initiative management
- Decision synthesis across octaves
- Ergodicity detection ($K_{erg}$ monitoring from SOUL.md)
```

### Б. Интегрировать TDA backend в Buzz workflow

Создать `~/buzz/workflows/tda-analysis.yml`:

```yaml
# Buzz YAML workflow: TDA analysis on material data

name: TDA Analysis Pipeline
on:
  message:
    channel: "#data-intake"
    pattern: "analyze TDA for .*"

jobs:
  extract:
    agent: octave-1  # haiku-4.5
    prompt: |
      Extract material data from message.
      Return JSON: {"material_id": "...", "z_m": [...], "s_flat": float}
      
  compute:
    agent: octave-6  # opus-4.8 (pattern recognition)
    depends_on: extract
    script: |
      python3 -c "
      import sys; sys.path.insert(0, '~/worker')
      from unda_kem_materials_lab.tda.backend import run_tda_backend
      import json, numpy as np
      
      data = json.loads('${{ jobs.extract.output }}')
      points = np.array(data['z_m'])
      result = run_tda_backend(points=points, max_radius=0.5, max_dimension=2)
      print(json.dumps(result.__dict__))
      "
      
  report:
    agent: octave-5  # opus-4.7 (research synthesis)
    depends_on: compute
    prompt: |
      Synthesize TDA results into human-readable report.
      Input: ${{ jobs.compute.output }}
      Include: Betti numbers, persistence features, interpretation.
      
  notify:
    channel: "#research-hub"
    message: |
      TDA Analysis complete for material ${{ jobs.extract.output.material_id }}
      Report: ${{ jobs.report.output }}
```

### В. Создать dashboard для мониторинга octaves

`~/worker/octaves_dashboard.html` (для Buzz web UI):

```html
<!DOCTYPE html>
<html>
<head><title>КЭМ Octaves Monitor</title></head>
<body>
<h1>🐝 Buzz + КЭМ Octaves Status</h1>

<div id="octaves">
  <div class="octave">
    <h3>Octave 1: haiku-4.5 (Инстинкт)</h3>
    <p>ГЛАГОЛ: извлекать | Channel: #data-intake</p>
    <div class="metrics">Tasks: <span id="o1-tasks">0</span> | Confidence avg: <span id="o1-conf">0.0</span></div>
  </div>
  
  <div class="octave">
    <h3>Octave 4: opus-4.6 (Правила)</h3>
    <p>ГЛАГОЛ: проверять | Channel: #policy-gate</p>
    <div class="metrics">Verifications: <span id="o4-verif">0</span> | Blocks: <span id="o4-block">0</span></div>
  </div>
  
  <div class="octave">
    <h3>Octave 5: opus-4.7 (Абстракции)</h3>
    <p>ГЛАГОЛ: исследовать | Channel: #research-hub</p>
    <div class="metrics">Research tasks: <span id="o5-research">0</span></div>
  </div>
  
  <div class="octave">
    <h3>Octave 7: opus-5 (Целостность)</h3>
    <p>ГЛАГОЛ: координировать | Channel: #general</p>
    <div class="metrics">Swarm size: <span id="o7-agents">3</span> | $K_{erg}$: <span id="o7-kerg">0.87</span></div>
  </div>
</div>

<script>
// Fetch metrics from Buzz relay REST API
async function updateMetrics() {
  const resp = await fetch('http://localhost:3000/api/metrics/octaves');
  const data = await resp.json();
  
  document.getElementById('o1-tasks').textContent = data.octave1.tasks;
  document.getElementById('o1-conf').textContent = data.octave1.confidence_avg.toFixed(2);
  document.getElementById('o4-verif').textContent = data.octave4.verifications;
  document.getElementById('o4-block').textContent = data.octave4.blocks;
  document.getElementById('o5-research').textContent = data.octave5.research_tasks;
  document.getElementById('o7-agents').textContent = data.octave7.agents;
  document.getElementById('o7-kerg').textContent = data.octave7.ergodicity.toFixed(2);
}

setInterval(updateMetrics, 5000);
updateMetrics();
</script>
</body>
</html>
```

---

## Резюме для Игоря:

1. **Docker Desktop** → установи и запусти
2. **Buzz setup** → `cd ~/buzz && . ./bin/activate-hermit && just dev`
3. **Workspace откроется** → ws://localhost:3000
4. **Создай каналы** → #data-intake, #policy-gate, #research-hub
5. **Запусти swarm** → `bash ~/worker/buzz_swarm_init.sh`
6. **Все агенты** будут работать через разные октавы Claude (haiku-4.5, opus-4.6, opus-4.7, opus-5)
7. **КЭМ ГЛАГОЛЫ** → маппинг на Nostr event kinds в Buzz
8. **TDA backend** → доступен через workflow для анализа материалов

Готов начать работу когда Docker запустится!
