# Diagnosi completa

Vista **Insieme > Diagnosi**. Un'auto intera con un difetto: il cliente racconta, tu scegli le prove, leggi lo strumento e sostituisci il pezzo. 159 guasti, 92 prove, 164 pezzi tra cui scegliere.

![Il cliente](../img/diagnosi_auto.png)
![Lo strumento](../img/diagnosi_strumento.png)
![Una prova](../img/diagnosi_prova.png)
![I pezzi](../img/diagnosi_pezzi.png)
![Trovato](../img/diagnosi_trovato.png)

- **Auto**: sintomo e spie. "Allenati su" limita i guasti a un gruppo.
- **Scanner, Multimetro, Oscilloscopio**: vedi `docs/STRUMENTI.md`.
- **Valori dello scanner**: 13 valori con accanto quello buono, a chiave in MAR, al minimo, a 3000 giri, a caldo e a freddo; errori da leggere e cancellare (tornano dopo un giro di prova).
- **Prove**: come si fa, risultato, valore buono. Il giudizio resta a chi gioca. Ogni prova costa minuti, una volta sola.
- **Quaderno**: tutti i risultati raccolti.
- **Sostituisci**: un pezzo sbagliato si conta, e il difetto resta. Quello giusto apre la spiegazione e il pezzo rovinato in 3D.
- "Tutto funziona" e' un'auto sana con un giro guidato di 11 passi.

## Come e' fatta

- `game/dati/diagnosi.json`: prove, codici, pezzi sospetti, guasti. Un guasto cambia le condizioni del motore (`p`), il circuito elettrico (`circuito`, id dello schema) o l'esito di una prova a mano (`esiti`). `chiave`: prove che lo mostrano; `esclude`: prove normali che scartano gli altri.
- `Paziente` (paziente.gd) e `tests/paziente.py`: stessi conti, cambiarli insieme. Dentro c'e' un `Circuito`: volt, fusibili, rele' e luci sono calcolati, non scritti.
- Motore: la centralina calcola la benzina dalla pressione che legge nel collettore. Da li' vengono da soli l'attuatore che si chiude con l'aria falsa, i vapori che pesano solo al minimo, la correzione positiva con poca pressione di benzina, la sonda ingannata dai colpi mancati.
- `DiagnosiAuto` (diagnosi_auto.gd) disegna le pagine. `Diagnosi` (diagnosi.gd) e' un'altra cosa: le regole d'usura dei pezzi misurati.
- `game/test/attesi_diagnosi.json`: tutti i risultati calcolati da Python, il gioco li confronta. Cambiando dati o conti cancellarlo e rilanciare `pytest tests/test_diagnosi.py`.
- I test controllano che nessun guasto sia uguale a un altro, e che prove chiave, strumento e spie bastino a distinguere il pezzo.
- Prove veloci: `pytest tests/test_diagnosi.py` (un minuto) e `solo_diagnosi.gd` (tre minuti).
- Foto: `--guasto=bobina --prova=scintilla --motore=minimo --cambia=candela --pagina=3`.

## Presa di diagnosi

Pezzo `presa_diagnosi` (R10, 16 vie), tavola "Presa" (E8010) nello schema, circuito 8 nella vista Elettrico. Con lei quattro guasti elettrici nuovi: F39, F11, rete tra le centraline, elettroventola.

![Presa](../img/presa_diagnosi.png)
![Tavola](../img/schema_presa.png)

## Fendinebbia, vetri e serrature

Nove guasti: rele' T14, lampada e massa C11 dei fendinebbia, massa C20, fili nel soffietto della porta, interruttore e alzacristallo del passeggero, serratura dietro, contatto "porta aperta". Il giro delle luci prova anche i fendinebbia, quello dei servizi anche vetri e chiusura nei due versi: un verso solo morto dice "comando", tutti e due dicono "filo o motorino".

## Portellone e frecce

Tredici guasti: due lampade delle frecce, leva, pulsante di emergenza, motorino e contatti della serratura del portellone, massa nel soffietto, tergilunotto bloccato, fine corsa, leva del tergi, molle a gas, braccio spanato. Due prove nuove, "Prova la serratura" e "Lascialo a metà corsa"; il giro delle luci conta le frecce, quello dei servizi prova il tergilunotto anche in retromarcia. Spia nuova: **avaria luci**, perché il body computer controlla le frecce da solo.

![La massa del portellone](../img/diagnosi_portellone.png)

Secondo blocco, sette guasti: lampada e pulsante del retronebbia, lampada e filo delle luci targa, lampada del terzo stop, guarnizione tagliata, cerniera lasca. Due prove nuove: "Guarda la luce attorno al portellone" e "Foglio di carta e canna dell'acqua". La spia **avaria luci** ora vale per tutte le lampade che il body computer controlla davvero: posizioni, targa, tre stop, retronebbia e frecce (`CONTROLLATE`).

![Lampada del retronebbia](../img/diagnosi_retronebbia.png)

## Luci interne e acqua in abitacolo

Sette guasti e due prove: vedi `luci_interne.md`.

## Da dove vengono i numeri

**Manuale Fiat**: minimo 820 giri; benzina 3,5 bar, calo massimo 1 bar in 15 minuti; olio 0,7 bar al minimo e 4,0 a 4000 giri; ventola a 95 gradi; termostato a 87; tabella ohm del sensore acqua; pompa che tace dopo circa 3 secondi; spia fissa = errore, lampeggiante = mancate accensioni; contenuto della presa e posto sotto la plancia a sinistra.

**Stimati**: minuti, passi, anticipo, tempi di iniezione, pressione nel collettore, correzioni, temperature dei freni, spessori di esempio, tutti i valori dei guasti. Misure e forma della presa.

**Da confermare**:
- Compressione 12 bar (forum) e contropressione dello scarico.
- Quali codici P usi davvero questa centralina: sono quelli della norma comune. Per ABS e servosterzo c'e' solo la descrizione, nessun codice inventato.
- Posto preciso, misure e verso della presa: basta una foto.

## Non simulato

Un guasto alla volta. Niente chiave non riconosciuta (CODE), clima, difetti che vanno e vengono, errori vecchi rimasti in memoria. La presa non ha un ramo del cablaggio disegnato.
