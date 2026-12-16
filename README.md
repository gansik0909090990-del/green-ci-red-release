# Зелёный CI, красный релиз

Сергей Лузгин · МИП-2 · Технология разработки ПО · 16 декабря 2026 года

## Решение о выпуске

1. Выпуск **b42d** нужно остановить. Тег v1.1.0 указывает на b42d, но отчёта для него нет. На a17c проверяли только новый формат, поэтому поломка старого осталась незамеченной.
2. Исправленный **[de853ab](https://github.com/gansik0909090990-del/green-ci-red-release/commit/de853abbb1cd2167a4223981d4878cee57668aa4)** готов к выпуску в рамках кейса. Все пять проверок прошли локально, в [чистом клоне](evidence/clean-clone.txt) и в [GitHub Actions № 1](https://github.com/gansik0909090990-del/green-ci-red-release/actions/runs/49849729213).
3. Тесты подтверждают поведение загрузчика на заданных данных. Самого опубликованного пакета с исправлением пока нет, его установка не проверялась.
4. Если v1.1.0 уже опубликован, оставляем его на b42d. Для исправления создаём новый тег **v1.1.1** на de853ab, собираем пакет из этого тега и публикуем после проверки.

## Что проверялось

В условии a17c и b42d обозначают версии из кейса. Ниже указаны реальные хеши учебного репозитория.

| Версия | Коммит | Пройдено |
| --- | --- | --- |
| Воспроизведение b42d | [`8c12f94c23177c8dfe4d98959c3a1b0e34ccf173`](https://github.com/gansik0909090990-del/green-ci-red-release/commit/8c12f94c23177c8dfe4d98959c3a1b0e34ccf173) | 3 из 5 |
| Исправление | [`de853abbb1cd2167a4223981d4878cee57668aa4`](https://github.com/gansik0909090990-del/green-ci-red-release/commit/de853abbb1cd2167a4223981d4878cee57668aa4) | 5 из 5 |
| Повтор в чистом клоне | [`de853abbb1cd2167a4223981d4878cee57668aa4`](https://github.com/gansik0909090990-del/green-ci-red-release/commit/de853abbb1cd2167a4223981d4878cee57668aa4) | 5 из 5 |

Ожидания записаны в [README](https://github.com/gansik0909090990-del/green-ci-red-release/blob/8c12f94c23177c8dfe4d98959c3a1b0e34ccf173/README.md) и [тестах](https://github.com/gansik0909090990-del/green-ci-red-release/blob/8c12f94c23177c8dfe4d98959c3a1b0e34ccf173/test_loader.py) исходного коммита до первого запуска. В [исправлении](https://github.com/gansik0909090990-del/green-ci-red-release/compare/8c12f94c23177c8dfe4d98959c3a1b0e34ccf173...de853abbb1cd2167a4223981d4878cee57668aa4) изменён только `loader.py`.

| Сценарий | Ожидание | До исправления | После исправления |
| --- | --- | --- | --- |
| Старый формат, только `startsAt` | `2026-12-16T19:30:00+03:00` | **Ошибка MISSING_TIME** | `2026-12-16T19:30:00+03:00` |
| Новый формат, только `startAt` | `2026-12-16T19:30:00+03:00` | `2026-12-16T19:30:00+03:00` | `2026-12-16T19:30:00+03:00` |
| Конфликт, `startsAt` = 19:30 и `startAt` = 20:00 | Ошибка TIME_CONFLICT | **Вернул 2026-12-16T20:00:00+03:00** | Ошибка TIME_CONFLICT |
| Нет времени, задано только `title` | Ошибка MISSING_TIME | Ошибка MISSING_TIME | Ошибка MISSING_TIME |

**Дополнительный случай.** При двух одинаковых полях обе версии вернули `2026-12-16T19:30:00+03:00` без изменения.

Загрузчик получает словарь после разбора JSON. Если заданы оба ключа, он сравнивает строки целиком. При несовпадении вызывает `ValueError("TIME_CONFLICT")`. Если нет ни одного ключа, вызывает `ValueError("MISSING_TIME")`. Тесты различают исключение и обычную строку с таким же текстом.

## Как повторить проверку из чистого клона

Понадобятся Git и Python 3.8 или новее. Устанавливать библиотеки не нужно. Локальный прогон выполнен на Python 3.12.14.
В Windows вместо `python` можно использовать `py -3`, в Linux и macOS подойдёт `python3`.

```sh
git clone https://github.com/gansik0909090990-del/green-ci-red-release.git check
cd check
git checkout --detach de853abbb1cd2167a4223981d4878cee57668aa4
git rev-parse HEAD
git status --porcelain
python -B -m unittest -v
```

Сверьте вывод `git rev-parse HEAD` с полным хешем исправления в таблице. Вывод `git status --porcelain` должен быть пустым. Команда **`python -B -m unittest -v`** запускает все пять проверок. Ожидаются `Ran 5 tests`, затем `OK` и код выхода 0.

### Как увидеть сбой и проверить исправление

В том же клоне перейдите к первому коммиту и повторите ту же команду.

```sh
git checkout --detach 8c12f94c23177c8dfe4d98959c3a1b0e34ccf173
git rev-parse HEAD
python -B -m unittest -v
```

Должны упасть именно `test_1_old` и `test_3_conflict`. Код выхода 1 здесь ожидаем. Вернитесь к версии для выпуска и проверьте список изменённых файлов.

```sh
git checkout --detach de853abbb1cd2167a4223981d4878cee57668aa4
git diff --name-only 8c12f94c23177c8dfe4d98959c3a1b0e34ccf173 HEAD
git rev-parse HEAD
python -B -m unittest -v
```

В списке изменений должен быть только `loader.py`. Для возврата к отчёту выполните `git checkout main`. Отчёт добавлен отдельным коммитом после проверки, поэтому у вершины main другой хеш.

## Доказательства

- [Первый прогон](evidence/before.txt) · [После исправления](evidence/after.txt) · [Новый клон](evidence/clean-clone.txt). В протоколах есть JSON, ожидание, фактический ответ, хеш HEAD и код выхода. В трассировках оставлены только имена файлов без локальных путей.
- Клон для повторного прогона создан из [копии истории Git](schedule.bundle) до публикации на GitHub. Его можно восстановить без сети командой `git clone schedule.bundle offline-check`. В обоих вариантах клонирования хеш проверяемого коммита одинаков.
- Во всех трёх протоколах хеш файла тестов одинаковый, `c54d326ef747df96962ad2bf7c9c59694bf8ede4`. Рабочая копия оставалась чистой до и после прогонов.
- [Сценарий CI](https://github.com/gansik0909090990-del/green-ci-red-release/blob/de853abbb1cd2167a4223981d4878cee57668aa4/.github/workflows/tests.yml) сверяет фактический HEAD с GITHUB_SHA и запускает [реальные тесты](test_loader.py) загрузчика [loader.py](loader.py). В [отчёте № 1](https://github.com/gansik0909090990-del/green-ci-red-release/actions/runs/49849729213) указан именно коммит исправления.
