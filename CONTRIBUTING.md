# Contribuir a Julivert

Gràcies pel teu interès a millorar **Julivert**! Aquest projecte és obert i agraïm especialment contribucions en:

- **Evaluació i casos de prova:** nous casos normatius (pronoms febles, diacrítics, barbarismes), dialectals (valencià, balear, nord-occidental, septentrional, alguerès) o de català antic per ampliar la suite pública.
- **Revisions de dades i descontaminació:** detecció de possibles solapaments amb splits públics o millora de filtres de qualitat lingüística.
- **Documentació i crèdits:** correccions, guies de desplegament (`vLLM`, `transformers`, quantització) i noves referències bibliogràfiques o corpus oberts en català.

## Flux de treball

1. Fes un *fork* del repositori i crea una branca descriptiva (`git checkout -b fix/pronom-en`).
2. Assegura't que totes les proves locals passen abans d'obrir una Pull Request:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
3. Si toques el lloc web (`web/`), verifica la compilació estàtica:
   ```bash
   cd web && npm ci && npm run build
   ```
4. **Regla estricta de dades i privacitat:**
   - No pugis pesos binaris (`.safetensors`, `.gguf`, `.pt`) ni datasets massius al repositori Git.
   - No incloguis dades personals, claus d'API, IPs privades ni dades sintètiques sense llicència redistribuïble.
   - Tots els casos d'avaluació nous han de passar pel filtre de descontaminació (`data/decontaminate.py`).

## Llicència de les contribucions

En enviar una Pull Request, acceptes que la teva contribució es distribueixi sota la llicència **Apache 2.0** (codi) o **CC BY 4.0 / CC BY-SA 4.0** (casos d'avaluació i corpus documentats).
