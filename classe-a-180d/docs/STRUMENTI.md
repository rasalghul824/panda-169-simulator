# Strumenti elettronici

- **Multimetro**: V, V alternati, Hz, ohm, continuita', ampere, sul banco da esercizio. Sbagliando insegna: niente ohm con la tensione, fusibile interno a 10 A.
- **Oscilloscopio**: due canali, cursori, aggancio, confronto con l'auto sana.
- **Scanner**: vuoto fino ai passi 19 e 22.

Aggiungere un punto di misura: voce in `punti` di `strumenti.json` e un caso in `valore` di `segnali.gd`. Una spina di sensore ha anche `fili` e, se si misura in ohm, un caso in `ohm`.
Airbag: i loro nodi vanno in `airbag` di `schema_elettrico.json`, e il multimetro si rifiuta di misurarli in ohm.
Un circuito con un motore: `motore` in `schema_elettrico.json`, `{"gira": [[elemento, ampere]], "va": [...]}`.
