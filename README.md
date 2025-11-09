# Примитивная база данных

## Установка

### Установка зависимостей

```bash
make install
```

или

```bash
poetry install
```

### Запуск проекта

```bash
make project
```

или

```bash
poetry run project
```

## CRUD-операции

### Команды для работы с данными

- `insert into <имя_таблицы> values (<значение1>, <значение2>, ...)` - добавить запись
- `select from <имя_таблицы>` - выбрать все записи
- `select from <имя_таблицы> where <столбец> = <значение>` - выбрать записи по условию
- `update <имя_таблицы> set <столбец> = <значение> where <столбец> = <значение>` - обновить записи
- `delete from <имя_таблицы> where <столбец> = <значение>` - удалить записи

### Примеры CRUD-операций

#### Создание записи (INSERT)

```bash
>>>Введите команду: insert into users values ("Sergei", 28, true)
Запись с ID=1 успешно добавлена в таблицу "users".
```

#### Чтение записей (SELECT)

Выбрать все записи:
```bash
>>>Введите команду: select from users
+----+--------+-----+-----------+
| ID |  name  | age | is_active |
+----+--------+-----+-----------+
| 1  | Sergei | 28  |    True   |
+----+--------+-----+-----------+
```

Выбрать записи по условию:
```bash
>>>Введите команду: select from users where age = 28
+----+--------+-----+-----------+
| ID |  name  | age | is_active |
+----+--------+-----+-----------+
| 1  | Sergei | 28  |    True   |
+----+--------+-----+-----------+
```

#### Обновление записей (UPDATE)

```bash
>>>Введите команду: update users set age = 29 where name = "Sergei"
Запись с ID=1 в таблице "users" успешно обновлена.
```

#### Удаление записей (DELETE)

```bash
>>>Введите команду: delete from users where ID = 1
Запись с ID=1 успешно удалена из таблицы "users".
```


## Демонстрации

- [Asciinema: Управление таблицами](https://asciinema.org/a/b6rKI2BHE3EVoNMhXb74wCjrm)
- [Asciinema: CRUD-операции](https://asciinema.org/a/WE0IVQ2PlIEoEr83V4NBIGJYj)
