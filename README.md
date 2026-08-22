# KRYSYS.HideHUDVision

Мод для **Tanki** (v1.43.0.0 и выше), скрывающий интерфейс ангара по нажатию горячей клавиши.

## Возможности

- Скрытие/показ UI ангара одной клавишей (по умолчанию **F12**)
- Выбор горячей клавиши через ModsSettingsAPI
- 3 настраиваемых компонента: верхняя панель, панель чата, маркер танка
- 8 языков интерфейса: Русский, Беларуская, Қазақша, Українська, Polski, Čeština, Deutsch, English
- Работает без ModsSettingsAPI (fallback на `BigWorld.isKeyDown`)

## Требования

- Tanki v1.актуальная версия.0.0 (RU)
- Python 2.7 (для сборки)
- [ModsSettingsAPI](https://github.com/izeberg/modssettingsapi/tree/master) v1.7.0 (опционально, но рекомендуется)

## Сборка

```powershell
.\build.ps1
```

Скрипт компилирует `mod_HideHUDVision.py` в `.pyc` и упаковывает в `.mtmod` (ZIP_STORED, без сжатия).

## Установка

Скопируйте `KRYSYS.HideHUDVision_1.0.0.mtmod` в:
```
<...\Tanki>\mods\1.актуальная версия.0.0\
```

## Структура .mtmod

```
res/scripts/client/gui/mods/mod_HideHUDVision.pyc
```

## Скриншоты

<img width="1920" height="1080" alt="shot1" src="https://github.com/user-attachments/assets/c047e332-21df-43e1-aa8d-44139ace99d6" />

<img width="1920" height="1080" alt="shot2" src="https://github.com/user-attachments/assets/899a8ea3-4195-434b-834a-2e12e43629aa" />

<img width="1920" height="1080" alt="shot3" src="https://github.com/user-attachments/assets/dd359016-2433-41c1-a91f-08036899f375" />

## Настройка

Откройте настройки игры → раздел модов (ModsSettingsAPI) → **HideHUDVision**:
- **Язык** — язык интерфейса мода
- **Горячая клавиша** — клавиша переключения UI
- **Скрывать верхнюю панель** — шапка ангарного интерфейса
- **Скрывать панель чата** — боковая панель сообщений
- **Скрывать маркер танка** — маркер текущего танка

## Технические детали

- Python 2.7 (встроенный в игру)
- UI Framework: Scaleform + Wulf
- Метод скрытия: патч методов ангара + `as_setVisible(False)` + скрытие Wulf-окон
- Метод показа: force-reload через `destroyViews(LOBBY_HANGAR)` + `LoadViewEvent`
- `settingsVersion` контролирует обновление шаблона в MSA

## Автор

**KRYSYS**

## Лицензия

MIT
