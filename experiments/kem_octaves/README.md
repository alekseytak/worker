# φ-лестница: функционал и проверка

`phi_functional.py` отвечает на два разных вопроса.

1. Можно ли записать функционал, максимум которого в φ? Да: `J(r) = min_q q·dist(q·r, ℤ)`, максимум при `r = φ`. Рациональные отношения дают `J = 0`, то есть точный резонанс. Основание — теорема Гурвица.
2. Подчиняется ли φ измеренный спектр Шумана? Нет: относительный RMS 22,5 % для φ против 1,4 % для закона `√(n(n+1))`.

```bash
python3 experiments/kem_octaves/phi_functional.py
python3 -m unittest discover -s experiments/kem_octaves -t experiments/kem_octaves -v
```

Данные мод: 7,83; 14,1; 20,3; 26,3; 32,5 Гц (Wikipedia, Schumann resonances). Разбор: `projects/KEM_OCTAVE_MECHANISM_ATTEMPT.md`.
