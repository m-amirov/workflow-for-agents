# Project profile: Ludory

**Репозиторий:** https://github.com/m-amirov/ludory

**Назначение индекса:** навигация по устойчивым подходам разработки игрового фреймворка, CLI/Studio/Runtime, проверкам и релизным сценариям. Это **не** копия актуальной архитектуры Ludory.

**Подключаемые central Skills:** `codebase-exploration`, `regression-testing`, `release-verification`, `git-workflow`, `browser-qa`. `game-visual-integrity` имеет статус planned и не подключается.

**План миграции:** после изучения актуального кода/PR отобрать подтверждённые регрессионные случаи, release gates и способы проверки игровых ассетов. Не переносить неподтверждённые исторические статусы.

[Профиль](profile.json) сверили с [инструкциями проекта](https://github.com/m-amirov/ludory/blob/f95b7c765ed741f283289f4977f0eb93a55ebcd0/AGENTS.md), 13 локальными навыками и [проверками браузерного рантайма](https://github.com/m-amirov/ludory/blob/f95b7c765ed741f283289f4977f0eb93a55ebcd0/.github/workflows/runtime-browser.yml). Для изменений Core и Studio проект требует npm test, npm run check и node examples/core-session.mjs. Ограничения на изменение замороженных игр, права на материалы и приёмку платформ сохраняются. См. [историческую инвентаризацию](../../knowledge/research/project-inventory.md).
