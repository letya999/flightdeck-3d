# Flightdeck 3D

**[Открыть живые демо на GitHub Pages](https://letya999.github.io/flightdeck-3d/)** · [Установка скилла](#установка-скилла) · [Скачать ZIP](https://github.com/letya999/flightdeck-3d/releases/latest/download/flightdeck-3d.zip) · [English](README.md)

Flightdeck 3D — опенсорсный скилл для интерактивных презентаций. Соберите WebGL-сцены с полётами камеры и анимацией, которая продолжается, пока вы рассказываете. Готовая презентация открывается в браузере без интернета одним HTML-файлом, а исходный проект можно редактировать.

[![Фрагмент живого демо Flightdeck. Камера приближается к мосту, Варя идёт за мотыльком, лодка пересекает бухту.](docs/demo/lighthouse-preview.gif)](https://letya999.github.io/flightdeck-3d/lighthouse/#bridge)

*Запись из WebGL-плеера [английской версии сказки](https://letya999.github.io/flightdeck-3d/en/lighthouse/#bridge). Камера спускается к мосту, а лодка оставляет след на воде, пока подходит к причалу.*

## Что можно посмотреть

| Алматы и его горы | Цена паузы | Маяк для звёзд |
| --- | --- | --- |
| [![Трёхмерный рельеф гор над Алматы](demo/media/almaty.webp)](https://letya999.github.io/flightdeck-3d/almaty/#ridge) | [![Мембрана микрофона и звуковые волны в трёхмерной студии](demo/media/sound.webp)](https://letya999.github.io/flightdeck-3d/sound/#membrane) | [![Варя встречает соседей с фонарём на каменном мосту](demo/media/lighthouse.webp)](https://letya999.github.io/flightdeck-3d/lighthouse/#return) |
| Пролетите из города к горным маршрутам. [Открыть демо](https://letya999.github.io/flightdeck-3d/almaty/) | Проследите путь ноты от молоточка рояля через микрофон и цифровой тракт. [Открыть демо](https://letya999.github.io/flightdeck-3d/sound/) | Помогите Варе вернуть свет маяка. [Русская версия](https://letya999.github.io/flightdeck-3d/lighthouse/) · [Английская версия](https://letya999.github.io/flightdeck-3d/en/lighthouse/) |

Все кадры сняты из этих демо. [Готовые HTML-файлы](demo/) входят в релиз. Плеер также поддерживает DOM, SVG и Canvas для схем и пояснений.

## Установка скилла

Flightdeck использует открытый формат [Agent Skills](https://agentskills.io/specification). Ему нужны доступ к файлам, терминал и Python. Установщик поддерживает Hermes Agent, OpenCode, Cursor, GitHub Copilot, Codex, Claude Code и другие среды. [Поддерживаемые среды и каталоги скиллов](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

Запустите команду из своего проекта и выберите агента. Для установщика нужен Node.js 22.20 или новее. [Документация установщика](https://github.com/vercel-labs/skills)

```sh
npx skills add letya999/flightdeck-3d --skill flightdeck-3d
```

Укажите `--agent hermes-agent`, чтобы сразу выбрать Hermes, или подставьте имя другого агента. Флаг `--global` установит скилл для всех ваших проектов.

Для ручной установки распакуйте [flightdeck-3d.zip](https://github.com/letya999/flightdeck-3d/releases/latest/download/flightdeck-3d.zip) и скопируйте всю папку `flightdeck-3d` в каталог скиллов вашего агента. Держите рядом `SKILL.md`, `scripts/` и `assets/`. Агенту без встроенного загрузчика можно дать путь к `flightdeck-3d/SKILL.md`, доступ к этой папке и терминалу. [Релизы и SHA-256](https://github.com/letya999/flightdeck-3d/releases/latest)

Попросите агента использовать Flightdeck 3D. Укажите тему, аудиторию и что зритель должен уметь объяснить или сделать после показа.

## Быстрый старт

Запустите из корня репозитория с Python 3.10 или новее.

```sh
python scripts/deck.py new presentations/demo --example attention
python scripts/deck.py build presentations/demo
```

Откройте `presentations/demo/dist/index.html` в современном браузере. **← / →** переключают сцены, **R** повторяет переход, **A** запускает автопоказ, **N** открывает заметки, **S** показывает источники, **F** включает полный экран. Нажмите **?**, чтобы увидеть все команды. Сборка и показ работают офлайн.

В архиве есть [редактируемые технические примеры](assets/examples/) про механизм внимания, проактивного агента и разбор инцидента. Команда `deck.py new` без `--example` создаёт англоязычный учебный проект с трёхмерной моделью сборки.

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

### Что вдохновило проект

*The Last Boring Slide* от **@fluxxrider** вдохновил Flightdeck движением камеры, управлением моментом перехода и 3D-сценами. [Оригинальная презентация](https://claude.ai/artifact/Cy2d8Vn63CnzCtonA1LSah) · [Технический разбор Сатьяджита Ганы](https://ai.satyajit.si/articles/the-last-boring-slide)
