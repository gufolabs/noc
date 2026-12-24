# Написание моделей NOC

Модели данных NOC лежат в одном плоском пакете, `src/noc/models/`. В одном модуле — ровно одна модель, и реестр моделей заполняется из пакета автоматически — регистрационного шага нет.

## Выбор хранилища

* **Postgres** — для реляционных данных (профили, справочники, системное состояние). Используется `NOCModel` (Django ORM).
* **MongoDB** — для документов (логи, кэши, динамические записи). Используется `Document` mongoengine.

## Имя файла

Создайте `src/noc/models/<stem>.py`, где `<stem>` — имя класса в нижнем регистре:

* класс `MyRecord` → `myrecord.py`
* класс `AS` → `asn.py` (нижний регистр имени — ключевое слово Python, поэтому файл получает общепринятое альтернативное имя)

## Модель Postgres

```python
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.model_id.base import ModelIdMixin


class MyRecord(ModelIdMixin, NOCModel):
    class Meta:
        app_label = "main"
        db_table = "myrecord"

    _model_id = "main.MyRecord"

    name = models.CharField(max_length=256, unique=True)
```

* `ModelIdMixin` — первый базовый класс каждой конкретной модели.
* `app_label` — логическое имя приложения (не обязательно Django-
  приложение с кодом); `db_table` — имя таблицы Postgres.
* Имена таблиц плоские: имя класса в нижнем регистре, без префикса
  приложения. Если имя является зарезервированным словом PostgreSQL
  (`as`, `group`, ...), в raw-SQL-запросах его нужно взять в кавычки
  (`connection.ops.quote_name`).

## Модель MongoDB

```python
from mongoengine.document import Document
from mongoengine.fields import StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class MyNote(ModelIdMixin, Document):
    meta = {
        "collection": "mynotes",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "main.MyNote"

    name = StringField(unique=True)
```

Имена коллекций тоже плоские: без префикса `noc.` и без префикса приложения.

## Идентификатор модели

Каждая конкретная модель объявляет свой персистентный идентификатор в
атрибуте класса `_model_id`, который ставится после блока `Meta` /
`meta`. Идентификатор имеет форму `<app>.<Class>` и является ключом для
персистентных артефактов: журналов изменений, reaction rules, динамических
профилей, сохранённых ссылок. Его никогда не меняют — если класс
переименован, идентификатор сохраняет прежнее значение.

## Одна модель на модуль

Загрузчик моделей требует ровно одну модель на модуль: модуль с двумя и
более моделями роняет `RuntimeError` при построении реестра моделей. Встраиваемые подструктуры и
неперсистентные типы не держат в топ-модуле — для этого есть
подпакеты `partials/` и `types/`.

## Опциональные feature-mixins

Модель подключает системные функции добавлением миксина в список базовых
классов (после `ModelIdMixin`), все из `noc.core.model.mixins`:

* `CollectionMixin` — модель участвует в collection sync.
* `FTSMixin` — модель индексируется в полнотекстовом поиске.
* `LabelMixin` — модель может нести лейблы.
* `ResourceMixin` — модель публикует resource-строки.

## Кастомные модели

Чтобы добавить модель без изменения исходников NOC, см.
[Кастомные модели](../custom/index.ru.md#модели).

## См. также

* [Написание миграций NOC](../writing-migration-howto/index.ru.md) — изменения схемы для новой модели.
* [Custom (Расширение)](../custom/index.ru.md) — расширение NOC из кастомной директории.
