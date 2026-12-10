# python-lab · Т2 / Р3

Воспроизводимый мини-эксперимент по калибровке вероятностей RF для DoH. [Отчёт](REPORT.md) · [Т2](docs/research.md) · [Р3](docs/pipeline.md) · [состояние](PROGRESS.md) · [Защита](DEFENSE.md).

Windows, Python 3.12:

```powershell
py -3.12 -m pip install virtualenv
py -3.12 -m virtualenv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
nox -s build
python -m mkdocs serve
nox -s benchmark
```

Сайт собирается в `site/`; проверка `scripts/audit_site.py`. Исходные данные не изменяются сборкой. См. `LICENSE-DATA` для условий использования данных. Локальная сборка проверена; новые версии публичных площадок требуют фактической авторизации и успешной CI-доставки.

[GitHub Pages](https://hollymollyspot-dot.github.io/python-lab/) · [Actions](https://github.com/hollymollyspot-dot/python-lab/actions) (доступность прежней версии не подтверждает доставку текущей).
