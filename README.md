# Panda 169 Simulator

Simulatore didattico di meccanica: **una sola auto, la Fiat Panda (169) 1.2 8v**, da smontare, rimontare e diagnosticare pezzo per pezzo.

I pezzi nascono da script Blender in misure reali. Il gioco è in Godot 4.6.

![Ruota montata](docs/img/ruota_ant_montata.png)
![Freno, gamba e semiasse](docs/img/sospensione_ant_montata.png)
![Montante tolto: semiasse, braccio e sterzo](docs/img/avantreno_montante_tolto.png)
![Freno posteriore a tamburo aperto](docs/img/post_ganasce.png)
![Sospensione posteriore](docs/img/assale_montato.png)
![Sterzo completo](docs/img/sterzo_sinistra.png)
![Impianto freni](docs/img/freni_pedale.png)
![Motore nell'auto](docs/img/motore_auto.png)
![Motore in trasparenza](docs/img/motore_dentro.png)
![Il giro dell'olio](docs/img/motore_olio.png)
![Frizione e cambio in trasparenza](docs/img/cambio_dentro.png)
![Alberi e forcelle](docs/img/cambio_alberi.png)
![Comandi del cambio](docs/img/comandi_insieme.png)
![Impianto elettrico](docs/img/elettrico_auto.png)
![Schema elettrico calcolato](docs/img/schema_fanali.png)
![Raffreddamento a motore caldo](docs/img/raffreddamento_caldo.png)
![Alimentazione benzina](docs/img/benzina_moto.png)
![Impianto di scarico](docs/img/scarico_insieme.png)
![Silenziatore in trasparenza](docs/img/scarico_gas.png)
![Scocca anteriore e pianale](docs/img/scocca_batteria.png)
![Il muso](docs/img/carrozzeria_muso.png)
![Carrozzeria anteriore](docs/img/carrozzeria_aperta.png)
![Filtro aria](docs/img/aria_filtro.png)
![Riscaldamento in trasparenza](docs/img/aria_dentro.png)
![Plancia in trasparenza](docs/img/plancia_dentro.png)
![L'auto intera](docs/img/porte_chiuse.png)
![Dentro le porte](docs/img/porte_dentro.png)
![Schema degli alzacristalli](docs/img/schema_alzacristalli.png)
![Porte e portellone aperti](docs/img/porte_portellone.png)
![Interni](docs/img/interni_insieme.png)
![Scocca dell'abitacolo](docs/img/cellula_auto.png)

![Smontare con gli attrezzi](docs/img/lavoro_testata.png)
![La cassetta](docs/img/attrezzi_cassetto.png)

## Provare il gioco

1. Scarica Godot 4.6 da https://godotengine.org
2. Importa `game/project.godot` e premi F5.

## Rigenerare i pezzi e lanciare i test

```bash
pip install -r requirements.txt
GODOT=/percorso/godot strumenti/test.sh
```

`bpy` 5.3.1 richiede Python 3.13.

## Struttura

| Cartella | Contenuto |
|---|---|
| `game/dati/parti/` | Schede dei pezzi: quote, fonti, serraggi, varianti |
| `blender/` | Script che generano i modelli dalle schede |
| `game/` | Progetto Godot |
| `tests/` | Controlli dimensionali sui modelli esportati |
| `docs/STATO.md` | A che punto siamo e prossimo passo |

I dati tecnici non sostituiscono il manuale d'officina.
