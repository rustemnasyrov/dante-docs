# Инструменты документации Dante

## Сборка

На macOS установите Pandoc, Google Chrome и пакеты Python 3 `pymupdf` и `pillow`. Из корня репозитория выполните

```sh
python3 tools/build_dist.py
```

[build_dist.py](build_dist.py) встраивает иллюстрации в [памятку](../src/dc2/quick-start.html), печатает её в PDF и запускает три скрипта ниже. Пять готовых файлов попадают в [dist/](../dist/). Сохраняйте их имена, чтобы работали ссылки на сайте.

| Скрипт | Исходники и результат |
|---|---|
| [build_help.py](build_help.py) | Объединяет [шаблон](../src/templates/help.html), [зоны экранов](../src/dc2/hotspots.json), [сценарии](../src/dc2/tours.json) и снимки DC2 в автономную справку |
| [build_manual_pdf.py](build_manual_pdf.py) | Преобразует [руководство DC2](../src/dc2/manual.md) в HTML через Pandoc и печатает в PDF через Chrome. PyMuPDF добавляет номера страниц, оглавление и закладки |
| [build_stats_monitor_pdf.py](build_stats_monitor_pdf.py) | Собирает PDF из [руководства тренера](../src/stats-monitor/manual.md) с общей вёрсткой DC2 |

[paths.py](paths.py) определяет пути от корня репозитория. Переменная окружения `CHROME` задаёт путь к исполняемому файлу браузера. По умолчанию используются Chrome и шрифты macOS.

## Подготовка иллюстраций

Для обычной сборки достаточно материалов из Git. Вспомогательные скрипты работают с [материалами DC2](../data/dc2/) и могут перезаписать иллюстрации. Запускайте их из временной рабочей папки для промежуточных кадров. В зависимости от операции нужны OpenCV, NumPy, Pillow и SciPy.

- `extract_photo.py` выравнивает фотографии из `photos/` по границам экрана. `extract_screen.py` содержит функции выравнивания перспективы.
- `grab_frames.py` и `build_screens.py` извлекают кадры из локального файла `data/dc2/videos/VID_20261021_175126.mp4`. Укажите путь к ffmpeg в переменной `FFMPEG` или добавьте его в PATH.
- `normalize.py` выравнивает кадры из рабочей папки `final_screens/` по строке состояния и сохраняет их в `data/dc2/screenshots/`.
- `annotate.py` проверяет зоны касаний и создаёт иллюстрацию с выносками в `annotated/`. `crop_ui.py` собирает элементы интерфейса в `ui/`.
- `transcribe.py` расшифровывает WAV из `data/dc2/audio/` в `data/dc2/transcripts/` с помощью mlx-whisper на Apple Silicon. Исходные видео и аудио исключены из Git.

Снимки приложения находятся в [data/stats-monitor/screenshots/](../data/stats-monitor/screenshots/). Если оба руководства используют один экран панели, ссылайтесь на файл в [data/dc2/screenshots/](../data/dc2/screenshots/).
