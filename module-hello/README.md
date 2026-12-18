# module-hello

Moduł testowy ck-adlc i wzór nowego modułu. Nie ma wartości dla użytkownika: sprawdza, że rdzeń instaluje moduł,
generuje jego skill i komendę we wszystkich narzędziach i usuwa go bez śladu.

```bash
ck module add github:dbqm45/ck-adlc-modules/module-hello@module-hello/v0.1.0
```

| Co | Gdzie w module | W narzędziu |
| --- | --- | --- |
| skill `ck-greeting` | `skills/ck-greeting/SKILL.md` | `.agents/skills/ck-greeting/` (Claude: `.claude/skills/`) |
| komenda `hello` | `commands/hello.md` | `/ck:hello` (Codex `$ck:hello`, Copilot `/ck-hello`) |
