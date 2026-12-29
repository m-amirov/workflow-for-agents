# Project profile: Twork automation

**Репозиторий:** https://github.com/m-amirov/task-playwright-desktop

**Назначение индекса:** методы работы с устойчивой UI-автоматизацией, журналами выполнения, классификацией и документами.

**Подключаемые central Skills:** `browser-automation`, `classification-quality`, `root-cause-debugging`, `regression-testing`, `release-verification`. `document-extraction` planned и не подключается.

**План миграции:** исследовать реальные алгоритмы и логи, извлечь проверенные шаблоны с обезличенными примерами; не переносить секреты/токены и не записывать исторические PASS без проверки.

[Профиль](profile.json) сверили с [инструкциями проекта](https://github.com/m-amirov/task-playwright-desktop/blob/7601bea8067a7f96acddbbf1bb884f2b81bda5b1/AGENTS.md), тремя локальными навыками и [Linux source gate](https://github.com/m-amirov/task-playwright-desktop/blob/7601bea8067a7f96acddbbf1bb884f2b81bda5b1/.github/workflows/source-gate.yml). Для готового PR проверяется FULL на точном SHA, после слияния отдельно проверяется AUTO на итоговой main. Сохраняются PR-only и запрет реальных задач, Complete и production sessions.

[Материалы Stage 2](../../knowledge/research/stage-2-evidence.md) привязаны к 196f99b4583555ee1b0b170115d6c613e77ce705. Статус STALE_EVIDENCE для них ожидаем. См. [историческую инвентаризацию](../../knowledge/research/project-inventory.md).
