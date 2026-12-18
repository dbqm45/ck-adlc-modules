# ck-adlc-modules

Wspólne repo modułów [ck-adlc](https://github.com/dbqm45/ck-adlc) (ADR-0008). Każdy moduł to katalog
`module-<nazwa>/` z `ck-module.json`; wersje mają tagi `module-<nazwa>/vX.Y.Z`.

| Moduł | Typ | Opis |
| --- | --- | --- |
| [module-hello](module-hello/) | example | moduł testowy i wzór: skill `ck-greeting`, komenda `/ck:hello` |

## Użycie

```bash
ck module add github:dbqm45/ck-adlc-modules/module-hello@module-hello/v0.1.0
ck module update module-hello      # najnowszy tag module-hello/v*
ck module remove module-hello
```

## Nowy moduł

1. Skopiuj `module-hello/` jako `module-<nazwa>/` i zmień `ck-module.json` (`name`, `version`, `type`,
   `description`, `core`, `provides`, `permissions`).
2. Skille: `skills/ck-<nazwa>/SKILL.md` (prefiks `ck-`, `name` równe nazwie katalogu, `description` mówi,
   kiedy go użyć). Komendy: `commands/<nazwa>.md` z `description` we frontmatterze; w narzędziu `/ck:<nazwa>`.
   W treści komendy `{{args}}` to argumenty użytkownika.
3. Sprawdź: `ck module check module-<nazwa>` (manifest, struktura, audyt). To samo robi CI.
4. Wydanie: wpis w `module-<nazwa>/CHANGELOG.md`, wersja w `ck-module.json`, po merge'u tag
   `module-<nazwa>/vX.Y.Z` na commicie z tą wersją.

Zasady: rdzeń niczego z modułu nie uruchamia przy instalacji; skrypty modułu to Python stdlib albo plik binarny
zadeklarowany w manifeście; sieć i zmienne środowiskowe deklaruje `permissions` (człowiek zatwierdza je przy
`ck module add`). Audyt odrzuca moduł z instrukcjami omijającymi zasady, pobieraniem kodu z sieci do powłoki,
dostępem do kluczy i niewidocznymi znakami.
