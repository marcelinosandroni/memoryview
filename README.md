# memoria-mac

Dashboard estático de memória do macOS, no design system **MATRIX** (surface `#0a0d12`, lime `#baf336` como sinal, Manrope + JetBrains Mono).

- `scan.py` — coleta RSS por app/grupo via `ps`, KPIs de `top`/`swapusage` → `snapshot.json`
- `insights.py` — envia o retrato ao `opencode-go` (`deepseek-v4.1-flash`) e recebe até 6 insights acionáveis (JSON)
- `build.py` — renderiza `index.html` (também copiado para `~/dev/memoria-mac.html`)
- `./refresh.sh` — roda os três em sequência

Chave da API: `~/.config/memoria-mac/opencode.key` (fallback `OPENCODE_GO_API_KEY` em `~/.hermes/.env`). Nunca commitar.

```bash
cd ~/dev/memoria-mac
./refresh.sh && open index.html
```

Deployed on Vercel: https://memoria-mac.vercel.app
