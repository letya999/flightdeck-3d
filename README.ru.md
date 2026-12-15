# Flightdeck 3D

[English](README.md) · [Витрина](https://letya999.github.io/flightdeck-3d/) · [Скачать скилл](https://github.com/letya999/flightdeck-3d/releases/latest/download/flightdeck-3d.zip) · [Быстрый старт](#быстрый-старт) · [Как внести вклад](CONTRIBUTING.md)

Скилл для агентов, который помогает делать иллюстрированные презентации с анимацией. На выходе остаются редактируемый проект и один HTML-файл, который открывается в браузере без интернета. Можно провести зрителя через 3D-сцену, объяснить формулу на анимированной схеме или показать, как меняется интерфейс во время работы.

![Токены проходят через полупрозрачные слои модели в кадре Flightdeck](gallery/golden/layer-stack/frame.jpg)

*Кадр WebGL из [галереи](gallery/golden/layer-stack/analysis.md). Плеер также поддерживает сцены на DOM, SVG и Canvas.*

На витрине три интерактивных демо и переключатель **RU / EN**. [«Алматы и его горы»](https://letya999.github.io/flightdeck-3d/almaty/) и [«Цена паузы»](https://letya999.github.io/flightdeck-3d/sound/) доступны на русском. «Маяк для звёзд» можно посмотреть на [русском](https://letya999.github.io/flightdeck-3d/lighthouse/) и [английском](https://letya999.github.io/flightdeck-3d/en/lighthouse/). В релиз входят [готовые HTML-презентации](demo/) и [редактируемые учебные проекты](assets/examples/).

## Быстрый старт

Запустите из корня репозитория с Python 3.10 или новее.

```sh
python scripts/deck.py new presentations/demo --example attention
python scripts/deck.py build presentations/demo
```

Откройте `presentations/demo/dist/index.html` в современном браузере. **← / →** переключают сцены, **R** повторяет переход, **A** запускает автопоказ, **N** открывает заметки, **S** показывает источники, **F** включает полный экран. Нажмите **?**, чтобы увидеть все команды. Сборка и показ работают офлайн.

| [Механизм внимания](assets/examples/attention) | [Проактивный агент](assets/examples/agent) | [Разбор инцидента](assets/examples/incident) |
| --- | --- | --- |
| ![Веса внимания на тепловой карте](docs/demo/attention.jpg) | ![Учебный интерфейс очереди обращений с уведомлением агента](docs/demo/agent.jpg) | ![Схема трёх условий, которые привели к сбою](docs/demo/incident.jpg) |
| `--example attention` | `--example agent` | `--example incident` |

Команда `deck.py new` без `--example` создаёт учебный проект с трёхмерной моделью сборки. Интерфейс плеера доступен на русском и английском.

## Установка скилла

Скачайте и распакуйте `flightdeck-3d.zip`. Перенесите вложенную папку `flightdeck-3d` в каталог скиллов. Файл `SKILL.md` лежит прямо внутри неё. Вместо архива можно клонировать репозиторий в папку с таким же именем. [Архив и контрольная сумма SHA-256](https://github.com/letya999/flightdeck-3d/releases/latest)

| Агент | Каталог скиллов |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` или `.agents/skills/` в проекте |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` или `.claude/skills/` в проекте |

В Codex укажите в запросе `$flightdeck-3d`, в Claude Code вызовите `/flightdeck-3d`. Другому агенту с доступом к файлам и командной строке можно дать путь к [SKILL.md](SKILL.md). Укажите тему, аудиторию и что именно зритель должен уметь объяснить или сделать после показа.

## Своя презентация

```sh
python scripts/studio.py start "Как работает внимание" --genre lecture --depth practitioner --lang ru --into ../presentations
python scripts/studio.py status ../presentations/kak-rabotaet-vnimanie
```

`status` показывает текущий этап и нужные файлы. Скилл ведёт доклад от брифа и источников через раскадровку и пробную сборку сложной сцены к производству, репетиции и проверке. `build` собирает предварительную версию, а `release` сверяет отчёты и рецензии с конкретной сборкой.

Для сборки достаточно стандартной библиотеки Python. Для репетиции в браузере, кадров и визуальных измерений нужен Python 3.11 или новее. Дополнительные инструменты лучше поставить в виртуальное окружение.

```sh
python -m pip install -r requirements-qa.txt
python -m playwright install chromium
python scripts/studio.py doctor
python scripts/studio.py shot presentations/demo --cue 0 1.5 2
python scripts/studio.py rehearse presentations/demo
```

Можно использовать установленный Chrome, указав его путь в переменной `CHROME`. Для WebGL без видеокарты добавьте `--software`. Браузерные проверки охватывают видимость объектов, контраст, переходы, сетевые запросы, показ понятий из брифа и заданные ограничения геометрии, например контакт подошвы с поверхностью. За факты, композицию и ясность объяснения отвечают рецензенты.

## Где смотреть дальше

- [Скилл и этапы](SKILL.md) помогут собрать и проверить доклад.
- [Справочник плеера](references/runtime.md) и [инструменты 2D-сцен](references/scene-2d.md) помогут писать собственные сцены.
- В [галерее кадров](gallery/) есть примеры, приёмы и разборы неудачных решений.
- [Как внести вклад](CONTRIBUTING.md), [история изменений](CHANGELOG.md) и [безопасность](SECURITY.md).

Flightdeck распространяется по лицензии [MIT](LICENSE). Сторонние библиотеки, шрифты и материалы перечислены в [Credits](CREDITS.md). Лицензии документальных фотографий и картографических данных приведены в [атрибуции демонстрации Алматы](demo/almaty/credits.html).
