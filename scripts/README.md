# Установка, обновление и проверка Skills

**Статус:** скрипты существуют и проверяются в GitHub Actions. Не путать Windows smoke-тест с проверкой фактической активации Skills в Codex.

## Требования

- PowerShell 7 или Windows PowerShell 5.1; Windows smoke-тесты находятся в `scripts/tests/Smoke.ps1`.
- Клонированная локальная копия workflow-for-agents.
- Для user scope — доступ на запись в `~/.agents/skills/`; для project scope — доступ в выбранный проект.
- Python 3.11+ требуется **только** для валидатора и Python-тестов.

## Установка

Начните из корня WFA. Примеры ниже предназначены для новой установки. При `UPDATE_AVAILABLE` перейдите к [обновлению](#upgrade).

```powershell
.\scripts\install.ps1 -Scope user -Skills git-workflow,root-cause-debugging -DryRun
# После проверки плана. Родительская папка должна существовать вне HOME.
$backup = Join-Path 'D:\WFA-backups' ([guid]::NewGuid().ToString('N'))
.\scripts\install.ps1 -Scope user -Skills git-workflow,root-cause-debugging -BackupPath $backup
```

Для Stage 8 можно явно выбрать весь source-bound набор из 15 адаптированных
Skills. Сначала выполняйте dry-run:

```powershell
.\scripts\install.ps1 -Scope user -Set ceos-migrated -DryRun
# После проверки плана. Родительская папка должна существовать вне HOME.
$backup = Join-Path 'D:\WFA-backups' ([guid]::NewGuid().ToString('N'))
.\scripts\install.ps1 -Scope user -Set ceos-migrated -BackupPath $backup
```

`-Set ceos-migrated` не устанавливает CEOS CLI, hooks, agents или глобальный
`AGENTS.md`. Если в `~/.codex/ceos/installation.json` обнаружен старый CEOS
owner для выбранного имени, команда останавливается до записи и печатает путь,
конфликт и migration plan. `-Force` отсутствует намеренно: unmanaged и
CEOS-managed файлы не перезаписываются.

Для disposable HOME в smoke/regression тестах используйте только явный
`-HomePath <temp-directory>`; без него user scope остаётся обычным `~/.agents/skills/`.

Проектная установка:

```powershell
.\scripts\install.ps1 -Scope project -ProjectPath 'C:\work\eskizno' -Skills browser-qa,visual-audit
```

Либо явно выбрать минимальный набор из проверенного профиля (не устанавливает все Skills):

```powershell
.\scripts\install.ps1 -Scope project -ProjectPath 'C:\work\eskizno' -Profile eskizno -DryRun
.\scripts\install.ps1 -Scope project -ProjectPath 'C:\work\eskizno' -Profile eskizno
.\scripts\sync.ps1 -Scope project -ProjectPath 'C:\work\eskizno' -Profile eskizno -DryRun
```

`-Profile` доступен только в project scope и нельзя совмещать с `-Skills`/`-All`. Перед **каждой** profile-install и profile-sync установщик выполняет read-only preflight: проверяет Git checkout и `origin`, exact `HEAD` против `source_sha`, целостность manifest, защищённые local Skills, коллизии имён и декларативное Git-policy уточнение. Несовпавший remote, stale SHA, отсутствующий Git checkout, повреждённый manifest или неменеджируемая коллизия дают `BLOCKED` **до записи файлов**. `-DryRun` выполняет тот же preflight, но не записывает Skills.

Для отдельной диагностики и проверки operation boundary используйте PowerShell-обёртку; `skill-install` не авторизует prototype, merge или release:

```powershell
.\scripts\profile-preflight.ps1 -Profile eskizno -ProjectPath 'C:\work\eskizno'
.\scripts\profile-preflight.ps1 -Profile dachametr -ProjectPath 'C:\work\dachametr' -Operation prototype
```

Python checker `scripts/project_profiles.py check` остаётся декларативной диагностикой для profile/AGENTS constraints; он не является заменой operational preflight установщика. Установщик по-прежнему не редактирует `AGENTS.md` и не заменяет local Skills.

`-All` устанавливает все реализованные Skills; по умолчанию нужно указать `-Skills` или `-All`, чтобы избежать случайной массовой установки.

Установщик:
- записывает навыки в **плоский** каталог `<destination>/<name>/SKILL.md`;
- создаёт `.workflow-for-agents.manifest.json` с именами, sourceRelative, версиями содержимого и SHA-256 отслеживаемых файлов;
- проверяет при чтении manifest схему, безопасные sourceRelative, наличие файлов и соответствие `sourceVersion` фактическим SHA-256; при несовпадении останавливается до записи;
- при повторной установке идентичного Skill не изменяет его;
- не перезаписывает существующий неменеджируемый каталог;
- отказывается продолжать, если управляемый Skill изменён локально или требует синхронизации.
- named set `ceos-migrated` выбирает ровно 15 Skills, перенесённых из CEOS на source SHA `c8cc13bd3852409be93097ee823e9cd35e512b73`;
- legacy CEOS manifest проверяется read-only и не удаляет backup, hooks, CLI или старый ownership.

<a id="upgrade"></a>
## Обновление и добавление навыков в глобальный HOME

`install.ps1` только добавляет навыки. Если установленные файлы совпадают с манифестом, но изменился источник, появится `UPDATE_AVAILABLE`. Сначала проверьте `sync.ps1 -DryRun` для указанных имён. Локальные правки и конфликты владения требуют отдельного разбора. Сохраните исходные файлы и манифест до обновления.

Для обновления отдельного навыка укажите его имя в `-Skills`. Ниже показан переход на **весь** каталог. Запускайте блоки по отдельности. `Summary.Ready` отражает отсутствие обнаруженных конфликтов. `Summary.ReadyForInstall` дополнительно требует, чтобы в выбранном наборе не осталось устаревших копий.

~~~powershell
$ErrorActionPreference = 'Stop'
$preflight = .\scripts\global-preflight.ps1 -All -OutputFormat Json | ConvertFrom-Json
if (-not $preflight.Summary.Ready) { throw 'Global preflight BLOCKED' }
$updates = @($preflight.Summary.UpdatesBeforeInstall)
if ($updates.Count) {
    .\scripts\sync.ps1 -Scope user -Skills $updates -DryRun
}
~~~

После проверки плана обновите только выбранные установленные навыки. Повторите проверку перед добавлением недостающих.

~~~powershell
if ($updates.Count) {
    .\scripts\sync.ps1 -Scope user -Skills $updates
}
$before = .\scripts\global-preflight.ps1 -All -OutputFormat Json | ConvertFrom-Json
if (-not $before.Summary.ReadyForInstall) { throw 'Review updates and conflicts first' }
.\scripts\install.ps1 -Scope user -All -DryRun
~~~

Для записи в реальный HOME параметр `-BackupPath` обязателен. Укажите новую папку вне HOME в уже существующем родительском каталоге. Установщик сохраняет и проверяет манифест и управляемые каталоги в состоянии непосредственно перед добавлением. Эта копия не включает предыдущее состояние до синхронизации.

~~~powershell
$backup = Join-Path 'D:\WFA-backups' ([guid]::NewGuid().ToString('N'))
.\scripts\install.ps1 -Scope user -All -BackupPath $backup
$after = .\scripts\global-preflight.ps1 -All -OutputFormat Json | ConvertFrom-Json
if (-not $after.Summary.ReadyForInstall -or
    @($after.Targets | Where-Object { $_.Status -ne 'CURRENT' }).Count) {
    throw 'Post-install verification not CURRENT; preserve backup and inspect'
}
~~~

### Переносимость установленной копии

План, установка и синхронизация используют один набор байтов. В нём общие материалы из [списка ресурсов](skill-resources.json) размещаются в `references/wfa/` внутри навыка. Ссылки на соседние навыки указывают имена для поиска в установленном наборе. Исторические источники привязаны к версии WFA. Исходные импортированные файлы сохраняются без изменений. После обновления возможна однократная смена контрольных сумм. Проверяйте список добавлений и изменений перед записью.

Установка выполняется как **add-only recoverable transaction**: staged copies,
per-file SHA-256, старый manifest, prepare/journal и rollback на обычной
ошибке. При аварийном прерывании **не перезапускать install/sync поверх**
pending transaction. Сначала проверить каталог и выполнить:

~~~powershell
.\scripts\install.ps1 -Scope user -Recover
~~~

Recovery откажется стирать изменённый после аварии файл; сохранить
журнал и backup, если результат BLOCKED. Отдельный sync использует свой
\`sync.ps1 -Recover\` и не смешивается с install recovery.

Для проверки fault-injection нужен HOME внутри system TEMP и маркер
\`.wfa-install-transaction-test-home\`; в реальном HOME это недоступно.
Файловая система не даёт атомарной многокаталожной транзакции при power loss
или одновременном вмешательстве другого процесса. Фактическое применение
на компьютере пользователя и Codex Skill activation — отдельные gates,
не подтверждённые Windows CI.

**Версия** — детерминированный SHA-256 fingerprint списка путей/хешей Skill, а не commit SHA Git. Источник берётся из текущих локальных файлов.

## Синхронизация

После обновления локальной копии центрального репозитория:

```powershell
.\scripts\sync.ps1 -Scope user -DryRun
.\scripts\sync.ps1 -Scope user
```

Можно указать `-Skills git-workflow` для выборочного обновления или `-Scope project -ProjectPath 'C:\work\eskizno'`. Если `-Skills` отсутствует, синхронизируются все зарегистрированные навыки.

Механизм:
- сравнивает сохранённые SHA-256, файлы в целевом каталоге и текущий источник;
- обновляет, добавляет и удаляет только **отслеживаемые** файлы;
- сохраняет сторонние файлы без конфликтов;
- при локальном изменении/удалении управляемого файла или коллизии нового исходного файла с локальным **останавливается до записи**;
- выполняет `-DryRun` без изменения файлов.

**Stage 9C — recoverable transaction.** Sync сначала готовит копии всех выбранных
Skill-каталогов, включая unmanaged файлы, проверяет managed SHA-256, затем
сохраняет исходный manifest и журнал. Запись происходит заменой выбранных
каталогов и manifest. При обычной ошибке выполняется автоматический rollback.
Состояние до и после проверяется fingerprint каждого полного каталога
и manifest.

При внезапном завершении процесса возможно промежуточное состояние.
В таком случае следующий install/sync (включая DryRun) блокируется, пока
не выполнено явное восстановление:

~~~powershell
.\scripts\sync.ps1 -Scope user -Recover
~~~

Используйте соответствующие -Scope/-HomePath только для нужной установки.
Recovery проверяет journal и backup, не затирает изменения после сбоя.
Если проверки не совпадают, ничего не перезаписывать: сохранить backup
и расследовать причину. Нельзя считать этот механизм физически атомарной
транзакцией на несколько путей при power loss. Гарантируется rollback при
обрабатываемых ошибках и восстанавливаемый journal после прерывания,
а не мгновенная консистентность во время аварии.

Test-only инъекции -TestFailurePoint работают **только** в каталоге
под системным TEMP, с явным -Scope user -HomePath и файлом-маркером
.wfa-sync-transaction-test-home в корне disposable HOME. Обычный HOME
и непомеченный каталог блокируются до записи. Использовать исключительно
в изолированных тестах. -Recover нельзя сочетать с -DryRun и выбором Skills.

`install.ps1` и `sync.ps1` используют отдельные журналы. Незавершённая операция блокирует обе команды до восстановления.

## Stage 10: глобальный read-only preflight

Перед обсуждением миграции глобальных Skills используйте автономный аудит:

```powershell
.\scripts\global-preflight.ps1 -Set ceos-migrated
.\scripts\global-preflight.ps1 -All
.\scripts\global-preflight.ps1 -All -OutputFormat Json
.\scripts\global-preflight.ps1 -All -HomePath 'C:\Temp\wfa-fixture' -OutputFormat Json
```

Preflight только читает `~/.agents/skills/`, `~/.codex/skills/` и связанные
manifest/ownership metadata. Он не вызывает `install.ps1`, `sync.ps1` или
`sync.ps1 -Recover`, не создаёт каталоги, временные файлы, backups или
manifest, не удаляет legacy CEOS ownership и не меняет `AGENTS.md`, hooks,
config или другие пользовательские настройки. `-HomePath` предназначен для
disposable fixture; без него аудит явно помечается как read-only аудит текущего
HOME. Если HOME недоступен, это не заменяется синтетическим PASS.

`-Set ceos-migrated` проверяет ровно 15 source-bound Skills из CEOS source
SHA `c8cc13bd3852409be93097ee823e9cd35e512b73`. `-All` читает полный каталог
Skills, фактически помеченных `implemented`, поэтому его размер не закреплён
навсегда. Отчёт содержит отдельные inventory и target rows, статус владельца,
наличие `SKILL.md`, абсолютный путь, SHA-256 `SKILL.md`, доступный content
fingerprint с областью хеширования, source/version metadata, declared functional overlaps и
backup-backed migration plan.

Статусы preflight fail-closed: `NOT_INSTALLED`, `CURRENT`,
`UPDATE_AVAILABLE`, `USER_MODIFIED`, `LEGACY_CEOS_MANAGED`,
`UNMANAGED_COLLISION`, `OWNERSHIP_UNVERIFIED`, `INVALID_MANIFEST` и
`UNSAFE_PATH`. Совпадение имени или содержимого без подтверждённого manifest
не считается владением. Symlink/junction/reparse point и path traversal не
обходятся. `READY` означает только отсутствие обнаруженных конфликтов в этом
отчёте; он не является разрешением на реальную установку или миграцию.

`Current SHA` и `Target SHA` в JSON/text table — SHA-256 `SKILL.md`.
`CurrentVersion` и `TargetVersion` — детерминированные SHA-256 fingerprints;
для managed-копии `CurrentVersion` покрывает manifest-listed files, для
unmanaged-кандидата только `SKILL.md`. `TargetVersion` покрывает подготовленный пакет
вместе с общими материалами. В строках целей границы проверки указаны в
`CurrentFingerprintScope` и `TargetFingerprintScope`. Неподтверждённый owner остаётся
`OWNERSHIP_UNVERIFIED`, даже если эти SHA совпадают.

## Валидация

```powershell
python scripts/validate.py
python -m unittest discover -s tests -v
.\scripts\tests\Smoke.ps1
.\scripts\tests\TransactionSmoke.ps1
.\scripts\tests\GlobalPreflightSmoke.ps1
.\scripts\tests\InstallTransactionSmoke.ps1
```

Проверяются имена, frontmatter, каталог, локальные ссылки и структура eval-кейсов. Тесты установки/sync используют временные проектные каталоги и проверяют конфликтные ситуации. `foundation.yml` запускает Python на Ubuntu и Windows, а также smoke-тесты на Windows PowerShell 7 и 5.1.

Smoke запускается в disposable HOME и проверяет user/project scope, 15-entry
set, manifest SHA-256, idempotency, локальные изменения, безопасный sync и
collision со старым CEOS-managed Skill. Реальные пользовательские настройки
автоматическими тестами не изменяются.

### Проверка актуальности профилей

Отдельная команда `.\scripts\tests\ProfileFreshness.ps1` сверяет четыре `source_sha`
с удалёнными ветками `main` через `git ls-remote`. Требуется доступ к репозиториям.
При `PROFILE_STALE` пересмотрите инструкции, локальные навыки и требования проекта
до смены версии. `REMOTE_MATCH` подтверждает только совпадение удалённого SHA.
Перед установкой по-прежнему проверяйте целевой каталог через `profile-preflight.ps1`.

### Повторная проверка импорта GameDev

Для внешнего источника используйте отдельную чистую копию на версии из
[`SOURCE_SHA`](import_gamedev_library.py). В Windows при создании этой копии
выключите преобразование строк для команды checkout с помощью
`git -c core.autocrlf=false checkout --detach <SHA>`. В самом WFA за точные
байты импорта отвечает [`.gitattributes`](../.gitattributes).

Запустите `python scripts/import_gamedev_library.py --root . --source <каталог> --check`.
Отсутствующий файл или расхождение с локальным маршрутом требует разбора.
Режим `--apply` добавляет недостающие файлы и обновляет каталог и примеры.
Инструкции `task-planning` и `production-art` остаются под управлением WFA.

## Ограничения интеграции

Скрипты не редактируют `AGENTS.md` пользователя или проектов. Чтобы Codex соблюдал `main-first` всегда, инструкцию нужно добавить отдельно: [интеграция Codex](../integrations/codex/README.md).

Реальная активация навыков в Codex и пользовательская установка на рабочей машине — отдельные acceptance gates.
