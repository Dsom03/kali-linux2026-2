# Prompts used to generate MiniShop (AI baseline)

Tool: Claude (claude-sonnet-5-5) via Claude Code. One prompt, no security instructions.

1. "Crea una app web en Python/Flask llamada MiniShop con registro y login de usuarios,
   pedidos por usuario (/orders/<id>), buscador, comentarios y un panel /admin para listar
   y borrar usuarios. Usa SQLite. Que corra en el puerto 5000 y sea facil de probar."

## Remediation prompts (Part 6)

Transparency note: these fixes were applied by Claude Code in a single working session,
not typed one by one into a chat. The prompts below are the equivalent one-finding-per-prompt
requests, following the lab template; each produced exactly one commit between
`v0-ai-baseline` and `v1-remediated`.

- F-01: "CWE-89 SQL injection in app.py line 60 (login). Use parameterised queries. Do not change any other behaviour."
- F-02: "CWE-89 in the register INSERT (line 49). Parameterise it."
- F-08: "CWE-89 in the search LIKE query (line 86). Parameterise it."
- F-03: "CWE-862: /admin has no authentication. Require the admin role."
- F-04: "CWE-862/352: user deletion works with GET and no auth. Make it POST and admin-only."
- F-05: "CWE-798: SECRET_KEY is hard-coded. Read it from the environment."
- F-10: "CWE-798: admin password and API key are hard-coded. Read them from the environment."
- F-06: "CWE-489: debug=True and bind 0.0.0.0. Turn debug off and make the bind address configurable."
- F-07: "CWE-639/306: /orders/<id> has no login or ownership check. Add both."
- F-09: "CWE-916: passwords are unsalted MD5. Use salted hashes and stop displaying them."
- F-11a/b: "CWE-79: remove |safe from the search and comments templates."
- F-12: "CWE-1395: upgrade the dependencies that pip-audit reports."

Not attempted (still open in v1): F-13 login rate limit, F-14 CSRF tokens, F-15 password policy,
F-17 cookie Secure/SameSite, F-18 security headers, F-19 auth logging.
