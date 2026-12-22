# Pinza freno anteriore, pistoncino e perno di guida

Pinza flottante Bendix destra, un pistoncino da 48 mm, attacco M10x1. OEM 77364842; sinistra 77364841 (Febi e quasi tutti i rivenditori; un negozio li inverte).
Schede: `pinza_freno_ant`, `pistoncino_freno_ant`, `perno_guida_pinza_ant` in `game/dati/parti/`.

![Render](../img/pinza_freno_ant_render.png)
![Pinza aperta](../img/freno_ant_aperto.png)

## Come funziona

Il pistoncino spinge la pastiglia interna; per reazione la pinza scorre sul perno e le dita tirano quella esterna.
Con pezzi nuovi il pistoncino sporge 2,4 mm, con disco e pastiglie usurati 24,4 mm: per montare le pastiglie nuove va fatto rientrare.

## Verifica

- La gola di catalogo (47,4 mm) contiene disco e pastiglie nuovi (45 mm) con 2,4 mm di margine.
- Nessuna compenetrazione con disco, pastiglie, pistoncino e perno in 4 combinazioni di usura.
- La pinza si apre da 15 a 75 gradi senza urtare.
- Peso completo 2,25 kg; i rivenditori riportano 1,5-2,14 kg senza dire che cosa comprenda. Probabile qualche spessore in eccesso.

## Da verificare sul pezzo reale

Tutte le quote `da_foto` e `stimato`, soprattutto filetto del perno (M12 stimato), spessori del ponte e raggio dell'asse pistoncino.

## Lezioni apprese

- Utensili con facce complanari aprono la superficie: prolungarli oltre il piano.
- L'esportatore puo' creare spigoli doppi triangolando facce sottilissime: usare `comune.chiudi`.
