// Independent, fail-closed UI. A preview excerpt is never accepted in production.
const DAY = 86400000;
const SOURCE_URL = "https://sites.ecmwf.int/data/climatepulse/data/series/era5_daily_series_2t_global.csv";
const isoDate = (v) => typeof v === "string" && /^\d{4}-\d{2}-\d{2}$/.test(v) && Number.isFinite(Date.parse(v)) && new Date(v).toISOString().slice(0,10) === v;
const fmtDate = (v) => new Intl.DateTimeFormat("es-MX", {dateStyle:"medium", timeZone:"UTC"}).format(new Date(v));
const fmtNum = (v) => (v > 0 ? "+" : "") + new Intl.NumberFormat("es-MX", {minimumFractionDigits:2, maximumFractionDigits:2}).format(v) + " °C";
const validNum = (v) => typeof v === "number" && Number.isFinite(v) && Math.abs(v) < 10;
const statusOK = (v) => ["final","preliminary"].includes(v);
export function signalView(d, {preview=false, now=Date.now()}={}) {
  const invalid = {state:"unavailable", message:"No hay una señal climática verificada disponible."};
  if (!d || d.schema_version !== "context_pulse_v1" ||
      d.signal_id !== "global_daily_temperature_anomaly" || d.affects_index !== false ||
      d.scope !== "global" || d.unit !== "°C" || d.baseline !== "1991–2020" ||
      d.source_url !== SOURCE_URL || !isoDate(d.observed_on) || !isoDate(d.source_updated_on) ||
      !validNum(d.value) || !validNum(d.mean_7d) || !statusOK(d.producer_status) ||
      !statusOK(d.mean_7d_status) ||
      (d.provenance !== "direct_source_fetch" && !(preview && d.provenance === "verified_source_excerpt"))) return invalid;
  const checked = Date.parse(d.retrieved_at), obs = Date.parse(d.observed_on), release = Date.parse(d.source_updated_on);
  const today = Date.parse(new Date(now).toISOString().slice(0,10));
  if (!Number.isFinite(checked) || checked > now + 60000 || obs > release || release > today) return invalid;
  if (today-obs > 7*DAY || now-checked > 7*DAY) {
    return {state:"expired", message:"Fuente no disponible; último corte: "+fmtDate(d.observed_on)+". No se muestra una cifra vencida."};
  }
  const stale = now-checked > 2*DAY || today-obs > 5*DAY;
  return {
    state: stale ? "stale" : d.producer_status,
    label: stale ? "Actualización pendiente" : d.producer_status === "preliminary" ? "Dato preliminar" : "Dato final",
    value: fmtNum(d.value), mean7d: fmtNum(d.mean_7d),
    meanStatus: d.mean_7d_status === "preliminary" ? " · sujeto a revisión" : "",
    observed: fmtDate(d.observed_on), release: fmtDate(d.source_updated_on),
    checked: new Intl.DateTimeFormat("es-MX",{dateStyle:"medium",timeStyle:"short",timeZone:"UTC"}).format(checked)+" UTC",
    year: d.observed_on.slice(0,4),
    isPreview: d.provenance === "verified_source_excerpt",
    stale
  };
}
const CSS = `
.eb-pulse{box-sizing:border-box;font-family:inherit;color:#172441;border:1px solid #d8e2ef;border-radius:16px;padding:clamp(16px,3vw,28px);background:#fff;max-width:100%;line-height:1.55}
.eb-pulse *{box-sizing:border-box}.eb-pulse h3{font-size:1.25rem;line-height:1.3;margin:0 0 .45rem;color:#062abb}.eb-pulse p{margin:.5rem 0}.eb-pulse .eb-status{font-size:.83rem;font-weight:600;color:#704600;background:#fff2d9;padding:.25rem .6rem;border-radius:6px;display:inline-block}.eb-pulse[data-state=final] .eb-status{background:#e8f3e9;color:#28562d}
.eb-pulse .eb-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:1rem 0}.eb-pulse .eb-metric{background:#f3f6fb;padding:16px;border-radius:10px;min-width:0}.eb-pulse .eb-metric strong{display:block;color:#062abb;font-size:clamp(1.45rem,4vw,2.15rem);line-height:1.2;margin:.2rem 0}.eb-pulse .eb-metric small,.eb-pulse .eb-meta{color:#48556b;font-size:.85rem}.eb-pulse .eb-question{border-left:4px solid #f29108;padding:.45rem 0 .45rem .85rem;margin:1rem 0;background:#fffaf3}.eb-pulse details{font-size:.83rem;color:#48556b}.eb-pulse summary{cursor:pointer;font-weight:600;color:#062abb}.eb-pulse a{color:#062abb;text-decoration:underline}.eb-pulse [hidden]{display:none!important}@media(max-width:520px){.eb-pulse .eb-grid{grid-template-columns:1fr}}
`;
export async function mountPulse(host, url, options={}) {
  if (!host || host.dataset.ebPulseMounted) return;
  host.dataset.ebPulseMounted = "true";
  const style = document.createElement("style");
  style.textContent = CSS;
  host.appendChild(style);
  const card = document.createElement("section");
  card.className = "eb-pulse";
  card.setAttribute("aria-label","Señal climática global");
  card.innerHTML = `<h3>Señal climática global</h3><p>Temperatura frente al promedio climático del mismo día en 1991–2020.</p>
  <p class="eb-loading" role="status" aria-live="polite">Verificando la señal climática…</p>
  <div class="eb-data" hidden>
    <span class="eb-status"></span>
    <div class="eb-grid"><div class="eb-metric">Anomalía diaria<strong class="eb-day"></strong><small class="eb-observed"></small></div><div class="eb-metric">Promedio de los últimos 7 días<strong class="eb-mean"></strong><small class="eb-meanstatus"></small></div></div>
    <p class="eb-meta"></p><p>Esta es una señal global diaria de reanálisis, independiente del índice; no mide el calentamiento anual ni el riesgo de un país o empresa.</p>
    <div class="eb-question"><strong>Una pregunta para la acción</strong><p>¿Hemos identificado qué colaboradores, comunidades y operaciones podrían verse afectados por episodios de calor, y qué evidencias locales necesitamos para anticiparnos?</p></div>
    <details><summary>Fuente y significado</summary><p>Copernicus Climate Change Service (C3S) / ECMWF, ERA5 Climate Pulse. Temperatura media del aire a 2 m frente a la climatología diaria 1991–2020. Media de siete anomalías diarias consecutivas, calculada por Empresability.</p><p>La serie preliminar puede revisarse. La Comisión Europea y ECMWF no son responsables del uso de la información Copernicus.</p><p class="eb-credit"></p><a href="https://sites.ecmwf.int/data/climatepulse/data/series/era5_daily_series_2t_global.csv" target="_blank" rel="noopener noreferrer">Consultar serie primaria</a></details>
  </div>`;
  host.appendChild(card);
  const q = (sel) => card.querySelector(sel);
  let view;
  try {
    const response = await fetch(url,{cache:"no-store",signal:AbortSignal.timeout(5000),credentials:"omit"});
    if (!response.ok) throw new Error("Feed unavailable");
    view = signalView(await response.json(),options);
  } catch {
    view = {state:"unavailable",message:"No hay una señal climática verificada disponible."};
  }
  card.dataset.state = view.state;
  if (!view.value) {q(".eb-loading").textContent = view.message; return;}
  q(".eb-loading").hidden = true;
  q(".eb-data").hidden = false;
  q(".eb-status").textContent = view.isPreview ? "Vista de prueba · "+view.label : view.label;
  q(".eb-day").textContent = view.value;
  q(".eb-observed").textContent = "Observación: "+view.observed;
  q(".eb-mean").textContent = view.mean7d;
  q(".eb-meanstatus").textContent = "Anomalía media"+view.meanStatus;
  q(".eb-meta").textContent = "Actualización de la fuente: "+view.release+" · Verificación: "+view.checked+
    (view.stale ? " · Último corte válido; actualización pendiente." : "") + (view.isPreview ? " · Extracto comprobado manualmente; automatización no activa." : "");
  q(".eb-credit").textContent = "Contiene información modificada del Copernicus Climate Change Service ("+view.year+").";
}
