# Barómetro Iberoamericano — metodología 2.0 (18 dic 2026)

**Estado:** corte de referencia institucional, no índice oficial de gobiernos ni certificación. Autorización de Dirección General 18/12/2026. Sustituye el piloto (conservado íntegro en `barometer-pilot-2026-12-18.json`); no se interpreta la diferencia respecto al piloto como tendencia. El índice aproxima condiciones de los países relacionadas con RSE y sostenibilidad; no mide directamente el desempeño empresarial.

## Indicadores y fuentes
| Pilar (peso) | Indicador | Fuente / corte publicado | Transformación a 0–100 |
|---|---|---|---|
| Personas (20%) | Esperanza de vida al nacer | WDI SP.DYN.LE00.IN 2024 | 100 × (x−20)/65, limitado a 0–100 |
| Personas | Escolaridad media, edad 25+ | PNUD HDR 2026, tabla 1, col. 4: 2025 o último dato disponible, nota a | 100 × x/15, limitado a 0–100 |
| Clima (25%) | Intensidad de carbono del PIB (kg CO2e/$ PPA 2021) | WDI EN.GHG.CO2.RT.GDP.PP.KD 2024 | 100 / (1+x/0,2) |
| Clima | Energía renovable (% consumo final) | WDI EG.FEC.RNEW.ZS 2021 | x, limitado 0–100 |
| Circularidad (15%) | Huella material (RMC) / PIB | UNEP/IRP 2019, PIB WDI PPA constante 2021 | 100 / (1+x/1) |
| Circularidad | Consumo material doméstico (DMC) / PIB | UNEP/IRP 2019, PIB WDI PPA constante 2021 | 100 / (1+x/1) |
| Inclusión (20%) | Participación laboral femenina/masculina (%) | WDI SL.TLF.CACT.FM.ZS, ILO estimación modelada 2025 | min(x,10000/x); 0 si x=0 |
| Inclusión | Usuarios de internet (%) | WDI IT.NET.USER.ZS 2024 | x, limitado 0–100 |
| Gobernanza (20%) | Control de corrupción | WGI GOV_WGI_CC_SC 2025 | puntuación absoluta 0–100 |
| Gobernanza | Estado de derecho | WGI GOV_WGI_RL_SC 2025 | puntuación absoluta 0–100 |

Los cortes están determinados por **observaciones comunes disponibles y verificadas**, no por el ciclo de publicación 2026. La escolaridad se toma de la edición común HDR 2026 (nota: 2025 o último disponible); no se afirma una fecha de observación idéntica cuando la fuente no la precisa. WDI declara actualización de su base 2026-12-16, no fecha individual de cada observación. La fuente IRP es el archivo de 1970–2019 publicado 30/03/2022; consulta SDG API 12.2.1/12.2.2 no devolvió ambas series completas en la extracción realizada; ello no demuestra inexistencia de datos más recientes. Se usa el archivo IRP homogéneo para ambas magnitudes y los nueve países. Circularidad es una **aproximación de eficiencia material**, no tasa de reciclaje, circularidad plena ni huella ambiental completa. DMC suma 11 categorías (incluidas salidas netas negativas), RMC las cuatro materias primas. Se multiplica toneladas × 1.000 y divide por PIB en dólares internacionales PPA constantes 2021 del mismo año. El PIB de la tabla WDI viene en millones con dos decimales; se convierte multiplicando por 1.000.000.

## Regla de cálculo y suficiencia
- Dos indicadores con igual contribución dentro de cada pilar: media aritmética de sus puntuaciones. Índice = producto de los cinco pilares elevados a sus ponderaciones, equivalentes a media geométrica ponderada. Se calcula sin redondear y se presenta a un decimal; los pilares visibles también se redondean independentemente.
- Las anclas 20 y 85 años y 15 años de escolaridad se basan en las notas técnicas HDI 2025. Las anclas 0,2 kg CO2e/$ PPA y 1 kg material/$ PPA son **decisiones normativas Empresability**: 50 puntos al nivel de ancla y disminución continua al aumentar la intensidad. No son umbrales científicos ni objetivos ODS. No se reajustan a la muestra ni se calibran para alcanzar resultados previos. Revisar sensibilidad al cambiar anclas antes de una versión posterior.
- Cobertura = número de los 10 indicadores válidos/10 × 100. 100% significa completitud de este esquema acotado, no representatividad temática, actualidad ni certidumbre. Solo se clasifica con 10/10 y cinco pilares. No se imputan ni se renormalizan pesos. Promedio aritmético no ponderado por población de países clasificados.
- Variación anual únicamente con ambos cortes íntegros y exactamente los mismos indicadores y métodos; no se compara contra piloto. No se verificó escolaridad anterior de la misma edición: `delta_yoy:null` para todos (no cero). Se preservan las observaciones previas verificadas en expediente, sin inferir variación.
- WGI es un modelo de percepciones y tiene incertidumbre; ILO, IRP y PNUD incluyen estimaciones metodológicas de sus productores oficiales. No se confunden con estimaciones internas. El índice propio no demuestra causalidad ni permite evaluar empresas. El Eje Empresability es orientación editorial, no un resultado numérico.
- Pulso Vivo: fuente específica sin documento verificable, se indica en verificación; no se atribuye publicación al proveedor ni se mezcla con el índice. Contexto global independiente intacto.

