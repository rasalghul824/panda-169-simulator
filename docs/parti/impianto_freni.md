# Impianto freni

Gruppo **Impianto**; vista **Insieme > Freni**: tutta l'auto, 21 passi tra prove, smontaggio di pompa e servofreno e spurgo.

![Pedale premuto](../img/freni_pedale.png)
![Dentro il servofreno](../img/freni_servo.png)
![Tubo di depressione: dal collettore al servofreno](../img/freni_depressione.png)
![Un circuito rotto](../img/freni_guasto.png)
![Pompa e servofreno](../img/freni_pompa.png)
![Spurgo](../img/freni_spurgo.png)
![Freno a mano](../img/freno_a_mano.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Pedale del freno | nessuna | 6 su 6 |
| Servofreno (guscio, membrana, piatto, valvola, filtro, disco di gomma, molla) | diametro nominale 228.6 | 5 su 6 |
| Tubo di depressione con valvola | nessuna | 4 su 4 |
| Dado del servofreno | nessuna | 4 su 4 |
| Pompa freni | diametro pistone 20.64, diametro filetto 10, passo filetto 1 | 3 su 6 |
| Dado della pompa freni | nessuna | 4 su 4 |
| Serbatoio del liquido freni | nessuna | 4 su 4 |
| Gruppo ABS | canali 4 | 3 su 4 |
| Tubi rigidi dell'impianto | diametro filetto 10 | 1 su 2 |
| Tubo freno posteriore | lunghezza totale 188, lunghezza 165, diametro filetto 10, passo filetto 1, chiave 17 | 1 su 6 |
| Tubo rigido sull'assale | nessuna | 1 su 1 |
| Leva del freno a mano | nessuna | 6 su 6 |
| Cavo del freno a mano | lunghezza 1430, lunghezza guaina 1182, lunghezza sinistra 1403, lunghezza guaina sinistra 1157 | 2 su 6 |
| Bottiglia per lo spurgo | nessuna | 2 su 2 |

## Dal manuale Fiat

Doppio circuito incrociato; servofreno Bosch da 9 pollici; ABS Bosch 8 a quattro canali; raccordi M10 a 1,6 daNm (16 Nm); dadi M8 del servofreno a 2,2 daNm (22 Nm). Le versioni senza ABS hanno due regolatori di pressione sulla pompa: qui non ci sono.
Le pagine si leggono solo in parte, dai risultati di ricerca: ricontrollarle sul manuale completo.

## Come funziona

- Giallo: anteriore destra e posteriore sinistra. Azzurro: gli altri due. Se uno si rompe, l'altro frena.
- Col circuito azzurro rotto il primo pistone va a vuoto per 14 mm, poi spinge il secondo: il pedale passa da 48 a 104 mm.
- **Servofreno**: il motore succhia aria dalle due camere. Premendo, la valvola al centro fa entrare aria (azzurra nel gioco) dietro la membrana, che spinge insieme al piede. La valvola nel tubo trattiene il vuoto a motore spento: restano due o tre frenate assistite, poi il pedale diventa duro.
- Tubo e valvola sono **un pezzo solo** nel manuale Fiat (3330D24): si cambiano insieme.
- Il freno a mano e' solo meccanico: leva, tirante, bilanciere, due cavi, leve sulle ganasce.

## Scelte di modellazione

- Pezzi nati in sede, come lo sterzo. Percorsi di tubi e cavi in `blender/freni.py`; posizioni nei test in `tests/freni.py`.
- I cavi hanno le lunghezze di catalogo: 1430 e 1182 mm a destra, 1403 e 1157 a sinistra. La parte dentro il freno e' quella gia' fatta.
- `TuboFlessibile.piega_libera` serve ai tubi senza gommino.
- `ImpiantoFreni` riusa `FrenoAnteriore` e `SospensionePosteriore`, nascondendo cio' che non e' freno.

## Cosa provano i test

Solidi chiusi, quote, lunghezza dei cavi, nessun contatto con sterzo, avantreno e assale (sollevato e a terra), flessibile posteriore che non tira con l'assale abbassato, raccordi e dadi in presa, corsa dei pistoni.

## Da verificare sull'auto

- Il tubo posteriore destro ora passa davanti al serbatoio della benzina (vedi `alimentazione.md`).
- Percorso dei tubi, posizione di ABS, servofreno, pedale e leva: **stimati**. Mancano motore e scocca per controllarli.
- Con l'assale tutto abbassato il cavo del freno a mano tocca il tubo sull'assale: nella realta' il cavo si piega, qui e' rigido.
- Ordine dello spurgo: da confermare sul manuale.
- Flessibile posteriore: 188 mm; alcune versioni lo hanno da 245.
- Bocche dell'ABS: tutte M10x1 per ipotesi.
- **Tubo di depressione**: percorso, lunghezza (370) e diametri stimati; attacco sul collettore di aspirazione scelto da noi.
- **Interno del servofreno**: schema tipico a una membrana, non un sezionato Bosch.
- Non modellati: fascette e staffe dei tubi, molle interne della pompa, sensore ABS posteriore, sensore di livello.

## Fonti

- https://aftersales.fiat.com/elearnsections/frmMainPage.aspx?nodeID=2748058&languageID=1&markID=1&modelID=2000044&valID=2000900&prodID=169000000&modelName=Fiat+-+169+-+Panda&langDesc=Italiano&sectionName=Descrizioni&validityName=1.1
- https://aftersales.fiat.com/elearnsections/frmMainPage.aspx?isExaminer=&langDesc=Italiano&languageID=1&markID=1&modelID=2000044&modelName=Fiat+-+169+-+Panda&nodeID=5002404&prodID=169000000&sectionName=Service+News&valID=2000900&validityName=1.1
- https://aftersales.fiat.com/elearnsections/frmMainPage.aspx?nodeID=2747323&languageID=1&markID=1&modelID=2000044&valID=2000901&prodID=169000000&sectionName=Diagnosi
- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2752742 (tubo di depressione)
- https://www.autoparti.it/pompa-freno/fiat/panda-169
- https://www.brucchietti.com/product/20462010/pompa-freni-fiat-panda-169-tecnodelta-nt5043-77362526-
- https://www.auto-doc.at/ridex/13631602
- https://www.autoparti.it/tubi-freno/fiat/panda-169
- https://www.auto-doc.it/lamperti/17726399
- https://www.espertoautoricambi.it/ricambi-online/filo-freno-a-mano/fiat-panda/panda-169
