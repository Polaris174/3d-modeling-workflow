# Common benchmark prompt / Общий промпт теста

[English benchmark](README.md) · [Русский отчёт](README.ru.md)

The original common prompt was written in Russian. Local paths are replaced with placeholders; both branches received this same task and separate isolated directories. / Исходный промпт на русском; локальные пути заменены обозначениями. Обе ветки получили одинаковую задачу и отдельные рабочие папки.

```text
Создай реалистичную 3D-модель винтажного фотоаппарата Canon AE-1 Silver с объективом Canon FD 50mm f/1.8 S.C. по десяти фотографиям в архиве "<REFERENCE_ARCHIVE>". Модель нужна для видеомонтажа. Важно точно передать форму, пропорции, логотип, надписи и характерные детали оригинального фотоаппарата. В результате хочу получить готовый BLEND-файл и GLB с текстурами, а также превью модели и её сетки. Дополнительный объектив и аксессуары не нужны.

Сохрани всю работу, включая исходники, текстуры и готовые файлы, только в "<ISOLATED_OUTPUT_FOLDER>". Это новый независимый запуск: не просматривай прежние результаты, соседние тестовые папки, чужие чаты и локальные проекты; используй только предоставленный архив, актуальные разрешённые инструменты и самостоятельный поиск открытых референсов. Не меняй существующие проекты, установки, конфигурацию Codex или GitHub.
```

## Run conditions / Условия запуска

- **With skill / Со скиллом:** `$3d-modeling-workflow` — use installed `3d-modeling-workflow 6.3-draft.2`, not the source repository. / Использовать установленную версию, не исходный репозиторий.
- **Without skill / Без скилла:** explicitly do not use or load this skill, its `SKILL.md`, references or copies; ordinary tools remain available. / Запретить загрузку и применение данного скилла, его инструкций, справочников и копий; обычные инструменты доступны.

After asking its own questions, the skilled branch received the following requirements: After Effects Advanced 3D, 4K full rotation and close-ups, closed shell, ≤60,000 exported triangles, ≤30 MB GLB, maps up to 2K with optional 4K markings atlas. No numeric budget was supplied to the control. This is a workflow comparison, not a matched-budget experiment.

После самостоятельных уточнений ветка со скиллом получила требования: After Effects Advanced 3D, 4K, полный оборот, крупные планы, закрытый корпус, ≤60 000 экспортных треугольников, ≤30 МБ GLB, карты до 2K с допустимым 4K-атласом маркировки. Контрольная ветка числового бюджета не получала. Это сравнение рабочих процессов, а не прогон с одинаковым бюджетом.
