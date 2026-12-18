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

- **Cobertura actual:** Piloto regional con 5 países de Iberoamérica (España, Chile, Brasil, México y Colombia). El alcance mundial se ampliará conforme la fuente incorpore otras regiones.
- **Estado de conciliación:** Los valores del índice compuesto en el corte inicial se encuentran en proceso de conciliación frente al recálculo directo de la media geométrica ponderada de los 5 pilares, preservando los datos originales sin alteración hasta completar la auditoría de fuentes.
