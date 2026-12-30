# devices-service

Upravlja pametne naprave in spremlja njihovo stanje. Iz naprav periodično zajema meritve preko REST in jih zapisuje kot dogodke v NATS JetStream. Oblika dogodkov in odgovorov je v [pogodbe.md](https://github.com/rso-project-team04/project-docs/blob/main/docs/pogodbe.md).

## Lokalni zagon

Potrebna orodja: Python 3.14, Docker, lokalna gruča z NATS iz [home-energy-infra](https://github.com/rso-project-team04/home-energy-infra).

1. Okolje in paketi:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   
2. Storitev (osnovni zagon - brez zunanje baze, brez NATS):
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

Zagon z zunanjo bazo, NATS JetStreamom in simulatorjem se izvede z ukazom:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --env-file .env
   ```
Pri tem mora obstajati datoteka __.env__, ki vsebuje ustrezne okoljske spremenljivke. Za nastavitev glej odsek __Konfiguracija__.

## Konfiguracija

Za okoljske spremenljivke se lahko uporabi datoteka __.env__, ki ima nastavljene vrednosti po vrsticah, v obliki __spremenljivka=vrednost__. Lahko pa se spremenljivke nastavijo tudi ročno.

| spremenljivka | pomen | privzeto |
| --- | --- | --- |
| `DATABASE_URL` | povezava na PostgreSQL; tabele morajo biti že ustvarjene | brez: podatki v pomnilniku, izgubijo se ob ponovnem zagonu |
| `NATS_URL` | povezava na NATS JetStream | brez: storitev dogodkov ne sprejema |
| `SIM_URL` | povezava na [simulator](https://github.com/rso-project-team04/devices-sim) (simulator mora delovati) | brez: naprav se ne da upravljati ročno (poraba, vklop, izklop) |

V Helm chartu se `SIM_URL` nastavi z vrednostjo `simulator.url`, npr. `--set simulator.url=http://<naslov>:8008`. Naslov mora biti dosegljiv iz gruče.

## Testi

```bash
pip install -r requirements-dev.txt
pytest
```