## Expediente y reproducción
- Observaciones, años, categorías, denominadores, URL y cálculo: [audit/barometer-v2-2026-12-18.json](audit/barometer-v2-2026-12-18.json)
- Reproducción offline: `python scripts/validate_snapshot_v2.py audit/barometer-v2-2026-12-18.json barometer-latest.json`.
- [Banco Mundial WDI](https://data.worldbank.org/), [WGI](https://www.worldbank.org/en/publication/worldwide-governance-indicators), [UNDP HDR 2026 tabla 1](https://hdr.undp.org/sites/default/files/2026_HDR/HDR26_Statistical_Annex_HDI_Table.pdf), [notas técnicas HDR 2025](https://hdr.undp.org/sites/default/files/2025_HDR/HDR25_Technical_Notes.pdf), [UNEP IRP archivo CC BY 4.0](https://energydata.info/en/dataset/world-unep-irp-global-material-flows-database).
- El ETL candidato en rama `audit/barometer-v2` es de solo lectura. Primera ejecución falló por timeout de World Bank; el corte usa consultas verificadas en navegador y tablas oficiales alternativas. El workflow productivo existente no cambia. No hay garantía de actualización automática de las diez series; revisión periódica y promoción manual con recálculo y validación.

## Historia conservada (metodología 1.0; solo archivo, no vigente a partir de 2.0)

# Metodología — Barómetro Iberoamericano de Responsabilidad Social y Sostenibilidad

- **Naturaleza:** Observatorio / referencia de contexto (no es un diagnóstico empresarial, certificación ni aval oficial de gobiernos u organismos multilaterales).
- **Ruta pública:** https://empresability.org/diagnosticos/barometro
- **Fuente de datos activa:** `barometer-latest.json` (publicado mediante GitHub Pages).
- **Expediente técnico:** `EA-WEB-TEC-001`.

## 1. Arquitectura de 5 pilares y ponderaciones base

El índice se organiza en cinco dimensiones con escala de 0 a 100:

1. **Desarrollo humano y bienestar (`human`):** 20 %
2. **Acción climática y límites planetarios (`climate`):** 25 %
3. **Circularidad y uso de recursos (`circularity`):** 15 %
4. **Inclusión social y financiera (`inclusion`):** 20 %
5. **Gobernanza, ética y cohesión (`governance`):** 20 %

## 2. Cálculo y agregación

- **Fórmula:** Media geométrica ponderada sobre las puntuaciones de los pilares (con piso técnico para evitar ceros absolutos), diseñada para limitar la compensación entre dimensiones (por ejemplo, que un desempeño alto en un rubro oculte rezagos graves en otro).
- **Lecturas complementarias:** Variación interanual (`Δ Anual`), porcentaje de cobertura de datos (`coverage_pct`) y eje prioritario asociado de Empresability.

## 3. Frescura, trazabilidad y zonas horarias

- **Fechas de origen (`YYYY-MM-DD`):** Representan el corte declarado por la fuente (tanto en el Pulso Vivo como en `last_source_update` por país) y se muestran sin desplazamiento por zona horaria local.
- **Corte de sincronización del feed (`meta.synced_at`):** Indica cuándo se sincronizó el paquete de datos en el observatorio, separado de la fecha/hora de consulta del visitante.
- **Pulso Vivo:** Señal de alta frecuencia para contexto inmediato; no altera el ranking ni el corte anual vigente.

## 4. Alcance piloto, limitaciones y conciliación

- **Cobertura actual:** Piloto regional con 9 países de Iberoamérica: España, Chile, Brasil, México y Colombia (corte inicial preservado), más Argentina, Perú, Costa Rica y Uruguay (Ola 1, estimación preliminar). El índice y promedio regional incluyen esas cuatro estimaciones, identificadas en cada fila.
- **Estado de conciliación:** Los valores del índice compuesto en el corte inicial se encuentran en proceso de conciliación frente al recálculo directo de la media geométrica ponderada de los 5 pilares, preservando los datos originales sin alteración hasta completar la auditoría de fuentes.

## 5. Ola 1 — incorporación preliminar (18 de diciembre de 2026)

- **Clasificación:** línea base preliminar estimada, sujeta a auditoría posterior; no representa datos nacionales oficiales ni fuentes externas cerradas. El archivo técnico `barometer-draft-wave1.json` conserva el borrador, con sus cinco pilares, variación interanual y cobertura estimadas. La fecha `last_source_update` de estos cuatro países indica el corte del borrador, no una publicación externa comprobada.
- **Conciliación:** se calcula `exp(Σ wᵢ ln(pᵢ))` con los pesos de `meta.weights` y se redondea a un decimal. Argentina 65,2; Perú 61,0; Costa Rica 72,9; Uruguay 74,1. El promedio aritmético de los nueve índices publicados es 67,9, incluyendo estimaciones.
- **Trazabilidad:** el feed activo conserva los cinco países iniciales sin cambios, identifica los cuatro nuevos con `status: "preliminary_estimate"` y declara el origen y clasificación en `meta.wave_1`. La validación matemática no equivale a una auditoría empírica de fuentes.
- **Aislamiento:** `?draft=wave1` sigue siendo una vista de borrador no oficial, no enlazada e instruida para no indexar; no es el feed activo. No debe interpretarse como control de acceso.

