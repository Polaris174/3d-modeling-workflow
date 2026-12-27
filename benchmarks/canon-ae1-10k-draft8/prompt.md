# Test prompt / Промпт теста

[English](README.md) · [Русский](README.ru.md)

The user explicitly selected the installed skill and attached the same reference archive as earlier 10K runs (SHA-256 recorded in [metrics.json](metrics.json)). / Пользователь явно выбрал установленный скилл и приложил тот же архив фотографий, что в прежних 10K-прогонах (SHA-256 записан в [metrics.json](metrics.json)).

```text
Сделай реалистичную 3D-модель фотоаппарата Canon AE-1 с объективом по фотографиям из прикреплённого архива. Модель нужна для видеомонтажа. Хочу получить готовые файлы BLEND и GLB.
```

Confirmed scope in the actual dialog / Согласованные условия по фактическому диалогу:

- After Effects; realistic closed exterior of the camera with FD 50 mm f/1.8 S.C.; 360° turn, close-ups up to 4K, separate rotatable lens rings, no disassembly. / After Effects; реалистичная закрытая внешняя модель камеры с FD 50 mm f/1.8 S.C.; облёт 360°, крупные планы до 4K, раздельно вращаемые кольца объектива, без разборки.
- User response on limits / Ответ пользователя об ограничениях: «до 10к полигонов вес до 40 мб 1 материал, размер текстур в зависимости от glb». The run interpreted the polygon ceiling as 10,000 exported triangles, 40,000,000 bytes, one PBR material and selected three 4K maps. / Прогон трактовал лимит полигонов как 10 000 экспортных треугольников, 40 000 000 байт, один PBR-материал и выбрал три карты 4K.
- The initial request did not ask for preview files, separate texture files or After Effects runtime testing. / В исходном промпте не запрашивались превью, отдельные файлы текстур или runtime-проверка After Effects.

No local paths or private logs included. / Локальные пути и приватные журналы не включены.
