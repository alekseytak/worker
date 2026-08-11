# 💰 Эконом-режим (ECO MODE)

**Дата:** 2026-08-11  
**Цель:** Минимизация расходов API при работе с роем агентов.

---

## Проблема

Прежний рой использовал **opus-4.6/4.7/4.8 с effort=high** на всех глаголах (проверять, исследовать, распознавать). Это главная статья расхода токенов. Пользователь предупредил, что лимит на сегодня почти исчерпан.

---

## Решение

1. **Два эконом-профиля** в `~/.jcode/config.toml`:
   - `[model.eco-work]` → haiku-4.5 (рутинные операции, effort=none/low)
   - `[model.eco-think]` → sonnet-5 (аналитика, effort=low/medium)

2. **Рой переведён на eco** (`buzz_swarm_init.sh`):
   - `извлекать` (O1) → `eco-work`, effort=none
   - `проверять` (O4) → `eco-think`, effort=low
   - `исследовать` (O5) → `eco-think`, effort=medium
   - `распознавать` (O6) → `eco-work`, effort=low

3. **Эскалация** в октавы opus (дорого!) только когда:
   - confidence < 0.9
   - ethical edge case
   - failed twice
