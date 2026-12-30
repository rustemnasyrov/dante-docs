# Документация Dante

[Открыть сайт документации](https://rustemnasyrov.github.io/dante-docs/) · [Все готовые файлы](dist/)

| Руководство | PDF | Исходник | Версия документа | Для какой версии написано |
|---|---|---|---|---|
| Панель тренажёра DC2 | [40 страниц](dist/Руководство_пользователя_DC2.pdf) | [Markdown](src/dc2/manual.md) | 1.1 · 28.10.2026 | Прошивка ESP32 0.6.10, вертикальный экран 600 × 1024 |
| Dante stats monitor | [37 страниц](dist/Руководство_Dante_stats_monitor.pdf) | [Markdown](src/stats-monitor/manual.md) | 1.3 · 04.12.2026 | Приложение 0.3.1, прошивка DC2 от 0.6.8 |

## Панель DC2

Для первой тренировки откройте [быстрый старт](https://rustemnasyrov.github.io/dante-docs/dist/Быстрый_старт.html) или распечатайте [памятку на одном листе A4](dist/Быстрый_старт.pdf).

[Интерактивная справка](https://rustemnasyrov.github.io/dante-docs/dist/Интерактивная_справка.html) позволяет изучить панель без тренажёра. Можно перейти к [карте экранов](https://rustemnasyrov.github.io/dante-docs/dist/Интерактивная_справка.html?view=map), [настройкам](https://rustemnasyrov.github.io/dante-docs/dist/Интерактивная_справка.html#options) или [первому сценарию](https://rustemnasyrov.github.io/dante-docs/dist/Интерактивная_справка.html?tour=0).

На горизонтальном дисплее DC2-H расположение элементов отличается. Версии комплектов и имитаторы обеих ориентаций доступны в [dc2-dwin](https://github.com/rustemnasyrov/dc2-dwin).

## Dante stats monitor

[Руководство тренера](dist/Руководство_Dante_stats_monitor.pdf) объясняет, как подключить тренажёры, назначить дорожки, провести гонку и разобрать тренировку. В [папке сценариев](src/stats-monitor/scripts/) хранятся тексты видеоруководств для версий 0.3.0 и 0.3.1. Исходный код приложения и прошивки находится в [njord](https://github.com/rustemnasyrov/njord).

## Где что лежит

| Папка | Содержимое |
|---|---|
| [src/dc2/](src/dc2/) | Руководство, [памятка](src/dc2/quick-start.html), [зоны экранов](src/dc2/hotspots.json) и [сценарии справки](src/dc2/tours.json) |
| [src/stats-monitor/](src/stats-monitor/) | Руководство тренера и сценарии видео |
| [src/templates/](src/templates/) | HTML-шаблон интерактивной справки |
| [data/dc2/](data/dc2/) | Фотографии, снимки экранов, иллюстрации с выносками, элементы интерфейса и расшифровки видео |
| [data/stats-monitor/](data/stats-monitor/) | Снимки экранов приложения |
| [tools/](tools/) | Скрипты сборки и обработки материалов |
| [dist/](dist/) | Готовые PDF и автономные HTML-файлы |

## Как обновить документацию

1. Измените нужный файл в [src/](src/). Добавьте иллюстрации в [data/](data/) и укажите в Markdown путь от папки руководства, например `../../data/dc2/screenshots/main.jpg`.
2. При изменении версий обновите таблицу выше и [главную страницу](index.html).
3. Из корня репозитория запустите сборку. Нужны Pandoc, Google Chrome и Python 3 с пакетами PyMuPDF и Pillow.

```sh
python3 tools/build_dist.py
```

Проверьте пять файлов в [dist/](dist/) и сохраните их в Git вместе с исходниками. PDF и HTML содержат иллюстрации и работают без интернета. GitHub Pages публикует сайт из корня ветки `main`. Подробности сборки приведены в [описании инструментов](tools/README.md).
