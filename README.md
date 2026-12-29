# Workflow for Agents

Центральная база правил, переиспользуемых навыков (Agent Skills), инструкций, инженерных регламентов и проверенных знаний для Codex и других ИИ-агентов.

> **Статус:** Foundation / приёмка выполнена в доступной локальной среде. Knowledge Stage 2 добавил source-bound local evidence для Eskizno/Twork и независимые повторные проверки двух pilot patterns; protected GitHub main с PR/squash, физические устройства и внешние platform gates остаются отдельными статусами, а не PASS по умолчанию.

## Принцип

**Один раз выработать подход → проверить → задокументировать → переиспользовать во всех проектах.** При этом агент получает только релевантные инструкции, а не всю базу сразу.

| Раздел | Назначение |
| --- | --- |
| `rules/` | Постоянные правила качества, безопасности, коммуникации и разработки |
| `skills/` | Задачные навыки в формате `SKILL.md` с ресурсами и скриптами |
| `knowledge/` | Подтверждённые решения, ошибки, исследования, уроки |
| `playbooks/` | Повторяемые процессы: разработка, расследование, PR, релиз |
| `prompts/` | Готовые шаблоны задач для агентов |
| `agents/` | Специализированные роли с ограниченной областью ответственности |
| `tools/` и `scripts/` | Инструменты, установщик, синхронизатор и валидатор |
| `projects/` | Указатели на контекст отдельных проектов без копирования их кода |
| `evals/` | Сценарии проверки поведения навыков |
| `integrations/` | Адаптеры Codex, Claude Code и других агентов |

## Быстрый старт (Windows / PowerShell)

Из корня клонированного репозитория сначала просмотреть изменения:

```powershell
.\scripts\install.ps1 -Scope user -Skills git-workflow,root-cause-debugging -DryRun
```

Для новой установки выберите существующий внешний каталог резервных копий. Если результат содержит `UPDATE_AVAILABLE`, сначала выполните [обновление установленных навыков](scripts/README.md#upgrade).

```powershell
# После проверки плана. Родительская папка должна существовать вне HOME.
$backup = Join-Path 'D:\WFA-backups' ([guid]::NewGuid().ToString('N'))
.\scripts\install.ps1 -Scope user -Skills git-workflow,root-cause-debugging -BackupPath $backup
```

Для одного проекта используйте `-Scope project -ProjectPath 'C:\path\to\project'`. Установщик не перезаписывает существующие неменеджируемые каталоги, а синхронизатор останавливается при локальных изменениях и конфликтующих файлах. Полные инструкции и ограничения: [scripts/README.md](scripts/README.md).

Stage 8 добавляет явный user-scope набор `ceos-migrated` для 15 адаптированных
Skills из CEOS source SHA `c8cc13bd3852409be93097ee823e9cd35e512b73`. Dry-run
обязателен перед записью; legacy CEOS ownership, unmanaged Skills и локальные
изменения блокируют install/sync без удаления или перезаписи. Отчёт миграции:
[Stage 8 CEOS Skills migration](docs/migrations/2026-11-16-stage-8-ceos-skills-migration.md).

**Важно:** установка Skill сама по себе не делает Git-правило постоянно действующим. Для Codex настройте глобальный/проектный `AGENTS.md` согласно [инструкции](integrations/codex/README.md).

## Экономия токенов в Codex (opt-in)

Три нативных профиля: Luna для ограниченного исследования и простых
изменений, Sol для независимого review. Основная сессия — Sol;
простые команды выполняются напрямую. См. [установку и проверку](integrations/codex/token-saving.md).
Статическая конфигурация не доказывает экономию токенов или реальный запуск.

## Дизайн интерфейсов

Общие [правила дизайна](rules/design.md) и [процесс Interface Design](playbooks/interface-design.md) описывают работу с проверенными референсами, компонентами, одним выразительным приёмом (если нужен), выбором вариантов и единой дизайн-системой. Пять Skills находятся в `skills/design/`; `visual-audit`, `visual-qa` и `browser-qa` остаются отдельными проверками. Никакие проектные Skills или release gates автоматически не заменяются.

## Game Production Pipeline

Для создания новой игры из одного brief используйте [Game Production Pipeline G0–G7](playbooks/game-production.md) и [самодостаточное задание Codex](prompts/codex/game-production.md). Опциональный [read-only gate checker](scripts/game_production.py) проверяет структуру локального evidence record, но **не запускает разработку, не проверяет игровой опыт и не разрешает публикацию**. Универсальный pipeline не подменяет проектные правила и Ludory Release.

## Начать здесь

1. **[Полный план](docs/PLAN.md)** — цели, архитектура, каталог, модель знаний, внедрение.
2. **[Архитектура](docs/ARCHITECTURE.md)** — границы компонентов и источник истины.
3. **[Каталог навыков](docs/SKILL_CATALOG.md)** — что планируется и что уже существует.
4. **[Дорожная карта](docs/ROADMAP.md)** — три этапа, требования и критерии приёмки.
5. **[Правила ведения](docs/CONTRIBUTING.md)** — как оформлять Skill, урок и решение.
6. **[Интеграция с Codex](integrations/codex/README.md)** — как подключать навыки.
7. **[AGENTS.md](AGENTS.md)** — постоянная инструкция агентам, работающим с этим репозиторием.
8. **[План Knowledge](docs/KNOWLEDGE_PLAN.md)** — следующий этап и границы извлечения знаний.

## Схема

```text
workflow-for-agents/
├── AGENTS.md
├── rules/
├── skills/
│   ├── core/
│   ├── development/
│   ├── frontend/
│   ├── testing/
│   ├── automation/
│   ├── design/
│   ├── content/
│   ├── research/
│   └── domain/
├── knowledge/{patterns,decisions,incidents,research,lessons}/
├── playbooks/
├── prompts/{codex,analysis,templates}/
├── agents/
├── projects/
├── evals/{fixtures,cases}/
├── integrations/{codex,claude,generic}/
├── scripts/
├── tools/
└── docs/
```

Категории создаются по мере появления содержимого; пустые каталоги в Git не сохраняются. Исходный план описывает **целевую**, а не полностью внедрённую структуру.

## Начальные договорённости

- Стандарты и правила — короткие и постоянно применимые; Skills — небольшие и активируемые по необходимости.
- Единственный источник истины о текущем коде, конфигурации и тестах — репозиторий конкретного проекта.
- Не записывать гипотезы как установленные причины; все выводы сопровождаются доказательствами.
- Нельзя утверждать, что проверка/CI/релиз успешны, если они фактически не выполнены.
- **Main-first:** агент работает в `main` по умолчанию; временные ветки допускаются только при необходимости, а после успешного переноса в `main` безопасно удаляются. Если перенос заблокирован, ветка сохраняется. [Git workflow](skills/development/git-workflow/SKILL.md).
- Не хранить секреты, токены, cookies или персональные данные в публичной базе.
- Изменения этой базы должны проходить проверку и ревью перед широким распространением.

## Полезные стандарты

- [Agent Skills Specification](https://agentskills.io/specification)
- [Codex / AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- [Codex / Skills](https://developers.openai.com/codex/skills)

Лицензия и способы распространения могут быть определены отдельно.

Для новых визуальных продуктов: [Design Base integration](integrations/codex/design-base.md) — контекстный дизайн, отличие по семи осям и реальные доказательства вместо нейрослопа. Локальная библиотека при наличии используется read-only; общие правила не являются универсальной темой.
