// Vercel serverless: recebe o snapshot da máquina do visitante e devolve insights do opencode-go.
export const config = { runtime: "nodejs20.x" };

const API = "https://opencode.ai/zen/go/v1/chat/completions";
const MODEL = process.env.MEMORYVIEW_MODEL || "deepseek-v4.1-flash";

const SYSTEM = `Voce e um engenheiro de performance. Recebe um retrato de uso de memoria de UMA maquina (RSS somado por processo, paginas compartilhadas contadas mais de uma vez). Devolva SOMENTE JSON valido, sem markdown: {"resumo":"1-2 frases sobre o estado geral","insights":[{"alvo":"nome do processo","titulo":"curto","acao":"o que fazer","comando":"comando shell concreto ou vazio","ganho_gb":numero,"risco":"baixo|medio|alto"}]}. No maximo 6 insights, ordenados por ganho_gb desc. Comandos seguros e especificos da plataforma informada. Nunca sugira matar processos do sistema critico (kernel, WindowServer, systemd, csrss). Portugues do Brasil.`;

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  const key = process.env.OPENCODE_GO_API_KEY;
  if (!key) return res.status(503).json({ error: "OPENCODE_GO_API_KEY nao configurada no projeto" });
  try {
    const snap = req.body && typeof req.body === "object" ? req.body : JSON.parse(req.body || "{}");
    const compact = {
      os: snap.os, host: snap.host, ram_total_gb: snap.total_gb, ram_usada_gb: snap.used_gb,
      ram_ociosa_gb: snap.unused_gb, swap_usado_gb: snap.swap_used, swap_total_gb: snap.swap_total,
      compressor_mb: snap.compressor_mb, wired_mb: snap.wired_mb,
      grupos: (snap.rows || []).slice(0, 12).map((r) => ({
        grupo: r.name, gb: +(r.mb / 1024).toFixed(2), processos: r.n,
        top_processos: (r.members || []).slice(0, 6).map((m) => ({ nome: m.name, gb: +(m.mb / 1024).toFixed(2), n: m.n })),
      })),
    };
    const r = await fetch(API, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${key}`,
        "User-Agent": "memoryview/1.0",
        "x-opencode-session": "memoryview-insights",
      },
      body: JSON.stringify({ model: MODEL, temperature: 0.2, messages: [
        { role: "system", content: SYSTEM },
        { role: "user", content: JSON.stringify(compact) },
      ] }),
    });
    if (!r.ok) return res.status(502).json({ error: `opencode-go HTTP ${r.status}` });
    const data = await r.json();
    const txt = data?.choices?.[0]?.message?.content || "";
    const m = txt.match(/\{[\s\S]*\}/);
    const parsed = m ? JSON.parse(m[0]) : { resumo: "", insights: [] };
    parsed.model = MODEL;
    return res.status(200).json(parsed);
  } catch (e) {
    return res.status(500).json({ error: String(e && e.message ? e.message : e) });
  }
}
