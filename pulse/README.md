# Primera ampliación del Pulso Vivo — candidato, no publicado

**Destino:** proyecto Empresability Hub, página existente `/diagnosticos/barometro`. No cambiar nombre, SEO, URL, ranking, metodología, navegación, contexto global de temperatura y población ni modo histórico. El dato de contexto sirve para decisiones responsables, no como diagnóstico empresarial.

## Qué aporta

Una anomalía diaria global de temperatura del aire frente a la climatología del mismo día (1991–2020) y el promedio de las últimas siete anomalías diarias consecutivas. C3S/ECMWF, ERA5 Climate Pulse. Distinguir observación, actualización de la fuente y verificación de ingestión. El estado preliminar es del productor, no una estimación Empresability. No comparar con el límite anual del Acuerdo de París. La pregunta para la acción es editorial y no constituye evaluación local.

## Pruebas

```sh
python -m unittest discover -s pulse -v
node pulse/test-card.mjs
python -m http.server 8000
# Abrir http://localhost:8000/pulse/preview.html
```

Vista de prueba, noindex: muestra el extracto de siete días comprobado en la publicación C3S del 22/12/2026, etiquetado como tal. No se admite en producción. El hash del extracto no es el del CSV completo.

La descarga real y validación completa se prueban con `python pulse/refresh.py --output /tmp/pulse-latest.json`. El workflow de prueba se dispara solo en esta rama, tiene acceso de lectura y no publica ni escribe ningún archivo del ranking. Rechaza fuente incompleta, cambio de columnas, valores no finitos, fechas futuras, filas duplicadas, estados desconocidos y ventana incompleta. La escritura del JSON de contexto es atómica. No hay programación automática ni feed de producción aún.

## Integración futura

1. Confirmar la prueba directa en Actions; proporcionar a la web el pequeño JSON validado por una ruta independiente. Definir cadencia (diaria, tras actualización de la fuente), un único escritor, permisos mínimos y prueba de CORS/caché/timeout. No usar ni modificar `PULSE_SOURCE_URL` ni `update-barometer.yml`.
2. En el proyecto **Empresability Hub**, conservar el contenedor de Pulso Vivo, montar esta ficha debajo de la banda actual, con el texto existente de señal en verificación reemplazado solo tras pasar todas las pruebas. Importar el módulo desde una ubicación de producción aprobada y pasar la URL del JSON validado (no `preview-data.json`; no enlaces a GitHub en la vista principal). Si la página usa framework, montar desde su ciclo de vida y conservar estilos encapsulados.
3. Contrato: `mountPulse(hostElement, validatedFeedUrl)`, sin `preview:true` en producción. No montar en `?draft=wave1`. El fetch tiene un límite de 5 s y no bloquea el ranking. Si no hay dato válido, no muestra cifras. Si supera 48 h desde la verificación o cinco días desde observación, muestra actualización pendiente; después de siete días oculta la cifra. La tarjeta no modifica el ranking ni el SEO.
4. Probar primero en vista privada: escritorio/móvil, datos exactos, preliminar/final, falla del feed, caducidad, accesibilidad, ausencia de errores de consola, nueve países, promedio 61,7, estimaciones existentes, SEO y modo histórico. Desplegar únicamente tras autorización y comprobación de diff. Reversión: retirar montaje de la ficha; el índice y sus workflows no se alteran.
5. Tras publicación: comprobar URL pública, fuente, fecha, hash, Actions, consola y trazabilidad; documentar evidencia. No confundir prueba local o rama candidata con publicación.

## Atribución

Contiene información modificada del Copernicus Climate Change Service (2026), cálculo de siete días por Empresability. La Comisión Europea y ECMWF no son responsables del uso de la información Copernicus. [Serie primaria](https://sites.ecmwf.int/data/climatepulse/data/series/era5_daily_series_2t_global.csv). [Licencia](https://ewds.climate.copernicus.eu/licences/licence-to-use-copernicus-products).
