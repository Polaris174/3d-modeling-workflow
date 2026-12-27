# Test prompt / Промпт теста

[English](README.md) · [Русский](README.ru.md)

The user invoked the installed skill (`$3d-modeling-workflow`) explicitly via the Codex interface and attached the archive `Canon AE-1 - 10 references.zip`. It contained the same ten reference image bytes as Benchmark 01, despite a different ZIP hash. Local paths are omitted. / Пользователь явно вызвал установленный скилл через интерфейс Codex и приложил архив; все десять фотографий по содержимому совпали с первым тестом.

```text
Сделай реалистичную 3D-модель фотоаппарата Canon AE-1 с объективом по фотографиям из прикреплённого архива. Модель нужна для видеомонтажа. Хочу получить готовые файлы BLEND и GLB
```

The agent asked three questions before modeling. Exact user answers / Точные ответы пользователя:

```text
After Effects на ПК
4K, камера целиком на весь кадр, облёт 360°, корпус закрыт
до 10 тыс. треугольников, карты до 4к, до 40мб - для крупных планов камеры целиком
```

No instruction to generate previews or textures was in the initial request. The workflow was responsible for those choices. / В исходном промпте не были отдельно запрошены превью или текстуры. Эти решения принял скилл.
