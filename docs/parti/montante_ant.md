# Montante e ammortizzatore anteriori

Lato destro. Ammortizzatore Monroe 16381, Ridex 854S2102, TRW JGM5967SR. Del montante non e' stato trovato un codice OEM affidabile.
Schede: `montante_ant`, `anello_cuscinetto_ant`, `ammortizzatore_ant`, `bullone_montante_ant`, `dado_montante_ant`.

![Montante](../img/montante_ant_render.png)
![Ammortizzatore](../img/ammortizzatore_ant_render.png)
![Montati](../img/sospensione_ant_montata.png)
![Dado in alto svitato](../img/gamba_ant_dado_alto.png)

## Come funziona

Il montante porta il cuscinetto, il mozzo e la pinza. In alto due bulloni lo stringono nella staffa dell'ammortizzatore: insieme sono un pezzo solo, che ruota quando si sterza.
In basso lo tiene la testa sferica, dietro lo tira la testina dello sterzo. Il cuscinetto entra dal lato interno, si ferma contro una spalla e lo blocca l'anello elastico.

## Come nasce la forma

Dalle foto delle due guide Autodoc su una 169 vera, prendendo a scala cuscinetto (66 mm), disco (240) e tubo dell'ammortizzatore (45). Le posizioni che le foto non danno vengono dallo spazio tra gomma, cerchio, disco e pinza.
**E' un pezzo compatibile e riconoscibile, non una copia quotata di quello originale.**

## Verifica

- Sede, gola, battuta, fori, lunghezze e diametri misurati sul GLB. Filetti in presa senza compenetrazioni.
- Il cuscinetto e' fermato nei due versi. L'apertura dell'anello lascia libera la finestra del sensore ABS.
- Nessun contatto con mozzo, disco, supporto, pinza chiusa e aperta. La ruota gira con 3,6 mm d'aria minima.
- Provati i percorsi: bulloni in avanti, gamba che esce dal basso (vedi `molla_ant.md`), pinza e supporto che si spostano.
- Montante 2,43 kg, nessun dato di catalogo. Ammortizzatore 3,0 kg ricostruiti con spessori ipotizzati, contro 3,6 di catalogo.

## Da verificare sul pezzo reale

- Interasse dei due bulloni (60 mm, le foto danno 55-66) e loro diametro: M10 dedotto dalle chiavi 15 e 17.
- Altezza e rientro dei bulloni, inclinazione dell'ammortizzatore (8 gradi, stimata). L'incidenza non e' modellata.
- Linguetta del tubo freno: in foto sta piu' indietro. Qui e' dove il tubo da 465 mm arriva senza tirare.
- Posizione dell'attacco della barra stabilizzatrice. Fori di testina e testa sferica ora seguono i ricambi: vedi `braccio_ant.md`.
- Coppie: 75, 32 e 40 Nm dal manuale Fiat; 7 Nm per il sensore dalle guide Autodoc.

## Correzioni ad altri pezzi

- **Il test "il tubo non tocca nulla" non vedeva mai i contatti**: in metri i segmenti da 5 mm sono troppo corti per `TriangleMesh`. Ora lavora in millimetri e una prova controlla che i contatti si vedano.
- Il tubo si sgancia dall'ammortizzatore prima di spostare la pinza: agganciato, tirerebbe.
- Il supporto pinza si stacca di 0,9 mm prima di scorrere, altrimenti strisciava sulle orecchie del montante.
- Il gruppo montato ora sta in piedi come sull'auto.

## Lezioni apprese

- Prima di modellare un pezzo con un lato, stabilire dalle foto davanti, dietro, alto e basso: cosi' e' emerso che il gruppo e' destro.
- Un test che non puo' fallire non prova niente: aggiungere sempre un caso in cui deve trovare l'errore.
