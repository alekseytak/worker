# Канон октав КЭМ (v2, 13 декабря 2026)

Единственный источник значений для всех документов, промптов и агентов. Если в каком-то файле стоит другая база или другой шаг, файл устарел. Проверка автоматическая: `python3 ~/worker/rules/check_octaves.py`.

## 1. Определение

$$\varphi = \frac{1+\sqrt{5}}{2} \approx 1.618033988749895, \qquad f_n = f_0 \cdot \varphi^{\,n-1}, \quad n = 1,\dots,8$$

$$f_0 = 1\ \text{Гц}$$

`f0` это объявленное соглашение, а не физическая константа. Шкала порядковая: значимы отношения соседних уровней, а не абсолютные герцы. Абсолютные значения выбраны так, чтобы сетка покрывала рабочий диапазон ЭЭГ от 1 до 29 Гц, и чтобы не было соблазна сослаться на резонанс планеты.

## 2. Значения

| Октава | Смысл | φ-степень | f, Гц | Полоса ЭЭГ | Модель | Роль |
|---|---|---|---|---|---|---|
| 1 | Инстинкт, выживание, рефлекс | 0 | 1.000 | delta | haiku-4.5 | разбор, извлечение, проверка формата |
| 2 | Ощущение, тон, базовый опыт | 1 | 1.618 | delta | sonnet-4.6 | первый проход ревью, пересказ, контекст |
| 3 | Представление, образ, ассоциация | 2 | 2.618 | delta | sonnet-5 | дизайн, архитектура, ассоциации |
| 4 | Правило, символ, норма | 3 | 4.236 | theta | opus-4.6 | формальные правила, политики, этический гейт |
| 5 | Абстракция, концепция, теория | 4 | 6.854 | theta | opus-4.7 | теория, математика, глубокая проверка |
| 6 | Закономерность, паттерн, система | 5 | 11.090 | alpha | opus-4.8 | паттерны, анализ данных, оптимизация |
| 7 | Целостность, интеграция, холизм | 6 | 17.944 | beta | opus-5 | координация, интеграция решений |
| 8 | Трансценденция, выход за пределы | 7 | 29.034 | beta | opus-5 + человек | эскалация человеку, суверенные решения |

Машиночитаемая копия: [`octaves.json`](octaves.json).

## 3. Статус

| Утверждение | Статус |
|---|---|
| Ряды `φⁿ` как инженерная сетка уровней | принято как соглашение |
| Прирост качества от шага φ против √2 и 3/2 | **не поддержан**, H2/H9 |
| Связь с резонансом Шумана и 7,83 Гц | **отменена**, это была метафора, а не основание |
| Октавы как вход в `KEMDecision` | запрещено, влияние на решение не доказано |
| Разложение ролей агентов по октавам | принято как рабочая маршрутизация |

Порог `0.85` и подпись «гармония» из ранних черновиков отменены: это было произвольное соглашение, а не теорема.

## 4. Правила для документов

1. Любой документ, который использует октавы, обязан брать значения из таблицы выше и ссылаться на этот файл.
2. Запрещены формулировки «базовая частота 7,83 Гц», «резонанс Шумана» как обоснование, «октавы повышают качество».
3. Если нужна физическая частота, писать единицу и источник: «1 Гц по соглашению», а не «частота Земли».
4. Октава не влияет на `KEMDecision`, `confidence` и `K_erg`. Это маршрутизация задач, не мера истины.
5. Исторические документы не переписываются задним числом. Новые значения действуют с 13.12.2026, старые утверждения помечаются как исторические.

## 5. Маршрутизация в jcode

```toml
# ~/.jcode/config.toml

[model]
profile = "octave-7"  # координатор

[model.octave-1]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "haiku-4.5"
effort = "none"

[model.octave-2]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "sonnet-4.6"
effort = "low"

[model.octave-3]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "sonnet-5"
effort = "medium"

[model.octave-4]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "opus-4.6"
effort = "medium"

[model.octave-5]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "opus-4.7"
effort = "high"

[model.octave-6]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "opus-4.8"
effort = "high"

[model.octave-7]
base_url = "https://claude-n-codex.com:8443/v1"
api_key = "${CLAUDE_N_CODEX_API_KEY}"
model = "opus-5"
effort = "xhigh"
```

```bash
jcode swarm spawn --label "parser" --model "octave-1" --effort "none" \
  --prompt "Parse git log output into structured JSON"
jcode swarm spawn --label "reviewer" --model "octave-2" --effort "low" \
  --prompt "Review code changes for obvious issues"
jcode swarm spawn --label "architect" --model "octave-3" --effort "medium" \
  --prompt "Design API for KEM verb integration"
jcode swarm spawn --label "policy-gate" --model "octave-4" --effort "medium" \
  --prompt "Verify verb execution against Verb Policy Matrix"
jcode swarm spawn --label "researcher" --model "octave-5" --effort "high" \
  --prompt "Deep research on topological data analysis methods"
jcode swarm spawn --label "pattern-finder" --model "octave-6" --effort "high" \
  --prompt "Analyze TDA betti profiles for structural patterns"
```

## 6. История

| Дата | Версия | Изменение |
|---|---|---|
| до 13.12.2026 | v1 | `f0 = 7,83 Гц`, ссылка на резонанс Шумана, порог «гармонии» 0.85 |
| 13.12.2026 | v2 | `f0 = 1 Гц` по соглашению, 7,83 отменена как якорь, октавы выведены из решений, статус гипотез зафиксирован |
