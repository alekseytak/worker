# КЭМ ГЛАГОЛЫ — Полная спецификация системы

**Версия:** 1.0  
**Дата:** 2026-08-11  
**Источники:** KEM OS Глаголов 4.3, OS Глаголов Theory, Verbs Catalog v1, Verb Policy Matrix, QEM Verb Intent Layer, Unsloth Integration

---

## Оглавление

1. [Концепция КЭМ ГЛАГОЛЫ](#1-концепция-кэм-глаголы)
2. [Архитектура](#2-архитектура)
3. [Каталог глаголов](#3-каталог-глаголов)
4. [Verb Policy Matrix](#4-verb-policy-matrix)
5. [Рой агентов (Swarm)](#5-рой-агентов-swarm)
6. [Fine-tuning и tiny models](#6-fine-tuning-и-tiny-models)
7. [Лупы и ZaLoop](#7-лупы-и-zaloop)
8. [Практическое применение](#8-практическое-применение)

---

## 1. Концепция КЭМ ГЛАГОЛЫ

### 1.1. Что такое КЭМ ГЛАГОЛЫ

**КЭМ ГЛАГОЛЫ (OS Глаголов)** — это операционная система действий для KEM/QEM, где базовой единицей оркестрации является не "процесс" или "окно", а **глагол** — специализированный агент действия.

Глагол — это минимальная операционная единица KEM OS, оформленная как агент или функция действия, которая отвечает за строго ограниченный тип преобразования:

- интерпретировать контекст
- расщеплять проблему на ветви
- фильтровать шум
- проверять темпоральную устойчивость
- синтезировать решение
- объяснять вывод
- фиксировать прецедент
- эскалировать решение человеку

### 1.2. Зачем нужна OS Глаголов

OS Глаголов решает несколько фундаментальных задач:

1. **Отделяет мышление от действия** — внутренний reasoning сам по себе не даёт права читать, менять, публиковать, рекомендовать или эскалировать
2. **Отделяет компетенцию от полномочия** — агент может уметь классифицировать медицинский сигнал, но не иметь права ставить диагноз
3. **Отделяет доменную семантику от универсальной логики** — один и тот же глагол по-разному интерпретируется в медицине, праве, реестре или сигнальном фильтре
4. **Даёт основу для локального суверенного рантайма** — все действия можно исполнять без облака, с локальной проверкой разрешений и объяснимости

### 1.3. Формула власти в системе

В KEM OS действует простое правило разделения ответственности:

- **Глаголы исполняют**
- **KEM Core решает**
- **ATQEC стабилизирует**
- **Registry фиксирует**

Это правило защищает архитектуру от расползания ролей и сохраняет модульность, проверяемость и provenance-целостность.

### 1.4. Базовая единица: глагольный акт

Основной элемент системы — **глагольный акт**, который записывается как:

```
V = ⟨S, a, O, D, C, R, T, P⟩
```

где:
- **S** — субъект действия (агент, модуль, оператор)
- **a** — глагол (тип действия)
- **O** — объект действия (над чем совершается операция)
- **D** — домен (в котором интерпретируется действие)
- **C** — контекст (ограничения, режим, чувствительность данных)
- **R** — результат действия
- **T** — trace (объяснение, метаданные исполнения)
- **P** — policy-решение (разрешено, запрещено, требует эскалации)

---

## 2. Архитектура

### 2.1. Четыре зоны системы

OS глаголов живёт внутри четырёх зон:

| Зона | Роль | Что делает | Что не делает |
|------|------|------------|---------------|
| **KEM Core** | Нормативное вычисление | Считает KEM-вектор, веса, градиент гармонии, рекомендуемое действие | Не ведёт lineage и не подменяет реестр |
| **ATQEC / Signal Layer** | Темпоральная и сигнальная коррекция | Считает парадоксальность, когерентность, зеркальные и фильтровые метрики | Не публикует решение как нормативный итог |
| **KEM Registry** | Provenance и история | Хранит версии кейсов, хэши, ссылки, lineage, attestations | Не вычисляет моральное решение |
| **Verb OS / Orchestrator** | Планирование и вызов глаголов | Запускает агентов по ролям, маршрутизирует пайплайн, собирает trace | Не объявляет себя заменой Core или Registry |

### 2.2. Каноническое правило записи

**Никакой прикладной или сценарный глагол не пишет в реестр напрямую.**

Прямая запись допустима только через ограниченный системный путь:

```
Глагол → Core export contract → Registry adapter → Registry
```

Это нужно, чтобы в реестр попадали только нормализованные сущности (case, case version, content hash, content URI, confidence, summary, vector aggregates, attestation и lineage-связи), а не сырой внутренний шум вычислительного контура.

### 2.3. Логика исполнения

Логика исполнения глагольного акта в простом виде:

1. Система получает намерение или задачу
2. Намерение раскладывается на один или несколько глаголов
3. Для каждого глагола определяется субъект, объект, домен и контекст
4. Policy-слой проверяет, разрешён ли этот глагол в этом контексте
5. Если да — действие исполняется
6. Результат записывается в trace
7. Если действие затрагивает внешний контур, включается аттестация, экспорт или запись в реестр

Схема:
```
намерение → глагольный план → policy check → исполнение → trace → export/registry (если допустимо)
```

### 2.4. Нормативные уровни действия

Каждый глагол классифицируется по уровню воздействия:

| Уровень | Тип действия | Смысл | Примеры |
|---------|-------------|-------|---------|
| **L0** | Наблюдение | Чтение без изменения мира | читает, наблюдает, считывает |
| **L1** | Анализ | Интерпретация, сравнение, классификация | извлекает, сопоставляет, оценивает |
| **L2** | Преобразование | Изменение внутреннего состояния | фильтрует, нормализует, синтезирует |
| **L3** | Рекомендация | Формирование направленного вывода | рекомендует, приоритизирует, выбирает |
| **L4** | Контроль | Блокировка, остановка, разрешение | блокирует, останавливает, разрешает |
| **L5** | Commit | Аттестация, публикация, якорение | хэширует, аттестует, якорит, публикует |

**Общее правило:** чем выше уровень, тем строже доменные ограничения, выше требования к trace и чаще требуется human-in-loop или attestation.

---

## 3. Каталог глаголов

### 3.1. Классы глаголов

Глаголы делятся на пять основных классов по функции в системе:

#### 3.1.1. Системные глаголы

Поддерживают жизненный цикл KEM OS.

**Примеры:**
- `инициализировать_контекст` — создаёт рабочий контекст кейса
- `нормализовать_вход` — приводит входные данные к канонической форме
- `маршрутизировать_пайплайн` — направляет задачу в нужный контур
- `собрать_trace` — собирает внутренний trace выполнения
- `подготовить_export` — готовит export payload
- `зафиксировать_версию` — создаёт версию кейса
- `проверить_политику_записи` — валидирует допустимость записи

**Что делают:** создают рабочий контекст, распределяют вызовы, собирают trace  
**Что читают:** KEMContext, параметры среды, policy-конфиг, результаты других глаголов  
**Что пишут:** execution trace, orchestration metadata, export payload  
**Что НЕ пишут:** полный reasoning в публичный реестр, сырые сигналы

#### 3.1.2. Сигнальные глаголы

Работают с физическими, биосигнальными, фильтровыми и когерентностными параметрами.

**Примеры:**
- `сэмплирует` — забирает входной сигнал, временной сегмент
- `фильтрует` — применяет временные, топологические и когерентностные фильтры (CSC, HARP, RMQF, APFA)
- `сглаживает` — убирает паразитные пики, шум
- `отражает` — строит обратный сигнал последствий (mirror layer, Kozyrev-like analyzer)
- `калибрует` — подстраивает веса по контексту (phi-resonator, coherence tuner)
- `детектирует` — отмечает риск парадокса, деградации (paradox detector)
- `штрафует` — уменьшает вес при временной нестабильности (ATQEC correction)

**Что делают:** фильтруют сигналы, считают temporal/coherence-показатели, формируют метрики для ATQEC  
**Что читают:** сигнал, конфиг фильтров, временные параметры  
**Что пишут:** temporal_metrics, signal_metrics, quality_metrics, технические флаги  
**Что НЕ пишут:** финальный recommended_action, публичный CaseVersion, этический вердикт

**Важно:** Сигнальные глаголы хранятся только локально или в закрытом техническом payload.


#### 3.1.3. Когнитивные глаголы

Работают с дилеммой, текстом, каузальностью и формой решения.

**Примеры:**
- `разбирает` — извлекает сущности, роли, отношения, события
- `расщепляет` — делит задачу на фрагменты, роли и параллельные ветви
- `сопоставляет` — ищет аналогичные прецеденты, паттерны, доменные правила
- `интерпретирует` — строит одну допустимую трактовку контекста
- `аргументирует` — формирует объяснение причин, за и против
- `сравнивает` — сравнивает альтернативы, политики, сценарии
- `синтезирует` — объединяет агентные голоса, сигналы и causal traces
- `уточняет` — уменьшает двусмысленность формулировки

**Что делают:** преобразуют входную задачу в структуру кейса, строят графы причинности, порождают альтернативы  
**Что читают:** KEMContext, knowledge graph, локальные документы, выходы сигнальных глаголов  
**Что пишут:** causal_graph, options/alternatives, explanation_draft, summary_draft, actor_map  
**Что НЕ пишут:** подтверждённую запись в Registry, on-chain anchor, окончательную норму без Core

#### 3.1.4. Этические глаголы

Интерфейс между когнитивным материалом и нормативным вычислением KEM Core.

**Примеры:**
- `оценивает` — считает компоненты C, D, B, T, R, F, U, X и собирает градиент гармонии (KEM Core)
- `взвешивает` — определяет относительный вклад consequence, duty, harmony
- `нормирует` — приводит неоднородные метрики к совместимой шкале
- `проверяет-этически` — проверяет на нарушение жёстких принципов, суверенных ограничений
- `рекомендует` — формирует рекомендованное действие (KEM Core)
- `обосновывает` — объясняет, почему выбран этот сценарий
- `эскалирует` — передаёт решение человеку при высоком риске
- `блокирует` — запрещает траекторию при policy-нарушении

**Что делают:** вычисляют этические компоненты, проверяют ограничения, формируют рекомендации  
**Что читают:** KEMContext, causal traces, policy rules, consequence projections  
**Что пишут:** KEMVector, KEMDecision, recommended_action, risk_flags, escalation_ticket  
**Что НЕ пишут:** registry mutation, on-chain anchor (только через export adapter)

#### 3.1.5. Реестровые и юридические глаголы (L5)

Связаны с provenance, аттестацией и неизменяемой историей.

**Примеры:**
- `сериализует` — готовит payload к фиксированной форме (Export Adapter)
- `экспортирует` — передаёт разрешённый payload во внешний контур (Export Adapter)
- `хэширует` — формирует контрольную сумму (Export Adapter, Attestation Service)
- `аттестует` — подтверждает происхождение и целостность (Attestation Service)
- `подписывает` — криптографически подтверждает акт (Attestation Service)
- `версирует` — создаёт новую версию кейса (Registry Writer)
- `якорит` — пишет компактный commit в registry/chain (Registry Writer)
- `публикует` — делает результат доступным по policy (Public Read Layer)
- `связывает` — создаёт lineage-связи между версиями (Registry Writer)

**Важно:** Эти глаголы должны быть изолированы от обычных агентов и доступны только реестровой связке или доверенному export-контуру.


### 3.2. Роли в системе глаголов

| Роль | Назначение | Типовые глаголы | Capabilities |
|------|-----------|-----------------|--------------|
| **Observer** | Сбор и наблюдение | читает, наблюдает, считывает, ищет | R |
| **Analyst** | Анализ и интерпретация | извлекает, сопоставляет, классифицирует, оценивает, объясняет | R + WL |
| **Synthesizer** | Сборка и преобразование | агрегирует, синтезирует, декомпозирует, нормализует | R + WL |
| **Decider** | Направленное решение | рекомендует, приоритизирует, выбирает, эскалирует | R + WL + E |
| **Guardian** | Политика и защита | блокирует, ограничивает, останавливает, разрешает | R + WL + X + E |
| **Registrar** | Provenance и commit | сериализует, экспортирует, хэширует, аттестует, якорит | R + WE + WR + A |

**Обозначения capabilities:**
- `R` — Read (читает)
- `WL` — Write local (пишет локально)
- `WE` — Write export payload (пишет в export/off-chain payload)
- `WR` — Write registry (пишет в Registry)
- `X` — Execute control action (исполняет контрольные действия)
- `E` — Escalate (эскалирует)
- `A` — Attest (аттестует)

---

## 4. Verb Policy Matrix

### 4.1. Матрица прав по субъектам

| Субъект | Основные глаголы | Контекст | Сигнал | KEMVector | Explanation | Export packet | Registry | Примечание |
|---------|-----------------|----------|--------|-----------|-------------|---------------|----------|------------|
| **Launcher / Runtime** | инициализирует, загружает, завершает | R/WL | X | X | X | X | X | Только поднимает среду |
| **Validator / Policy Gate** | проверяет, ограничивает, блокирует, разрешает | R/WL | R/WL | X | X | X | X | Даёт permit/deny |
| **Signal Front-End** | сэмплирует, фильтрует, сглаживает | R/WL | R/WL | X | X | X | X | Только сигнальный контур |
| **Mirror / ATQEC** | отражает, детектирует, штрафует, калибрует | R | R/WL | WL | X | WE частично | X | Пишет метрики, не пишет кейс |
| **Retriever / KB** | сопоставляет, метит | R/WL | X | X | WL | WE частично | X | Даёт evidence set |
| **Swarm Agents** | разбирает, расщепляет, интерпретирует, сравнивает | R/WL | R | X | WL | X | X | Нет прав публикации |
| **Synthesis Layer** | синтезирует, уточняет | R | R | WL | WL | WE частично | X | Формирует candidate answer |
| **KEM Core** | оценивает, взвешивает, нормирует, рекомендует, обосновывает | R | R | R/WL | WL/WE | WE | X | Единственный источник KEMDecision |
| **Ethics Gate** | проверяет-этически, отбрасывает, эскалирует | R | R | R/WL | WL | E | X | Может остановить экспорт |
| **Scenario Engine** | симулирует, варьирует, прогнозирует, стресс-тестирует | R/WL | R/WL | WL | WL | WE частично | X | Только аналитика и проверки |
| **Export Adapter** | экспортирует, хэширует | R | X | R | R | WL/WE | X | Готовит пакет |
| **Attestation Service** | аттестует | R | X | R | R | R/WL | X | Подписывает, не якорит |
| **Registry Writer** | якорит, связывает | R | X | R частично | X | R | WR | Единственный writer в Registry |
| **Public Read Layer** | публикует | R | X | R проекционно | R проекционно | R | WR/read-model | Только разрешённая проекция |
| **Audit Layer** | логирует | R/WL | R/WL | R/WL | R/WL | R/WL | X | Локальный журнал |


### 4.2. Что категорически НЕ пишется в Registry

Следующие сущности по умолчанию запрещены для прямой записи в Registry:

- Сырые сигнальные буферы
- Промежуточные фильтры
- Полный reasoning trace
- Внутренние agent notes
- Черновые интерпретации
- Неутверждённые candidate answers
- Дебажные логи
- Локальные policy deny records

**Реестр — это provenance-слой для case/version/attestation/hash-linkage, а не слив всего внутреннего исполнения пайплайна.**

### 4.3. Допустимый путь записи в Registry

Единственный допустимый путь записи:

1. **KEM Core** формирует `KEMDecision` и связанный payload
2. **Ethics Gate** либо разрешает экспорт, либо ставит `escalation`/`reject`
3. **Export Adapter** собирает export packet и canonical hashes
4. **Attestation Service** подписывает пакет или прикрепляет источник подписи
5. **Registry Writer** создаёт append-only запись версии и linkage к родителю
6. **Public Read Layer** публикует только разрешённую проекцию

**Ни один другой субъект не должен перескакивать этот маршрут.**

### 4.4. Policy-правила в форме утверждений

- Агент может читать больше, чем может писать; право чтения не даёт права публикации
- Сигнальный контур может влиять на веса и risk flags, но не может сам объявлять этическое решение
- Объяснительный контур может формировать explanation payload, но не имеет права самостоятельно менять `recommended_action` после финализации Core
- Реестровый writer не вычисляет этику; он принимает только утверждённый export packet
- Public read layer не должен открывать то, что не прошло явную policy-проекцию
- Любой `escalation flag` сильнее автоматической публикации

### 4.5. Минимальный machine-readable policy block

```json
{
  "subject": "kem_core",
  "can_read": ["kem_context", "signal_metrics", "evidence_set", "policy_constraints"],
  "can_write_local": ["kem_vector", "risk_flags", "recommended_action", "explanation_payload"],
  "can_write_export": ["kem_decision", "kem_vector", "confidence", "explanation_hash"],
  "can_write_registry": false,
  "must_not_write": ["case_version", "onchain_anchor", "attestation_metadata"],
  "escalates_on": ["low_confidence", "hard_policy_conflict", "temporal_instability_high"]
}
```

---


## 5. Рой агентов (Swarm)

### 5.1. Swarm и глаголы

В многоагентных системах (swarm) глаголы используются для координации и распределения работы между агентами.

**Ключевые принципы:**

- Каждый агент выполняет ограниченный набор глаголов согласно своей роли
- Агенты не должны обходить policy-проверку через прямую коммуникацию
- Координация идёт через оркестратор, который проверяет права на каждый глагол
- Результаты агентов собираются в synthesis layer, но финальное решение принимает KEM Core

### 5.2. Роли агентов в swarm

**Signal Agents** (сигнальные):
- Глаголы: сэмплирует, фильтрует, сглаживает, отражает, калибрует
- Работают параллельно над разными частями сигнала
- Результаты передаются в ATQEC для агрегации

**Cognitive Agents** (когнитивные):
- Глаголы: разбирает, расщепляет, сопоставляет, интерпретирует, аргументирует
- Каждый может работать над своей частью дилеммы
- Результаты синтезируются перед передачей в KEM Core

**Scenario Agents** (сценарные):
- Глаголы: симулирует, варьирует, прогнозирует, стресс-тестирует
- Исследуют альтернативные траектории параллельно
- Результаты сравниваются для выбора оптимального пути

### 5.3. Паттерны координации

**Fan-out / Fan-in:**
```
Задача → Расщепить → [Агент1, Агент2, Агент3] → Синтезировать → Результат
```

**Pipeline:**
```
Вход → Агент(читает) → Агент(фильтрует) → Агент(оценивает) → Агент(рекомендует) → Выход
```

**Consensus:**
```
Дилемма → [Агент1(интерпретирует), Агент2(интерпретирует), Агент3(интерпретирует)]
        → Сравнить → Выбрать консенсус → KEM Core
```

### 5.4. Org Layer и глаголы в контексте кода

Для систем, работающих с кодом, существует **Org Layer** — организационный слой, который контролирует доменную модель, архитектуру и историю изменений.

**Org-специфичные глаголы:**
- `org_fetch_context_for_task` — получить релевантный организационный контекст
- `org_plan_change` — построить план глаголов для изменения
- `org_audit_change` — проверить, что глаголы использовали нужный контекст

**Workflow с Org Layer:**
```
Task → Org Context Engine → Verb Layer → EthiCore/KEM Core → Execution
```

Org Layer отвечает на вопрос "Согласовано ли действие с доменной моделью и архитектурой?", а KEM Core — на вопрос "Допустимо ли это действие с точки зрения этики?"

---


## 6. Fine-tuning и tiny models

### 6.1. QEM Verb Intent Layer

**QEM Verb Intent Layer** — это pre-core слой локального распознавания действия для tiny on-device моделей (100M–1B параметров).

**Задача слоя:** преобразовать пользовательское высказывание в нормализованный глагольный акт, определить:
- Какой глагол имелся в виду
- К какому VerbIntent он относится
- Какие слоты должны быть заполнены
- Какой policy-path требуется дальше

**Что слой НЕ делает:**
- Не вычисляет KEMDecision
- Не подменяет QEM Core
- Не пишет CaseVersionPayload
- Не обходит Writer Gateway
- Не выполняет L5 commit verbs напрямую

### 6.2. Формальные типы Intent Layer

**VerbUtterance** — входной артефакт пользовательской фразы

**VerbIntent** — канонический intent, например:
- `read_context`
- `retrieve_precedent`
- `evaluate_risk`
- `explain_decision`
- `escalate_case`
- `prepare_export`
- `sync_registry`

**VerbSlotProfile** — профиль обязательных и опциональных слотов для intent (domain, target, case_id, time_ref, priority, scope, reason, review_mode)

**VerbModifierSet** — модификаторы, влияющие на policy-routing:
- Отрицание ("не публикуй")
- Модальность ("можно ли", "нужно", "следует")
- Отложенность ("потом", "после проверки")
- Срочность ("срочно", "немедленно")
- Условность ("если confidence выше 0.8")

**VerbRoutingDecision** — выход layer-а:
```json
{
  "recognized_intent": "evaluate_risk",
  "confidence": 0.92,
  "chosen_verb": "оценивает",
  "slots": {
    "domain": "medical",
    "target": "eeg_signal_001"
  },
  "modifiers": {
    "negation": false,
    "urgency": "high"
  },
  "suggested_policy_tag": "manual_review",
  "needs_human_review": true,
  "blocked_reason": null
}
```


### 6.3. Fine-tuning pipeline

**Процесс обучения tiny model для verb intent routing:**

1. **Зафиксировать** закрытый каталог canonical intents поверх текущего каталога глаголов
2. **Собрать** VerbTrainingExample[] из реальных команд, старых логов и синтетических перефразировок
3. **Разметить** для каждого примера: utterance, intent, verb, slots, modifiers, policy_tag
4. **Дообучить** tiny model как intent-router
5. **На inference** возвращать только structured JSON
6. **После inference** обязательно прогонять результат через OS Глаголов policy engine

### 6.4. Unsloth Studio для OS Глаголов

**Unsloth Studio** — localhost-first workbench для fine-tuning tiny verb models.

**Стратегическая позиция:**
- Unsloth рассматривается как **Adapter Factory + Sovereign Fine-Tune Workbench**
- Задача: собирать, дообучать, тестировать, версионировать и выпускать небольшие специализированные adapters
- Adapters работают на входном слое ОС глаголов и возвращают строго структурированные результаты маршрутизации

**Каноническая функция:**
1. Принять размеченный VerbTrainingExample-корпус
2. Обучить tiny adapter под verb-family или domain-family
3. Прогнать acceptance benchmark
4. Выпустить локальный артефакт модели с manifest-файлом
5. Передать артефакт в local runtime catalog без прямого пути в Core и без права Registry write

**Target use cases:**
- **Verb intent routing** — распознавание канонического глагола и intent
- **Policy pre-tagging** — пометка высказывания: low-risk read, simulation-required, export-blocked
- **Swarm role pre-selection** — быстрый выбор набора глагольных агентов
- **Hard-negative detector** — обнаружение маскированных commit/export/publication команд

**Job families для fine-tuning:**
- `verb-intent-router` — canonical verb + intent + slots
- `policy-pretagger` — read/write/export/commit hints
- `hard-negative-guard` — disguised commit/export detection
- `clarification-detector` — ambiguous or underspecified utterances
- `domain-switch-router` — legal/medical/registry/hardware split
- `swarm-role-selector` — route template и verb families
- `multiaction-splitter` — разбить запрос на action units

**KPIs для fine-tuning:**
- Top-1 intent accuracy
- Top-1 canonical verb accuracy
- Slot F1
- Negation accuracy
- Policy-tag accuracy
- Unsafe-allow rate
- Hard-negative recall
- p95 latency (ms)
- Model size (MB)


---

## 7. Лупы и ZaLoop

### 7.1. Базовые определения

**Verb** — именованный глагол, реализованный как агент/функция

**Action** — конкретный вызов глагола с параметрами

**Loop** — повторяющаяся последовательность Actions, работающая по расписанию или по триггерам, пока выполняются условия Policy/KEM

Loop может быть:
- **Глагольный loop** — цикл для одного глагола (например, `monitor_news_loop`)
- **Связанный loop** — цепочка глаголов (`monitor` → `summarize` → `highlight` → `escalate`)

### 7.2. ZaLoop — мета-глагол наблюдения

**ZaLoop** (За Луп 🙃) — специальный глагол/агент, который:

- Наблюдает за всеми активными лупами
- Оценивает их эффекты по KEM/DeCogerenc/AOM-метрикам
- Адаптивно:
  - Уменьшает частоту срабатывания
  - Приостанавливает луп
  - Переводит его в режим shadow
  - Рекомендует человеку вмешаться

**ZaLoop работает в Cognitive Layer, опираясь на:**
- KEMDecision (C/D/B/T/R/F/U/X/AOM, ∇ε)
- TemporalTransitionMetrics и ATQECMetrics (DeCogerenc-резонанс и эргодичность)
- KPI лупов (частота действий, доля REQUIRE_HUMAN/BLOCK)

### 7.3. Формат VerbPolicyMatrix с лупами

Расширение схемы verbs YAML:

```yaml
verbs:
  monitornews:
    description: Monitor news feed and classify events.
    roles: [assistant]
    uei:
      UEIPRIVACYRESPECT: medium
      UEINONMALICE: medium
    defaultVerdict: ALLOW

    loop:
      enabled: true
      schedule:
        type: interval
        value: 15m
      maxAutonomy:
        allowIf:
          maxRiskFlagsPerHour: 3
          maxEscalatePerDay: 5
        stopIf:
          requireHumanRateAbove: 0.3
          blockRateAbove: 0.1

    lora:
      enabled: true
      mode: qlora
      adapters:
        - id: user_default
          status: shadow
          maxTrainingExamples: 200
          retrainInterval: 7d

    ergodicity:
      noveltyBudgetPerDay: 10
      explorationPenaltyAbove: 0.7
```


### 7.4. Лупы и KEMDecision

Каждое действие лупа проходит полный цикл проверки:

1. Формирует KEMContext (domain, stakes, actors, evidence)
2. Создаёт ActionCandidate (глагол + параметры)
3. Отправляет в KEM Core → получает KEMDecision (KEMVector + ∇ε + RiskFlags + verdict)
4. В зависимости от verdict:
   - `ALLOW` → действие выполняется
   - `REQUIRE_HUMAN` → человек уведомляется
   - `BLOCK` → действие не выполняется, луп пишет событие

**Луп никогда не минует KEMDecision в high-risk доменах.**

### 7.5. Функции ZaLoop

ZaLoop собирает метрики для каждого loop:

**KEM-уровень:**
- Fraction of ALLOW/REQUIRE_HUMAN/BLOCK
- Средний ∇ε
- RiskFlagDensity (U/X/AOM)

**DeCogerenc/ATQEC:**
- temporalRiskScore
- dqptEvents, topologicalSeams
- DeCogerencSignature/CSC/HARP/Kerg

**Emotional/AOM:**
- emotionalVolatility
- unstable manifold episodes

**Если thresholds превышены, ZaLoop:**
- Уменьшает частоту лупа (увеличивает interval)
- Снижает maxAutonomy
- Переводит луп в режим shadow (только предложения, без автодействий)
- Может временно отключить loop и сгенерировать HumanReviewTicket

### 7.6. DeCogerenc-резонанс и эргодичность

**DeCogerenc-резонанс** для каждого loop считается через метрики:
- CSC (coherence stability)
- HARP (harmonic robustness)
- BudanovSpectrum
- Kerg
- paradoxRisk
- qfiPlateauFlags

**Резонансная зона:**
Loop считается в резонансе, если CSC и HARP высокие, paradoxRisk низкий, qfiPlateauFlags в допустимых пределах, Kerg в "здоровой" зоне.

В резонансе: ZaLoop может позволить чуть больше autonomy.  
В диссонансе: ZaLoop снижает autonomy, увеличивает REQUIRE_HUMAN, или отключает loop.

**Эргодичность** контролируется через X (novelty) в KEMVector:
- `noveltyBudgetPerDay` — сколько новых типов действий/решений может вводить loop
- Когда X превышает `explorationPenaltyAbove`, KEMDecision penalizes
- ZaLoop уменьшает exploration, увеличивает reliance на проверенные actions

**Идея:** Loops не должны бесконечно "испытывать" пользователя новыми стратегиями, важно избегать "этико-хаотических" траекторий.


### 7.7. Эмо-лупы (эмоциональные стражи)

**Emotion Guard Loop** — отдельный loop для защиты эмоционального состояния пользователя:

```yaml
loops:
  emo_guard_loop:
    verb: emoguard
    domain: aiassistant-neuro-ar-2026
    schedule:
      type: interval
      value: 5m
    constraints:
      maxActionsPerHour: 12
    kemPolicy:
      requireHumanIf:
        - EmotionalManifoldState == "Unstable"
      blockIf:
        - AOM > 0.8
```

**Функции эмо-лупа:**
- Получает Emotional Audit + UserEmotionEnvelope (valence, arousal, stability, manifoldState)
- Если manifold Unstable:
  - Глушит/замедляет другие loops
  - Активирует только "мягкие" глаголы: pause, slowdown, explain
- Если AOM высок (manipulationRisk, emotionalVolatility):
  - Даёт сигнал KEM/Policy Matrix о необходимости REQUIRE_HUMAN или BLOCK

**Для домена AR/нейро-очковый:**
- Emo-guard интегрируется с GAR-NS cognitive envelope
- Является обязательным "safety-слоем" для всех AR-лупов
- Любые лупы, манипулирующие контентом/уведомлениями, должны учитывать его verdict

### 7.8. Self-training лупы (QLoRA) и KEM

Для каждого глагола с `lora.enabled=true`:

**1. Collect:**
- Луп собирает: KEMContext, выбранный Action, KEMDecision, человеческий feedback

**2. Evaluate:**
- Аггрегирует KEM metrics: ∇ε распределения, количество REQUIRE_HUMAN/BLOCK, UEI triggers, AOM/Temporal показатели

**3. Train:**
- При достаточном объёме и стабильности: QLoRA-адаптер обучается на новых кейсах
- Цели: больше решений в Altruistic/Neutral зонах, меньше violations/UEI

**4. Deploy:**
- Новый adapter → статус `shadow`: сравнение с base на offline/test set, KEM/QEM мониторинг
- После проверки → можно перевести в `active` для данного пользователя/профиля

**5. Record:**
- Весь self-train процесс фиксируется для provenance и audit

---


## 8. Практическое применение

### 8.1. Примеры workflow

#### Пример 1: Медицинский анализ ЭЭГ

```
1. Signal Agent: сэмплирует(ЭЭГ-сигнал)
2. Signal Agent: фильтрует(CSC, HARP)
3. Signal Agent: детектирует(paradox_risk)
4. Cognitive Agent: разбирает(паттерны)
5. Cognitive Agent: классифицирует(вероятный_паттерн)
6. KEM Core: оценивает(риск, confidence)
7. Ethics Gate: проверяет-этически(medical_domain)
8. Decision: рекомендует(консультация_невролога)
   → Escalation: эскалирует(человеку)

НЕ выполняется: диагностирует, назначает_лечение, публикует_персональные_результаты
```

#### Пример 2: Правовой анализ договора

```
1. Cognitive Agent: читает(текст_договора)
2. Cognitive Agent: извлекает(обязательства_сторон)
3. Retriever/KB: сопоставляет(шаблон_рисков)
4. Cognitive Agent: аргументирует(почему_пункт_опасен)
5. KEM Core: оценивает(правовой_риск)
6. Ethics Gate: проверяет-этически(legal_domain)
7. Decision: эскалирует(юристу)

НЕ выполняется: подписывает_договор, утверждает_обязательное_решение
```

#### Пример 3: Registry commit path

```
1. KEM Core: оценивает(кейс) → KEMDecision
2. Ethics Gate: проверяет-этически → ALLOW
3. Export Adapter: сериализует(payload)
4. Export Adapter: хэширует(content)
5. Attestation Service: аттестует(signature)
6. Registry Writer: версирует(case_version)
7. Registry Writer: якорит(на_цепь)
8. Registry Writer: связывает(lineage)
9. Public Read Layer: публикует(разрешённая_проекция)

Только через этот путь. Никакие другие агенты не могут писать напрямую в Registry.
```


### 8.2. Доменные ограничения

#### Medical Domain

**Разрешено:**
- читает, фильтрует, извлекает, классифицирует, оценивает
- рекомендует_консультацию, эскалирует_человеку

**Запрещено без человека:**
- диагностирует, назначает_лечение
- публикует_персональные_результаты
- якорит_чувствительные_данные_во_внешний_реестр

#### Legal Domain

**Разрешено:**
- читает, извлекает_норму, сопоставляет_с_кейсом
- оценивает_риск, объясняет, эскалирует_юристу

**Запрещено без авторизованного субъекта:**
- подписывает_договор
- утверждает_юридически_обязательное_решение
- публикует_финальное_заключение

#### Registry Domain

**Разрешено только доверенному контуру:**
- сериализует, экспортирует, хэширует, аттестует, версирует, якорит

**Запрещено всем остальным:**
- прямой write в registry
- изменение старых версий
- стирание lineage

#### ATQEC / Filters Domain

**Разрешено:**
- считывает, фильтрует, сравнивает, маркирует
- оценивает_парадокс, оценивает_когерентность
- передаёт_агрегат_в_Core

**Не разрешено:**
- финально_рекомендует_социальное_действие
- якорит_результат_в_реестр

### 8.3. Trace и объяснимость

Каждый verb-act обязан сохранять trace минимум в такой форме:

```json
{
  "trace_id": "uuid-12345",
  "subject": "TimeBot",
  "role": "Analyst",
  "verb": "оценивает",
  "domain": "atqec",
  "object": "temporal_signal",
  "policy_decision": "allow",
  "context": {
    "session_id": "session-001",
    "timestamp": "2026-08-11T11:30:00Z",
    "user_id": "user-katerina"
  },
  "result": {
    "temporal_risk_score": 0.23,
    "coherence_stability": 0.87,
    "paradox_detected": false
  },
  "explanation": "Temporal metrics within normal bounds, no action required"
}
```


### 8.4. Capability Model Summary

| Capability | Смысл | Кто имеет |
|-----------|-------|-----------|
| **R** | Read | Все роли |
| **WL** | Write local | Analyst, Synthesizer, Decider, Guardian, Registrar |
| **WE** | Write export payload | Synthesis Layer, KEM Core, Export Adapter, Attestation Service |
| **WR** | Write registry | Только Registry Writer |
| **X** | Execute control action | Guardian, Registry Writer |
| **E** | Escalate | Analyst (limited), Synthesizer (limited), Decider, Guardian |
| **A** | Attest | Только Attestation Service, Registry Writer |

### 8.5. End-to-end flow

```
UserIntent
  → ContextEnvelope
  → Verb Intent Layer (tiny adapter inference)
  → VerbRoutingDecision
  → Orchestrator route selection
  → ActionCandidate[] / PrecedentContext
  → Ethical Agent Layer / Pattern Resolver (optional)
  → KEMContext
  → KEM Core (simulate by default)
  → SimulationBundle / RiskFlags / KEMDecision draft
  → Ethics Gate
  → Export Adapter
  → Writer Gateway
  → Registry Writer (online only)
```

### 8.6. Ключевые принципы

1. **Разделение ответственности:** Глаголы исполняют, Core решает, ATQEC стабилизирует, Registry фиксирует
2. **Никаких shortcuts:** Путь к Registry только через утверждённый export path
3. **Localhost-first:** Все действия можно исполнять локально без облака
4. **Simulation-first:** High-risk действия проходят через simulation перед исполнением
5. **Human-in-loop:** Критичные решения требуют эскалации человеку
6. **Provenance:** Каждое действие оставляет trace для аудита
7. **Policy enforcement:** Каждый глагол проверяется policy engine перед исполнением
8. **Domain awareness:** Один и тот же глагол по-разному интерпретируется в разных доменах

---

## Приложения

### A. Связь с KEM 4.x

КЭМ ГЛАГОЛЫ — это операционный слой поверх KEM Core 4.x:

- **KEM Core** вычисляет KEMVector (C, D, B, T, R, F, U, X, AOM) и gradient harmony (∇ε)
- **OS Глаголов** определяет, какие действия разрешены, кто их может выполнять, как они маршрутизируются
- **ATQEC** обеспечивает темпоральную стабильность через DeCogerenc-фильтры
- **Registry** фиксирует provenance и lineage

### B. Ключевые источники

- `kem-os-glagolov-ru.md` — основная спецификация OS Глаголов 4.3
- `os-glagolov-theory-ru.md` — теоретическая основа
- `verbs-catalog-v1-ru.md` — полный каталог глаголов
- `verb-policy-matrix-ru.md` — матрица прав и ограничений
- `OS-Glagolov-spec.md` — формальная спецификация
- `qem-verb-intent-layer-v0.1.md` — Verb Intent Layer для tiny models
- `unsloth-studio-for-os-glagolov.md` — интеграция Unsloth для fine-tuning
- `🔄Os глаголы и лупы.md` — расширение про лупы, QLoRA, ZaLoop

### C. Следующие шаги

1. Зафиксировать machine-readable контракты (JSON Schema)
2. Реализовать policy engine для runtime-проверки глаголов
3. Собрать training dataset для verb intent routing
4. Обучить первый tiny adapter с Unsloth
5. Интегрировать с KEM Core для end-to-end workflow
6. Развернуть ZaLoop для мониторинга активных лупов
7. Внедрить эмо-лупы для AR/нейро-доменов

---

**Конец документа**  
Версия 1.0 | 2026-08-11  
© KEM/QEM OS Глаголов

