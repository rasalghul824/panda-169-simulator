# Molla e supporto superiore

Molla Monroe SP2414. Supporto SKF VKDA 35220, SNR KB658.20, KYB SM1810. Tampone e cuffia Sachs 900 135, Kraft 4083008.
Schede: `molla_ant`, `supporto_ammortizzatore_ant`, `cuscinetto_ammortizzatore_ant`, `piattello_superiore_ant`, `tampone_ant`, `cuffia_ammortizzatore_ant`, `dado_stelo_ant`, `dado_duomo_ant`, `scodellino_duomo_ant`, `duomo_ant`.

![Gamba al banco](../img/gamba_ant_banco.png)
![Molla](../img/molla_ant_render.png)
![Supporto](../img/supporto_ammortizzatore_ant_render.png)
![Sull'auto](../img/gamba_ant_dado_alto.png)

## I due dadi sullo stelo

- **Dado da 19**, in alto, si vede dal cofano: fissa la gamba alla scocca attraverso lo scodellino.
- **Dado da 27**, sotto lo scodellino: stringe supporto e cuscinetto sullo stelo e **trattiene la molla compressa**. Si svita solo con la molla nel compressore.

Nella versione precedente il gioco parlava di un solo dado "centrale": era impreciso ed e' stato corretto.

## Come funziona

La molla spinge in su piattello, anello esterno del cuscinetto, sfere, anello interno e dado da 27. Il supporto in gomma porta il carico al duomo.
Quando si sterza, stelo, molla e piattello girano; il supporto resta fermo grazie al cuscinetto.
Il tampone ferma la corsa prima che lo stelo batta. La cuffia si aggancia nella sua gola e tiene pulito lo stelo.

## Verifica

- Misure di catalogo controllate sul GLB. Molla 2,10 kg contro 2,30. Tampone e cuffia 162 g contro 133 del kit, con densita' tipiche.
- Rigidezza calcolata 16,3 N/mm: a ruota sollevata la molla spinge circa 1500 N, l'auto si assesta dopo circa 60 mm di corsa. Sono valori calcolati, non dati Fiat.
- Nessun contatto tra i pezzi, nuovi o usurati; le spire non si toccano da libere, montate e al banco.
- Provata la catena della spinta, i filetti in presa, il fermo della molla, ogni passo al banco e l'uscita della gamba dal basso.
- Aria minima tra ruota e gamba: 3,6 mm.

## Da verificare sul pezzo reale

- **La molla cambia con motore e allestimento** (300-412 mm nei cataloghi): ordinarla col telaio.
- Le misure 114, 101 e 164,5 mm dei cataloghi non dicono a che cosa si riferiscono: l'attribuzione viene dal confronto con le foto.
- Interno del supporto e del cuscinetto: disposizione ricostruita, con quote che si incastrano. Il supporto pesa 0,31 kg contro 0,42: mancano gli inserti.
- Duomo e scodellino: stime. Il duomo e' solo un tratto di scocca.
- Coppie: 45 Nm per i due dadi (manuale Fiat 2751329). Chiave del dado in alto 18 o 19 secondo il passo.
- Compressore non modellato.

## Correzioni ad altri pezzi

- Piattello basso dell'ammortizzatore: tolto il bordo rialzato, che avrebbe tagliato la molla da 150 mm; ora la centra un rilievo.
- Spallamento dello stelo piano e linguetta del tubo freno piu' alta di 3,6 mm: urtava il montante mentre la gamba usciva.
- La gamba non sale piu' attraverso la scocca: rientra in basso e scende, come sull'auto.

## Lezioni apprese

- Verificare le spire su piu' piani: su uno solo il contatto tra la prima e la seconda non si vedeva.
- `comune.esporta` cancella le forme chiave: per i pezzi che si deformano esportare con `export_apply=False`.
