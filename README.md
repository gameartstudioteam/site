Актуализировано: 2026-12-13 19:20

# gameartstudioteam.pp.ua - сайт студии GameArtStudioTeam

Статический сайт (GitHub Pages, репо `gameartstudioteam/site`, ветка `main`, корень репо). Домен `gameartstudioteam.pp.ua` (файл `CNAME`).
Здесь живут: главная со списком игр, политики конфиденциальности всех игр студии, страницы удаления данных, `app-ads.txt` для AdMob, `sitemap.xml`.

## Как устроено

| Путь | Что | Откуда |
|---|---|---|
| `src/games.json` | Список игр (slug, название, пакет, иконка, описание, доп. страницы) | правится руками |
| `src/games/<slug>/privacy.md` | Политика игры (Markdown, English) | из шаблона `src/templates/privacy.md` |
| `src/games/<slug>/delete.md` | Как удалить данные этой игры | из шаблона `src/templates/delete.md` |
| `src/games/<slug>/terms.md` | Необязательно: условия использования (Terms of Use, отказ от ответственности, виртуальные предметы, покупки) -> `/terms/<slug>/` | из шаблона `src/templates/terms.md` |
| `src/games/<slug>/*.md` | Доп. страницы игры (например условия наград) | поле `extra_pages` в games.json |
| `src/site/home.html` | Текст главной; `{{GAMES}}` заменяется карточками игр | правится руками |
| `src/build.py` | Сборка всего сайта в корень репо | `python src/build.py` (нужен `pip install markdown`) |
| `img/<slug>.png` | Иконка игры 192x192 | иконка из листинга Play |
| `app-ads.txt` | Строки AdMob/медиации всех игр аккаунта Play | правится руками (см. ниже) |
| `index.html`, `privacy/`, `delete-data/`, `terms/`, `reward-terms/`, `404.html`, `style.css`, `sitemap.xml` | СГЕНЕРИРОВАНЫ build.py, руками не править | |

Адреса:
- главная `https://gameartstudioteam.pp.ua/`
- все политики `https://gameartstudioteam.pp.ua/privacy/`, политика игры `https://gameartstudioteam.pp.ua/privacy/<slug>/`
- удаление данных: общая `https://gameartstudioteam.pp.ua/delete-data/`, игры `https://gameartstudioteam.pp.ua/delete-data/<slug>/`

`slug` - короткое имя игры латиницей строчными, без пробелов (`viberacer`, `arrowice`). После публикации НЕ менять: на адрес ссылается Play Console.

## Как добавить игру (10-15 мин)

1. Собрать факты об игре: пакет, какие SDK реально в сборке (реклама и медиация, Firebase Analytics/Crashlytics, Tenjin, IAP, Play Games, уведомления), есть ли в игре кнопка удаления данных и окно согласия (UMP), целевой возраст, текущая форма Data safety в Play Console.
2. `src/games/<slug>/privacy.md` - скопировать `src/templates/privacy.md`, заполнить все `{{...}}`, убрать лишние SDK, удалить блок `TEMPLATE RULES`. Текст обязан совпадать с Data safety.
3. `src/games/<slug>/delete.md` - из `src/templates/delete.md` так же.
3a. Необязательно: `src/games/<slug>/terms.md` из `src/templates/terms.md` (условия использования с отказом от ответственности; Google их не требует, но они защищают при покупках и рекламе). Есть файл - появится `/terms/<slug>/` и кнопка Terms of Use в карточке игры.
4. `img/<slug>.png` - иконка игры 192x192 (из листинга Play).
5. В `src/games.json` добавить объект игры (порядок в файле = порядок на главной).
6. `python src/build.py` - скрипт падает, если нет файлов, остались `{{...}}` или повторяется slug. Открыть `index.html`, `privacy/<slug>/index.html` локально и проверить глазами.
7. Если игра использует другой AdMob-аккаунт или медиацию - дописать её строки в `app-ads.txt` (НЕ удалять чужие строки).
8. Коммит и push в `main` от аккаунта `gameartstudioteam` (см. «Доступы»). Через 1-2 минуты страница на сайте; проверить `curl -I https://gameartstudioteam.pp.ua/privacy/<slug>/` = 200.
9. Play Console игры (только по «да» пользователя): «Контент приложения» -> «Политика конфиденциальности» -> `https://gameartstudioteam.pp.ua/privacy/<slug>/`; в Data safety ссылка на удаление данных -> `https://gameartstudioteam.pp.ua/delete-data/<slug>/`. Через API этот URL не меняется - только в Console.

## Доступы

- GitHub: репо принадлежит аккаунту `gameartstudioteam`. В `gh` на машине разработчика залогинены `gameartstudioteam` и `Tramontan`: перед push `gh auth switch -u gameartstudioteam`, после - обратно `gh auth switch -u Tramontan` (им работают остальные репо).
- DNS и почта: Cloudflare, аккаунт **mailmax.fax@gmail.com** (account id `6bec66540ca65813e5f965e983bbd83d`), НЕ аккаунт CAS. MCP `cloudflare-api` (https://mcp.cloudflare.com/mcp). Записи для GitHub Pages - без прокси (DNS only).
- Регистратор домена: nic.ua (аккаунт пользователя), домен бесплатный `.pp.ua` - продлевать раз в год (до 13.12.2027), автопродление выключено.
- Почта `support@gameartstudioteam.pp.ua` - Cloudflare Email Routing, пересылка в thezzxc@gmail.com (только приём; отвечать с этого адреса нельзя без отдельного SMTP).

## app-ads.txt

Google AdMob ищет `app-ads.txt` на домене из поля «Веб-сайт разработчика» листинга Play. Поле общее для всех игр аккаунта, поэтому файл должен содержать строки всех рекламных аккаунтов и сетей медиации всех игр аккаунта. Сейчас: AdMob `pub-6639553826455103`. Перед сменой «Веб-сайта» в Play на этот домен - сверить строки с прежним сайтом.
