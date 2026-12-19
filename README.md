# memoria-mac

Dashboard de memória que lê a máquina de quem abre o site (não um servidor): a página fala com o agente local em `http://127.0.0.1:8765/snapshot`. Design system **MATRIX** (`#0a0d12`, lime `#baf336` como sinal, Manrope + JetBrains Mono).

## Uso

```bash
curl -fsSL https://raw.githubusercontent.com/marcelinosandroni/memoryview/main/agent.py -o agent.py
python3 agent.py        # macOS / Linux   (Windows: py agent.py)
```

Depois abra https://memoryview.marcelinosandroni.com — o agente expõe só em 127.0.0.1:8765, CORS restrito às origens do site. Os insights são gerados por `/api/insights` (Vercel Function → opencode-go, `OPENCODE_GO_API_KEY` como env var do projeto na Vercel).

- `scan.py` — coleta RSS por app/grupo via `ps`, KPIs de `top`/`swapusage` → `snapshot.json`
- `insights.py` — envia o retrato ao `opencode-go` (`deepseek-v4.1-flash`) e recebe até 6 insights acionáveis (JSON)
- `build.py` — renderiza `index.html` (também copiado para `~/dev/memoryview.html`)
- `./refresh.sh` — roda os três em sequência

Chave da API: `~/.config/memoria-mac/opencode.key` (fallback `OPENCODE_GO_API_KEY` em `~/.hermes/.env`). Nunca commitar.

```bash
cd ~/dev/memoria-mac
./refresh.sh && open index.html
```

Deployed on Vercel: https://memoryview.vercel.app
