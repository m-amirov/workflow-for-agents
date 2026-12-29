# Design Base — проектное подключение

WFA остается инженерным источником правил; Design Base — отдельная визуальная библиотека. Для нового визуального проекта [bootstrap](../../playbooks/project-bootstrap.md) включает [design-identity](../../skills/design/design-identity/SKILL.md) до разработки экранов. Для существующего проекта сохранять утверждённую DESIGN.md и project-native gates. Для backend-only не применять.

## Связь с частной библиотекой
Владелец отдельно настраивает локальный JSON вне репозитория: Windows `%LOCALAPPDATA%/DesignBase/connection.json`, Linux/macOS `$XDG_CONFIG_HOME/design-base/connection.json` (fallback `~/.config/design-base/connection.json`). Строгий формат:

```json
{"schema":1,"root":"<absolute trusted local checkout>","revision":"<40-character reviewed commit SHA>"}
```

Не коммитить файл и не передавать приватное содержимое в CI. Bridge не обращается к сети, не копирует скриншоты, не читает чужие проекты и не запускает код базы. При смене версии владелец или авторизованный агент проверяет новый SHA/содержимое и обновляет локальную связь сознательно, не автоматически.

## Проверка и установка
Для чистого нового визуального проекта существующий WFA provider:

```powershell
.\scripts\install.ps1 -Scope project -ProjectPath 'C:\work\new-project' -Skills design-identity -DryRun
.\scripts\install.ps1 -Scope project -ProjectPath 'C:\work\new-project' -Skills design-identity
```

В каталоге установленного Skill выполнить `python scripts/design_base.py`, затем с собственным проектным паспортом `python scripts/design_base.py --candidate <file>`. Шаблон внутри Skill. READY подтверждает доступ к exact pinned библиотеке; REVIEW означает сходство формализованных осей; NO_FLAG не является UX PASS; BLOCKED или NOT_CONFIGURED не притворяются проверкой. В проектном DESIGN.md сохранить только итоги и выводы, не приватные исходники и отчёт с данными.

Для будущих проектов с подключённым WFA этот шаг входит в bootstrap, но не означает, что весь Codex автоматически обнаруживает новую глобальную Skill. Проверить локальный install и фактическую активацию отдельным проектным кейсом. Никогда не изменять существующие PROJECT DESIGN.md или настройки Codex автоматически.
