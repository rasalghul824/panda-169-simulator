# Airbag e pretensionatori (E7030)

Gruppo **Airbag**; viste **Insieme > Plancia** (smontaggio), **Elettrico** (circuito 19), **Schema** (tavola "Airbag"), **Diagnosi**. 8 schede nuove: `airbag_guida`, `airbag_passeggero`, `staffa_airbag`, `vite_airbag`, `centralina_airbag`, `dado_airbag`, `interruttore_airbag`, `cablaggio_airbag`.

**Il gioco lo ripete a ogni passo: chiave tolta, batteria staccata, 10 minuti di attesa, mai il tester sulle spine gialle, modulo appoggiato col cuscino in su.**

![Airbag del passeggero](../img/airbag_passeggero.png)
![Plancia](../img/plancia_airbag.png)
![Cavi](../img/elettrico_airbag.png)
![Schema](../img/schema_airbag.png)

## Dalle fonti (manuale Fiat)

- **Circuito** E7030: chiave, fusibile **F50 da 7,5 A**, centralina **M60**, massa **C50**. Interruttore **H75** con due resistenze, una per ON e una per OFF. Spie del quadro sui piedini 13 e 14 della spina B. Airbag di guida dietro il contatto a spirale **D110**, passeggero **Q11**, pretensionatori **Q20** e **Q21**.
- **Guida** (2753009): tre ganci a molla, si sbloccano dai fori dietro il volante.
- **Passeggero** (2753010): prima il cassetto e l'interruttore, poi tre viti dal basso nella staffa della traversa.
- **Interruttore** (2753011): a scatto, dentro il cassetto.
- **Centralina** (2753008): dadi sul tunnel, freccia verso il muso, 10 minuti dopo aver staccato la batteria.

## Guasti

| Guasto | Come si riconosce |
|---|---|
| F50 bruciato | Spia fissa, lo strumento non trova la centralina |
| Massa C50 | Uguale, ma F50 è buono |
| Contatto a spirale | Spia nata sterzando; lo strumento dice "airbag di chi guida" |
| Pretensionatore scattato | Dopo un urto; la cintura è dura |
| Interruttore H75 | La spia gialla non segue la chiave |

Prova nuova: "Guarda le spie dell'airbag". Nessun codice inventato: lo strumento dà solo descrizioni.

## Ipotesi, da verificare

- **Tutte le misure** dei pezzi. Il coperchio del volante è basso, quindi il modulo di guida è più sottile del vero.
- Valori delle due resistenze di H75, resistenza degli inneschi, corrente di prova, sigla Q10 (nostra).
- Che la spia si accenda anche a centralina spenta.
- Che i pretensionatori siano nell'arrotolatore, alla base del montante.
- Coppie: il manuale dice solo "alla coppia prescritta".
- **Non modellati**: airbag laterali e a tendina coi loro sensori (Q30, Q31, Q40, Q41, K66, K67). Nel disegno Fiat ci sono, ma dipendono dalla dotazione.

## Come è fatto

- Posizioni: `M60`, `DADI_M60`, `H75` in `blender/elettrico.py`; `FINESTRA_AIRBAG`, `MODULO_AIRBAG`, `VITI_AIRBAG` in `blender/plancia.py`.
- Cambiati per far posto: finestra in `rivestimento_plancia`, foro in `cassetto_plancia`, staffa coi prigionieri su `tunnel_pianale`, cavo interno del coperchio di `volante`, una spina in più su body computer, quadro, devioguida e `cintura_ant`. Nessuna quota esterna è cambiata.

## Fonti

- https://4cardata.info/elearn/169/2/2009000/2000901/2001393/2751644 (schema), 2751643 (funzionamento), 2753560 (piedini)
- https://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753008, 2753009, 2753010, 2753011 (smontaggio)
