# Отчёт по заданию 1. Генераторы статических сайтов для публикации результатов исследований

**ИТМО · 2026**
**Варианты Т2 и Р3.** Статус на 10 декабря: эксперимент, сборка, обе публикации и контролируемая смена данных проверены.

## Цель и постановка задачи

Исследовать генераторы статических сайтов на Python как средство публикации результатов экспериментов, освоить автоматизированную воспроизводимую сборку и развёртывание средствами CI/CD, в том числе на отечественном хостинге. Создать научный сайт, сравнить шесть способов доставки результатов вычислений на страницу (Т2), реализовать конвейер данных с кэшированием, версионированием и автоматическим пересчётом (Р3). Научный вопрос: изменяет ли Beta Calibration качество вероятностного прогноза класса Malicious для Random Forest на невиданных узлах DoH? Эксперимент по мотивам собственной НИР, не система принятия решений о доступе.

## Ссылки и статус

- [Основной репозиторий](https://github.com/hollymollyspot-dot/python-lab) — доработка в main, предыдущая версия сохранена в `backup/pre-rework-2026-12-10`.
- [GitHub Pages](https://hollymollyspot-dot.github.io/python-lab/) — HTTP 200, актуальность подтверждена по commit и SHA-256.
- Helios — HTTP 200, актуальная публикация в отдельном каталоге `public_html/python-lab`. Персональный URL указан в экземпляре отчёта для сдачи; в публичном репозитории не раскрывается.
- [Workflow Actions](.github/workflows/ci.yml) — код с комментариями, три job. [Запуски Actions](https://github.com/hollymollyspot-dot/python-lab/actions).

## Ход работы — все 14 пунктов

| № | Выполнение / подтверждение |
|---:|---|
| 1 | Python 3.12.16 в Linux-окружении, pip работоспособен, Windows-команды в README; Windows отдельно не запускался. |
| 2 | virtualenv 21.17.2 установлен. |
| 3 | Создана локальная .venv, Nox создал изолированные .nox/build и .nox/benchmark через virtualenv. |
| 4 | Все версии установленных пакетов зафиксированы в requirements.txt; .gitignore исключает сборку, кэш, окружения. `pip check` успешен. |
| 5 | MkDocs 1.6.1, Material 9.5.44, семь разделов сайта. |
| 6 | `nox -s build` и строгая сборка успешны; `mkdocs serve` проверен HTTP 200 под `/python-lab/`. |
| 7 | История сохранена, коммиты и push в main подтверждены Actions. |
| 8 | Workflow выполнен, Pages опубликован через GitHub Actions. Официальный deploy использует архив и OIDC, gh-pages push — отдельную ветку готовых файлов. |
| 9 | Вход по SSH и rsync подтверждены, выделенный каталог доступен; автоматический деплой проверен. |
| 10 | Две независимые deploy-job после успешной сборки; отдельный SSH deploy-ключ и known_hosts; секреты не в Git. [Реальный успешный запуск](https://github.com/hollymollyspot-dot/python-lab/actions/runs/48631771653). |
| 11 | Отдельный SITE_URL для двух сборок, относительные directory URLs; локальный подкаталог проверен. |
| 12 | Локальный healthcheck проверил 200, строку, commit, SHA-256 данных, наличие MathML и локального поискового индекса. На обеих площадках получены HTTP 200 и локальный поисковый индекс. В локальном Chromium при блокировке всех внешних запросов найдены 4 результата поиска и 2 формулы MathML; повторный тест на обеих опубликованных площадках подтвердил по 4 результата поиска и 2 формулы, все внешние запросы заблокированы; [протокол](evidence/public-browser.json). |
| 13 | LICENSE-CODE (MIT), LICENSE-CONTENT (CC BY 4.0), LICENSE-DATA (условия CIC с атрибуцией). |
| 14 | Три контролируемые ошибки воспроизведены и устранены, логи в evidence; дополнительно повреждение кэша обнаружено. |

## Т2. Аналитическое исследование

Полная матрица шести подходов, ограничения CI (минуты/стоимость, таймауты, GPU, cache, artifact), критерии выбора стратегии и схема связи с версиями — [docs/research.md](docs/research.md). Официальные источники перечислены там. Не запускались nbconvert, MyST-NB, Quarto и Papermill — сравнение документальное, не замеры. Ручной экспорт требует дисциплины, notebook-системы связывают код и вывод, но внешние зависимости нужно учитывать отдельно; выбран Nox/Python за прозрачный контроль входов и результатов. При больших/закрытых данных, GPU, длительном вычислении — внешний запуск, immutable bundle с манифестом, хешами параметров/кода/данных/версий, проверка CI до публикации.

## Р3. Методика эксперимента и результаты

Источник: CIRA-CIC-DoHBrw-2020, 10 000 строк (по 5000 обоих классов), вторичная выборка с зафиксированной ревизией и исходным SHA-256 5d2fd9a414cf3fd6b74aa0dd7a800eb5acf3146884b52129257a4a741c9d41c3. Официальный источник позволяет распространение при цитировании DoHMeter и статьи. Псевдонимизированный CSV сохранён в репозитории и не перезаписывается сборкой, SHA-256 `1d26668371b79a2d1819872cc3f43bc476c208f790859e715b00c3a76adda3a4`. Убраны IP, порты и метки времени, 15 статистических признаков (без variance/rate/skew/coefficient of variation для сокращения избыточности). Метки не используются как признаки. Точных дубликатов столбцов среди выбранных 15 признаков и константных столбцов не найдено; [аудит исходных данных](evidence/data-audit.json). Исключено 163 строки повторяющихся по выбранным признакам, остаётся 9837; 21 пропуск, медианная импутация только из train. Групповое разбиение по внутренним узлам, без пересечения между тремя наборами:

| Набор | Строк | Узлов | Benign | Malicious |
|---|---:|---:|---:|---:|
| train | 6000 | 6 | 3078 | 2922 |
| calibration | 1808 | 3 | 867 | 941 |
| test | 2029 | 5 | 895 | 1134 |

RF (200 деревьев, min_samples_leaf=5, seed=42, n_jobs=1). Beta Calibration: p'=sigmoid(a ln(p) − b ln(1−p)+c), a,b≥0, с отсечением 10⁻⁶; оптимизация Log Loss на отдельном calibration. Метрики на одном и том же test; никаких изменений гиперпараметров по тесту. [CSV](evidence/metrics.csv), [аудит](evidence/audit.json), [манифест](evidence/experiment-manifest.json).

| Модель | Brier ↓ | Log Loss ↓ | ROC-AUC ↑ | AP ↑ | Accuracy ↑ | F1 ↑ |
|---|---:|---:|---:|---:|---:|---:|
| RF | 0.053881 | 0.189365 | 0.996050 | 0.997031 | 0.959093 | 0.964484 |
| RF + Beta | 0.021816 | 0.088227 | 0.996050 | 0.997031 | 0.973386 | 0.975914 |

![Калибровочная диаграмма](evidence/calibration.png)

![Сравнение функций потерь](evidence/scores.png)

На данном тесте снижение Brier на 0,032065 и Log Loss на 0,101138. Ранжирование практически не изменилось. Нельзя обобщать на другие сети, резолверы, prevalence или механизмы проверки доменов: классы собраны в разные периоды, внутренние узлы одноклассовые, возможен конфаундинг условий сбора. Полное происхождение строк вторичной выборки не установлено. Для внешней валидности необходимы новые независимые группы и интервалы неопределённости.

## Конвейер и измерения

Nox → SHA-256 входов → проверка кеш-манифеста → RF и Beta при промахе → CSV, Markdown, PNG, JSON → свежая версия страницы → MkDocs strict → аудит → Pages / Helios параллельно, только main. На PR и иных ветках выполняется сборка, без deploy. Два SITE_URL, единые данные и код. GitHub cache использует ключ, вычисленный заранее внутри точного Nox-окружения; скрипт проверяет ключ и хеш каждого выходного файла. Сборка не пишет исходный CSV.

Локальные измерения: одно CPU-ядро RF, Python 3.12.16, Linux, pre-installed virtualenv. `perf_counter`, 3 пары; «холодный» означает отсутствие кэша результатов, не зависимостей. [Сырые данные](evidence/benchmark.csv), [лог](evidence/benchmark.log).

| Запуск | Расчёт без кэша, с | С кэшем, с |
|---:|---:|---:|
| 1 | 1.4121 | 0.0624 |
| 2 | 1.4717 | 0.0420 |
| 3 | 1.3832 | 0.0457 |
| Среднее | 1.4223 | 0.0500 |

Ускорение этапа расчёта 28,42 раза. Контролируемое удаление каждой десятой строки из временной копии изменило хеш, CSV метрик и PNG; холодный запуск 1,3313 с, повтор 0,0433 с. После повреждения PNG кэш признан невалидным, восстановление 1,4171 с. Контролируемый вариант (9000 входных строк) дал Brier RF 0,051317, RF+Beta 0,023809; Log Loss 0,185097 и 0,095485. [CSV](evidence/demo-v2-metrics.csv), [график](evidence/demo-v2-calibration.png). Публикация изменившегося результата после push подтверждена на обеих площадках (таблица ниже).

| Запуск | Полная Nox-сборка без кэша результатов, с | С кэшем, с | Размер сайта, байт | Главная HTML, байт |
|---:|---:|---:|---:|---:|
| 1 | 5.1082 | 2.2657 | 2761918 | 16454 |
| 2 | 3.6748 | 2.3095 | 2761918 | 16454 |
| 3 | 3.4931 | 2.1843 | 2761918 | 16454 |

[Полные замеры](evidence/build-times.csv). Первый чистый Nox build, включая установку пакетов — 42 с по логу. Время внешней доставки измерено по первому и последнему timestamp лога каждой deploy-job (без очереди), отдельно — от начала шага deploy до PASS HTTP.

| Запуск / площадка | Вся job, с | Deploy → PASS HTTP, с | Результат |
|---|---:|---:|---|
| 48631771653 / Pages | 17,727 | 8,170 | 200 |
| 48631771653 / Helios | 18,063 | 14,633 | 200 |
| 48632313486 / Pages | 11,519 | 7,257 | 200 |
| 48632313486 / Helios | 32,251 | 17,590 | 200 |

В CI исходный расчёт: MISS 1,1864 с, HIT 0,0431 с (run 48630215056); strict MkDocs 0,27 и 0,21 с. Контрольный run 48632313486 — strict 0,36 и 0,33 с, job check-build 74,707 с (полное окружение, включая установку пакетов).

### Реальный push → пересчёт → два сайта

| Параметр | Основная версия | Контролируемый тест (не научный результат) |
|---|---|---|
| Коммит | `ac5f3916df3a8fed6f796411ea4da68624bc9157` | `925339b079a774ecc3a76217fd9236c3e8539d62` |
| Actions | [48631771653](https://github.com/hollymollyspot-dot/python-lab/actions/runs/48631771653) | [48632313486](https://github.com/hollymollyspot-dot/python-lab/actions/runs/48632313486) |
| Строки входа | 10000 | 9000 |
| SHA-256 CSV входа | `1d26668371b79a2d1819872cc3f43bc476c208f790859e715b00c3a76adda3a4` | `c2a493f8a2590749fbdf5643a6e0572bef68282e5b5bb4af3b9646b021976a65` |
| RF Brier | 0,053881 | 0,051317 |
| Beta Brier | 0,021816 | 0,023809 |
| RF Log Loss | 0,189365 | 0,185097 |
| Beta Log Loss | 0,088227 | 0,095485 |
| SHA-256 PNG | `4c8585e237cb95c0e41fdc884753c2c2f7245d9a91f53729eda614c1b019bb11` | `18de3471e87e04411e54606012243a5333f5dcd5d4c9c275f931079ceea5ef35` |

Независимые HTTP-запросы подтвердили точный commit и SHA-256 данных, побайтовое равенство CSV метрик и PNG между двумя площадками в каждой версии. [Исходная проверка](evidence/baseline-fixed-public.json) и [контролируемая версия](evidence/demo-public.json). Исходный вход возвращён отдельным коммитом `b4e84c9f913d57aa4664b73a21018cb509746411`: [успешный run 48632806568](https://github.com/hollymollyspot-dot/python-lab/actions/runs/48632806568). [Повторная HTTP-проверка](evidence/restored-public.json): оба сайта 200, версия данных исходная, хеши CSV метрик и PNG равны исходным побайтово.

### Скриншоты реальных проверок

![Успешная сборка и два деплоя](evidence/success-full.png)

![Контролируемая проваленная сборка, без деплоя](evidence/controlled-failure.png)

![Формулы при блокировке внешних запросов](evidence/offline-math.png)

![Поиск при блокировке внешних запросов](evidence/offline-search.png)

[Локальный браузерный протокол](evidence/offline-browser.json); [браузерный тест обоих опубликованных сайтов](evidence/public-browser.json). При проксировании в Chromium отключена валидация TLS (локальный CA не установлен); независимая HTTP-проверка HTTPS через urllib с обычной валидацией выполнена отдельно.

## Отладка: реальные контролируемые тесты

| Ошибка | Гипотеза | Проверка | Исправление |
|---|---|---|---|
| `ValueError: Unexpected label set` | Некорректная метка | Во временной копии заменили Label на Unexpected; exit 1 | Валидация множества меток, исходные данные восстановлены; проверенная сборка проходит |
| `KeyError: "['Duration'] not in index"` | Не хватает обязательного признака | Удалили Duration в копии; exit 1 | Вернуть столбец из исходного CSV, валидировать схему; сборка проходит |
| `Aborted with 1 warnings in strict mode!` | Несуществующая ссылка | NEGATIVE_TEST=1 добавил nonexistent.md в сгенерированный Markdown; exit 1 | Отключить тест; перегенерировать страницу и пройти strict |

Логи: [метка](evidence/failure-invalid-label.log), [признак](evidence/failure-missing-feature.log), [ссылка](evidence/failure-strict-link.log), [успешная сборка](evidence/nox-build.log). Непреднамеренные проблемы: SSH config/DNS в облачной среде, отсутствие бинарника Chromium, установка Chromium вернула 403; это не ошибки пользовательского сайта. Скриншоты реальных Actions-запусков приведены выше. Отдельно: [контролируемый сбой strict](https://github.com/hollymollyspot-dot/python-lab/actions/runs/48630395909) (битая ссылка, deploy пропущен); [незапланированный сбой](https://github.com/hollymollyspot-dot/python-lab/actions/runs/48630215056) — rsync успешен, но HTTP-запрос раннера 12 раз завершился `TimeoutError: The read operation timed out`. Гипотеза: сетевой маршрут раннера, а не публикация; независимые HTTP-запросы подтвердили 200 и корректный commit. Решение: запрос к публичному URL из SSH-сессии Helios, а не подмена HTTP чтением файлов. Повторный запуск успешен. В Actions остаются информационные предупреждения об устаревании Node.js 20 у закреплённых действий; текущий запуск успешен, версии следует обновлять после проверок.

## Текст конвейера

Полный YAML из проверенной версии с комментариями:

```yaml
name: Research site
on:
  push:
  pull_request:
  workflow_dispatch:
    inputs:
      demonstrate_failure:
        description: Controlled broken-link failure; never deploys
        type: boolean
        default: false
permissions:
  contents: read
concurrency:
  group: research-${{ github.ref }}
  cancel-in-progress: true
jobs:
  check-build:
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    outputs:
      data_sha: ${{ steps.version.outputs.data_sha }}
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5
        with:
          python-version: '3.12.16'
          cache: pip
      - name: Install pinned dependencies
        run: python -m pip install -r requirements.txt
      - name: Prepare the exact Nox environment before resolving the cache
        run: nox -s build --install-only
      - id: cache-key
        run: |
          key=$(.nox/build/bin/python -c 'import sys; sys.path.insert(0,"scripts"); from run_experiment import identity,key_for; print(key_for(identity()))')
          echo "key=$key" >> "$GITHUB_OUTPUT"
      # An immutable cache is restored using the actual computation environment key.
      - uses: actions/cache@0057852bfaa89a56745cba8c7296529d2fc39830 # v4
        with:
          path: .work/cache
          key: experiment-${{ steps.cache-key.outputs.key }}
      - name: Generate and strictly build Pages
        env:
          SITE_URL: ${{ vars.PAGES_URL || 'https://hollymollyspot-dot.github.io/python-lab/' }}
          NEGATIVE_TEST: ${{ inputs.demonstrate_failure && '1' || '0' }}
        run: nox -s build --no-install
      - id: version
        run: echo "data_sha=$(sha256sum data/raw/doh_flows.csv | cut -d' ' -f1)" >> "$GITHUB_OUTPUT"
      - uses: actions/upload-pages-artifact@56afc609e74202658d3ffba0e8f6dda462b719fa # v3
        with:
          path: site
      # Separate canonical URL; same result cache. No deploy credentials needed to build.
      - name: Build Helios variant
        env:
          SITE_URL: ${{ vars.HELIOS_URL }}
          SITE_DIR: .work/helios
        run: |
          if [ -z "$SITE_URL" ]; then echo 'HELIOS_URL not set; build preview only'; export SITE_URL='https://example.invalid/python-lab/'; fi
          nox -s build --no-install
      - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
        with:
          name: helios-site
          path: .work/helios
          retention-days: 7
      - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
        with:
          name: experiment-results
          path: docs/generated/
          retention-days: 7
  deploy-pages:
    needs: check-build
    if: github.ref == 'refs/heads/main' && github.event_name != 'pull_request'
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    permissions:
      pages: write
      id-token: write
      contents: read
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          persist-credentials: false
      - uses: actions/configure-pages@983d7736d9b0ae728b81ab479565c72886d7745b # v5
      - id: deployment
        uses: actions/deploy-pages@d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e # v4
      - run: python3 scripts/healthcheck.py '${{ steps.deployment.outputs.page_url }}' "$GITHUB_SHA" '${{ needs.check-build.outputs.data_sha }}'
  deploy-helios:
    needs: check-build
    if: github.ref == 'refs/heads/main' && github.event_name != 'pull_request'
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    environment: helios
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          persist-credentials: false
      - uses: actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093 # v4
        with:
          name: helios-site
          path: .work/helios
      - name: SSH delivery and verification
        env:
          HELIOS_HOST: ${{ vars.HELIOS_HOST }}
          HELIOS_PORT: ${{ vars.HELIOS_PORT }}
          HELIOS_USER: ${{ vars.HELIOS_USER }}
          HELIOS_DIR: ${{ vars.HELIOS_DIR }}
          HELIOS_URL: ${{ vars.HELIOS_URL }}
          DEPLOY_KEY: ${{ secrets.HELIOS_SSH_KEY }}
          KNOWN_HOSTS: ${{ secrets.HELIOS_KNOWN_HOSTS }}
          EXPECTED_DATA: ${{ needs.check-build.outputs.data_sha }}
        run: |
          bash scripts/deploy_helios.sh .work/helios

```

## Вывод и источники

Рекомендован Python + virtualenv + Nox + MkDocs Material + GitHub Actions для малых CPU-исследований, где входные данные доступны и детерминированы. Отдельный вычислительный запуск предпочтительнее при закрытых данных, дорогом GPU, больших объёмах/таймаутах. Ограничения эксперимента изложены выше. Источники: [официальный CIC и научная статья, DoHMeter и Beta Calibration](docs/sources.md), [официальная документация шести подходов, CI и Pages](docs/research.md). NIR: «Разработка метода динамического включения веб-ресурсов в “белые списки” по результатам анализа трафика», 2026, предоставлена автором, полная работа не публикуется. Чужой пример использован только как ориентир структуры, не источник научных значений или измерений.
