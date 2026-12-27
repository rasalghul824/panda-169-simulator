extends Node3D
## Banco di prova: osserva i pezzi, cambia stato, misurali e montali insieme.

const COLORI := [Color("6fcf97"), Color("f2c94c"), Color("ff7b72")]
const PEZZI := {
	"disco_freno_ant": ["Disco", 0.44, Vector2(0.75, 0.5)],
	"pastiglia_freno_ant": ["Pastiglia", 0.23, Vector2(0.45, 0.85)],
	"pinza_freno_ant": ["Pinza", 0.32, Vector2(0.5, 0.7)],
	"pistoncino_freno_ant": ["Pistoncino", 0.15, Vector2(0.6, 0.5)],
	"perno_guida_pinza_ant": ["Perno guida", 0.19, Vector2(0.6, 0.35)],
	"supporto_pinza_ant": ["Supporto", 0.33, Vector2(0.45, 0.8)],
	"vite_supporto_ant": ["Vite", 0.1, Vector2(0.6, -0.4)],
	"perno_inferiore_pinza_ant": ["Perno inf.", 0.12, Vector2(0.6, 0.35)],
	"coppiglia_pinza_ant": ["Coppiglia", 0.1, Vector2(0.3, 1.1)],
	"tubo_freno_ant": ["Tubo", 0.68, Vector2(1.1, 0.25)],
	"raccordo_tubo_freno_ant": ["Raccordo", 0.15, Vector2(0.6, 0.35)],
	"mozzo_ant": ["Mozzo", 0.23, Vector2(0.6, 0.6)],
	"cuscinetto_ruota_ant": ["Cuscinetto", 0.15, Vector2(0.6, 0.6)],
	"vite_spina_disco_ant": ["Vite spina", 0.1, Vector2(0.6, 0.35)],
	"vite_disco_ant": ["Vite disco", 0.07, Vector2(0.6, 0.35)],
	"cerchio_ant": ["Cerchio", 0.62, Vector2(0.4, 0.8)],
	"pneumatico_ant": ["Gomma", 0.95, Vector2(0.55, 0.55)],
	"bullone_ruota": ["Bullone", 0.13, Vector2(0.6, 0.35)],
	"montante_ant": ["Montante", 0.48, Vector2(2.6, 0.6)],
	"anello_cuscinetto_ant": ["Anello", 0.15, Vector2(0.6, 0.8)],
	"ammortizzatore_ant": ["Ammortizz.", 0.85, Vector2(0.7, 0.3)],
	"bullone_montante_ant": ["Bull. mont.", 0.13, Vector2(0.6, 0.35)],
	"dado_montante_ant": ["Dado mont.", 0.06, Vector2(0.6, 0.6)],
	"molla_ant": ["Molla", 0.62, Vector2(0.7, 0.25)],
	"supporto_ammortizzatore_ant": ["Supporto sup.", 0.2, Vector2(0.6, 0.6)],
	"cuscinetto_ammortizzatore_ant": ["Cuscin. sup.", 0.1, Vector2(0.6, 0.6)],
	"piattello_superiore_ant": ["Piattello", 0.27, Vector2(0.6, 0.6)],
	"tampone_ant": ["Tampone", 0.25, Vector2(0.6, 0.15)],
	"cuffia_ammortizzatore_ant": ["Cuffia", 0.32, Vector2(1.15, 0.15)],
	"dado_stelo_ant": ["Dado stelo", 0.07, Vector2(0.6, 0.6)],
	"dado_duomo_ant": ["Dado duomo", 0.06, Vector2(0.6, 0.6)],
	"scodellino_duomo_ant": ["Scodellino", 0.17, Vector2(0.6, 0.7)],
	"duomo_ant": ["Duomo", 0.36, Vector2(0.6, 0.6)],
	"semiasse_ant": ["Semiasse", 1.2, Vector2(0.6, 0.3)],
	"dado_semiasse_ant": ["Dado 32", 0.09, Vector2(0.6, 0.6)],
	"braccio_ant": ["Braccio", 0.62, Vector2(-1.0, 0.35)],
	"bullone_sfera_ant": ["Bull. sfera", 0.11, Vector2(0.6, 0.35)],
	"dado_sfera_ant": ["Dado sfera", 0.05, Vector2(0.6, 0.6)],
	"bullone_braccio_ant": ["Bull. ant.", 0.16, Vector2(0.6, 0.35)],
	"bullone_braccio_ant_post": ["Bull. post.", 0.16, Vector2(0.6, 0.35)],
	"culla_ant": ["Culla", 0.6, Vector2(-1.0, 0.35)],
	"bielletta_ant": ["Bielletta", 0.5, Vector2(0.6, 0.3)],
	"dado_bielletta_ant": ["Dado biell.", 0.06, Vector2(0.6, 0.6)],
	"barra_stabilizzatrice_ant": ["Barra", 0.85, Vector2(-1.0, 0.35)],
	"testina_sterzo_ant": ["Testina", 0.27, Vector2(0.75, 0.6)],
	"dado_testina_ant": ["Dado test.", 0.06, Vector2(0.6, 0.6)],
	"tirante_sterzo_ant": ["Tirante", 0.42, Vector2(0.6, 0.35)],
	"sensore_abs_ant": ["Sens. ABS", 1.25, Vector2(0.9, 0.35)],
	"vite_sensore_ant": ["Vite ABS", 0.07, Vector2(0.6, 0.35)],
	"scatola_sterzo_ant": ["Scatola", 0.85, Vector2(-0.5, 0.45)],
	"cuffia_sterzo_ant": ["Cuffia", 0.34, Vector2(1.0, 0.2)],
	"vite_scatola_sterzo": ["Vite scat.", 0.13, Vector2(0.6, 0.35)],
	"traversa_ant": ["Traversa", 0.85, Vector2(-0.6, 0.6)],
	"albero_sterzo": ["Albero", 0.5, Vector2(-0.8, 0.3)],
	"bullone_snodo_sterzo": ["Bull. giunto", 0.1, Vector2(0.6, 0.35)],
	"piantone_sterzo": ["Piantone", 0.95, Vector2(-0.9, 0.35)],
	"volante": ["Volante", 0.75, Vector2(-1.2, 0.5)],
	"vite_volante": ["Vite vol.", 0.1, Vector2(0.6, 0.35)],
	"pedale_freno": ["Pedale", 0.75, Vector2(-1.0, 0.25)],
	"servofreno": ["Servofreno", 0.6, Vector2(1.1, 0.3)],
	"tubo_depressione": ["Depressione", 0.55, Vector2(0.9, 0.5)],
	"dado_servofreno": ["Dado servo", 0.05, Vector2(0.6, 0.6)],
	"pompa_freni": ["Pompa", 0.3, Vector2(0.7, 0.4)],
	"dado_pompa_freni": ["Dado pompa", 0.05, Vector2(0.6, 0.6)],
	"serbatoio_freni": ["Serbatoio", 0.3, Vector2(0.7, 0.3)],
	"centralina_abs": ["ABS", 0.36, Vector2(0.7, 0.5)],
	"fascetta_tubi_freno": ["Fascetta", 0.09, Vector2(0.6, 0.35)],
	"tubi_freno": ["Tubi rigidi", 2.7, Vector2(0.8, 0.5)],
	"tubo_freno_post": ["Fless. post.", 0.3, Vector2(1.1, 0.25)],
	"tubo_assale_post": ["Tubo assale", 0.45, Vector2(-0.8, 0.4)],
	"leva_freno_mano": ["Leva a mano", 0.65, Vector2(0.8, 0.3)],
	"cavo_freno_mano": ["Cavo a mano", 1.5, Vector2(0.8, 0.6)],
	"bottiglia_spurgo": ["Spurgo", 0.28, Vector2(0.6, 0.3)],
	"tamburo_post": ["Tamburo", 0.36, Vector2(0.6, -0.6)],
	"ganascia_post": ["Ganascia", 0.32, Vector2(0.5, 0.9)],
	"cilindretto_post": ["Cilindretto", 0.17, Vector2(0.6, 0.7)],
	"registro_post": ["Puntone", 0.17, Vector2(0.4, 0.9)],
	"leva_freno_mano_post": ["Leva", 0.22, Vector2(0.4, 1.0)],
	"cavo_freno_mano_post": ["Cavo", 0.26, Vector2(0.4, 0.8)],
	"molla_superiore_post": ["Molla alta", 0.18, Vector2(0.4, 1.0)],
	"molla_inferiore_post": ["Molla bassa", 0.18, Vector2(0.4, 1.0)],
	"fermo_ganascia_post": ["Fermo", 0.11, Vector2(0.6, 0.35)],
	"piatto_post": ["Piatto", 0.42, Vector2(0.5, 0.8)],
	"mozzo_post": ["Mozzo", 0.25, Vector2(0.6, 0.6)],
	"dado_mozzo_post": ["Dado 32", 0.09, Vector2(0.6, 0.6)],
	"coperchietto_post": ["Coperch.", 0.13, Vector2(0.6, 0.5)],
	"vite_cilindretto_post": ["Vite cil.", 0.07, Vector2(0.6, 0.35)],
	"fuso_post": ["Fuso", 0.4, Vector2(0.7, 0.5)],
	"assale_post": ["Assale", 1.0, Vector2(-0.9, 0.6)],
	"molla_post": ["Molla", 0.6, Vector2(0.7, 0.25)],
	"ammortizzatore_post": ["Ammortizz.", 0.7, Vector2(0.7, 0.3)],
	"boccola_assale_post": ["Boccola", 0.15, Vector2(0.6, 0.6)],
	"staffa_assale_post": ["Staffa", 0.32, Vector2(0.6, -0.4)],
	"tampone_post": ["Tampone", 0.22, Vector2(0.6, 0.15)],
	"piattello_molla_post": ["Gomma", 0.27, Vector2(0.6, 0.6)],
	"vite_ammortizzatore_post": ["Vite alta", 0.13, Vector2(0.6, 0.35)],
	"bullone_ammortizzatore_post": ["Bull. basso", 0.2, Vector2(0.6, 0.35)],
	"bullone_boccola_post": ["Bull. bocc.", 0.14, Vector2(0.6, 0.35)],
	"dado_assale_post": ["Dado", 0.06, Vector2(0.6, 0.6)],
	"vite_staffa_assale_post": ["Vite staffa", 0.08, Vector2(0.6, 0.35)],
	"scocca_post": ["Scocca", 0.8, Vector2(-0.9, 0.4)],
	"blocco_motore": ["Basamento", 0.83, Vector2(0.6, 0.35)],
	"cappello_banco": ["Capp. banco", 0.17, Vector2(0.6, 0.35)],
	"vite_banco": ["Vite banco", 0.14, Vector2(0.6, 0.35)],
	"semicuscinetto_banco": ["Semic. banco", 0.11, Vector2(0.6, 0.35)],
	"albero_motore": ["Albero mot.", 0.76, Vector2(0.6, 0.35)],
	"biella": ["Biella", 0.32, Vector2(0.6, 0.35)],
	"vite_biella": ["Vite biella", 0.1, Vector2(0.6, 0.35)],
	"semicuscinetto_biella": ["Semic. biella", 0.09, Vector2(0.6, 0.35)],
	"pistone": ["Pistone", 0.19, Vector2(0.6, 0.35)],
	"fasce_pistone": ["Fasce", 0.18, Vector2(0.6, 0.35)],
	"pompa_olio": ["Pompa olio", 0.37, Vector2(0.6, 0.35)],
	"valvola_olio": ["Valv. olio", 0.12, Vector2(0.6, 0.35)],
	"vite_pompa_olio": ["Vite pompa", 0.07, Vector2(0.6, 0.35)],
	"pescante_olio": ["Pescante", 0.31, Vector2(0.6, 0.35)],
	"coppa_olio": ["Coppa", 0.74, Vector2(0.6, 0.7)],
	"vite_coppa": ["Vite coppa", 0.07, Vector2(0.6, 0.35)],
	"tappo_coppa": ["Tappo olio", 0.07, Vector2(0.6, 0.35)],
	"filtro_olio": ["Filtro olio", 0.24, Vector2(0.6, 0.35)],
	"flangia_paraolio": ["Flangia", 0.37, Vector2(0.6, 0.35)],
	"volano": ["Volano", 0.62, Vector2(-2.3, 0.3)],
	"vite_volano": ["Vite volano", 0.07, Vector2(0.6, 0.35)],
	"astina_olio": ["Astina", 0.63, Vector2(0.6, 0.35)],
	"testata": ["Testata", 0.7, Vector2(0.6, 0.7)],
	"guarnizione_testata": ["Guarnizione", 0.63, Vector2(0.6, 0.35)],
	"vite_testata": ["Vite testata", 0.19, Vector2(0.6, 0.35)],
	"albero_camme": ["Camme", 0.67, Vector2(0.6, 0.35)],
	"cappello_camme": ["Capp. camme", 0.12, Vector2(0.6, 0.35)],
	"vite_camme": ["Vite camme", 0.09, Vector2(0.6, 0.35)],
	"valvola_aspirazione": ["Valv. aspir.", 0.19, Vector2(0.6, 0.35)],
	"valvola_scarico": ["Valv. scar.", 0.19, Vector2(0.6, 0.35)],
	"molla_valvola": ["Molla", 0.09, Vector2(0.6, 0.35)],
	"piattello_valvola": ["Semiconi", 0.07, Vector2(0.6, 0.35)],
	"paraolio_valvola": ["Gommino", 0.07, Vector2(0.6, 0.35)],
	"punteria": ["Punteria", 0.09, Vector2(0.6, 0.35)],
	"coperchio_punterie": ["Coperchio", 0.66, Vector2(0.6, 0.35)],
	"vite_coperchio": ["Vite cop.", 0.07, Vector2(0.6, 0.35)],
	"cinghia_distribuzione": ["Cinghia", 0.79, Vector2(0.6, 0.35)],
	"tenditore": ["Tenditore", 0.19, Vector2(0.6, 0.35)],
	"dado_tenditore": ["Dado tend.", 0.07, Vector2(0.6, 0.35)],
	"pompa_acqua": ["Pompa acqua", 0.25, Vector2(0.6, 0.35)],
	"vite_pompa_acqua": ["Vite pompa", 0.07, Vector2(0.6, 0.35)],
	"puleggia_camme": ["Pul. camme", 0.3, Vector2(0.6, 0.35)],
	"vite_puleggia_camme": ["Vite camme", 0.11, Vector2(0.6, 0.35)],
	"ingranaggio_albero_motore": ["Ingranaggio", 0.17, Vector2(0.6, 0.35)],
	"vite_ingranaggio": ["Vite centr.", 0.12, Vector2(0.6, 0.35)],
	"carter_distribuzione": ["Carter", 0.84, Vector2(0.6, 0.35)],
	"vite_carter": ["Vite carter", 0.07, Vector2(0.6, 0.35)],
	"puleggia_albero_motore": ["Pul. servizi", 0.38, Vector2(0.6, 0.35)],
	"vite_puleggia": ["Vite puleg.", 0.07, Vector2(0.6, 0.35)],
	"candela": ["Candela", 0.14, Vector2(0.6, 0.35)],
	"bobina_accensione": ["Bobina", 0.64, Vector2(2.5, 0.35)],
	"collettore_aspirazione": ["Aspirazione", 0.57, Vector2(-0.8, 0.4)],
	"corpo_farfallato": ["Farfalla", 0.23, Vector2(-0.8, 0.4)],
	"rampa_iniettori": ["Iniettori", 0.54, Vector2(-0.8, 0.4)],
	"collettore_scarico": ["Scarico", 0.86, Vector2(2.5, 0.35)],
	"dado_collettore": ["Dado scar.", 0.07, Vector2(0.6, 0.35)],
	"sonda_lambda": ["Lambda", 0.21, Vector2(0.6, 0.35)],
	"sonda_valle": ["Lambda 2", 0.3, Vector2(2.6, 0.35)],
	"alternatore": ["Alternatore", 0.43, Vector2(0.6, 0.35)],
	"cinghia_servizi": ["Cinghia alt.", 0.55, Vector2(0.6, 0.35)],
	"motorino_avviamento": ["Avviamento", 0.44, Vector2(-0.8, 0.4)],
	"termostato": ["Termostato", 0.25, Vector2(-2.3, 0.3)],
	"sensore_giri": ["Sens. giri", 0.17, Vector2(0.6, 0.35)],
	"sensore_fase": ["Sens. fase", 0.11, Vector2(0.6, 0.35)],
	"supporto_motore": ["Supporto", 0.45, Vector2(0.6, 0.35)],
	"vite_accessori": ["Vite M8", 0.07, Vector2(0.6, 0.35)],
	"disco_frizione": ["Disco", 0.42, Vector2(-0.7, 0.4)],
	"spingidisco": ["Spingidisco", 0.5, Vector2(-0.7, 0.4)],
	"reggispinta": ["Reggispinta", 0.14, Vector2(0.6, 0.6)],
	"forcella_frizione": ["Leva", 0.45, Vector2(0.6, 0.35)],
	"vite_spingidisco": ["Vite spingid.", 0.07, Vector2(0.6, 0.35)],
	"campana_cambio": ["Campana", 0.85, Vector2(0.6, 0.6)],
	"scatola_cambio": ["Scatola", 0.85, Vector2(0.6, 0.35)],
	"coperchio_quinta": ["Coperchio", 0.45, Vector2(-0.7, 0.4)],
	"supporto_cambio": ["Supporto", 0.2, Vector2(0.6, 0.35)],
	"tappo_cambio": ["Tappo olio", 0.09, Vector2(0.6, 0.35)],
	"vite_campana": ["Vite motore", 0.14, Vector2(0.6, 0.35)],
	"vite_cambio": ["Vite scatola", 0.12, Vector2(0.6, 0.35)],
	"vite_coperchio_quinta": ["Vite cop.", 0.07, Vector2(0.6, 0.35)],
	"vite_supporto_cambio": ["Vite supp.", 0.09, Vector2(0.6, 0.35)],
	"albero_primario": ["Primario", 0.62, Vector2(0.6, 0.35)],
	"albero_secondario": ["Secondario", 0.58, Vector2(0.6, 0.35)],
	"ingranaggio_prima": ["Prima", 0.28, Vector2(0.6, 0.35)],
	"ingranaggio_seconda": ["Seconda", 0.26, Vector2(0.6, 0.35)],
	"ingranaggio_terza": ["Terza", 0.23, Vector2(0.6, 0.35)],
	"ingranaggio_quarta": ["Quarta", 0.22, Vector2(0.6, 0.35)],
	"ingranaggio_quinta": ["Quinta", 0.2, Vector2(0.6, 0.35)],
	"conduttore_quinta": ["Cond. 5ª", 0.2, Vector2(0.6, 0.35)],
	"mozzo_12": ["Mozzo 1-2", 0.15, Vector2(0.6, 0.35)],
	"mozzo_34": ["Mozzo 3-4", 0.15, Vector2(0.6, 0.35)],
	"mozzo_5": ["Mozzo 5", 0.15, Vector2(0.6, 0.35)],
	"manicotto_12": ["Manic. 1-2", 0.26, Vector2(0.6, 0.35)],
	"manicotto_sincronizzatore": ["Manicotto", 0.18, Vector2(0.6, 0.35)],
	"rullo_sincronizzatore": ["Rullo", 0.03, Vector2(0.6, 0.35)],
	"molla_sincronizzatore": ["Molla sinc.", 0.03, Vector2(0.6, 0.35)],
	"cursore_sincronizzatore": ["Cursore", 0.07, Vector2(0.6, 0.35)],
	"anello_sincronizzatore": ["Sincroniz.", 0.14, Vector2(0.6, 0.35)],
	"ingranaggio_retro": ["Rinvio retro", 0.14, Vector2(0.6, 0.35)],
	"perno_retro": ["Perno retro", 0.18, Vector2(0.6, 0.35)],
	"cuscinetto_primario": ["Cusc. prim.", 0.13, Vector2(0.6, 0.35)],
	"cuscinetto_secondario": ["Cusc. sec.", 0.15, Vector2(0.6, 0.35)],
	"paraolio_primario": ["Paraolio pr.", 0.08, Vector2(0.6, 0.6)],
	"dado_quinta": ["Dado alberi", 0.08, Vector2(0.6, 0.35)],
	"forcella_12": ["Forc. 1-2", 0.33, Vector2(0.6, 0.35)],
	"forcella_34": ["Forc. 3-4", 0.33, Vector2(0.6, 0.35)],
	"forcella_5": ["Forc. 5", 0.24, Vector2(0.6, 0.35)],
	"asta_5r": ["Asta 5-R", 0.35, Vector2(0.6, 0.35)],
	"leva_retro": ["Leva retro", 0.24, Vector2(0.6, 0.35)],
	"telaio_forcelle": ["Telaio", 0.24, Vector2(0.6, 0.35)],
	"albero_comando": ["Comando", 0.28, Vector2(0.6, 0.35)],
	"vite_telaio_forcelle": ["Vite telaio", 0.09, Vector2(0.6, 0.35)],
	"corona_differenziale": ["Corona", 0.38, Vector2(0.6, 0.35)],
	"scatola_differenziale": ["Scat. diff.", 0.34, Vector2(0.6, 0.35)],
	"planetario": ["Planetario", 0.14, Vector2(0.6, 0.35)],
	"satellite": ["Satellite", 0.11, Vector2(0.6, 0.35)],
	"perno_satelliti": ["Perno sat.", 0.18, Vector2(0.6, 0.35)],
	"vite_corona": ["Vite corona", 0.08, Vector2(0.6, 0.35)],
	"cuscinetto_differenziale": ["Cusc. diff.", 0.15, Vector2(0.6, 0.35)],
	"paraolio_semiasse": ["Paraolio", 0.13, Vector2(0.6, 0.6)],
	"sfera_scatto": ["Sfera scatto", 0.03, Vector2(0.6, 0.35)],
	"molla_scatto": ["Molla scatto", 0.07, Vector2(0.6, 0.35)],
	"tappo_scatto": ["Grano scatto", 0.05, Vector2(0.6, 0.6)],
	"sensore_velocita": ["Velocità", 0.12, Vector2(0.6, 0.35)],
	"anello_semiasse": ["Anello sem.", 0.09, Vector2(0.6, 0.7)],
	"staffa_cavi": ["Staffa cavi", 0.42, Vector2(2.6, 0.5)],
	"vite_staffa_cavi": ["Vite staffa", 0.08, Vector2(0.6, 0.35)],
	"rinvio_selezione": ["Rinvio sel.", 0.17, Vector2(0.6, 0.35)],
	"pedale_frizione": ["Pedale", 0.75, Vector2(-1.0, 0.25)],
	"cavo_frizione": ["Cavo friz.", 0.95, Vector2(-1.0, 0.4)],
	"registro_frizione": ["Registro", 0.07, Vector2(2.6, 0.35)],
	"leva_cambio": ["Leva marce", 0.62, Vector2(-0.8, 0.3)],
	"cavo_innesto": ["Cavo innesto", 0.95, Vector2(-1.0, 0.4)],
	"cavo_selezione": ["Cavo selez.", 0.95, Vector2(-1.0, 0.4)],
	"molletta_cavo": ["Molletta", 0.08, Vector2(0.6, 0.6)],
	"batteria": ["Batteria", 0.5, Vector2(2.6, 0.5)],
	"vaschetta_batteria": ["Vaschetta", 0.42, Vector2(2.6, 0.6)],
	"morsetto_positivo": ["Morsetto +", 0.12, Vector2(2.6, 0.6)],
	"morsetto_negativo": ["Morsetto -", 0.12, Vector2(2.6, 0.6)],
	"cavo_positivo": ["Cavo +", 1.0, Vector2(2.6, 0.4)],
	"cavo_massa": ["Cavo -", 1.6, Vector2(2.6, 0.4)],
	"cavo_alternatore": ["Cavo altern.", 0.75, Vector2(2.6, 0.4)],
	"centralina_vano_motore": ["Fusibili B1", 0.4, Vector2(2.6, 0.6)],
	"fusibile": ["Fusibile", 0.05, Vector2(0.5, 0.3)],
	"maxifusibile": ["Maxi", 0.1, Vector2(0.5, 0.3)],
	"rele": ["Relè", 0.09, Vector2(0.6, 0.4)],
	"centralina_motore": ["Centr. motore", 0.45, Vector2(2.6, 0.4)],
	"body_computer": ["Body comp.", 0.42, Vector2(-0.4, 0.3)],
	"presa_diagnosi": ["Presa diagn.", 0.14, Vector2(-0.4, 0.3)],
	"quadro_strumenti": ["Quadro", 0.65, Vector2(-0.3, 0.25)],
	"blocchetto_accensione": ["Chiave", 0.25, Vector2(-0.6, 0.3)],
	"devioguida": ["Devioguida", 0.55, Vector2(-0.5, 0.4)],
	"faro_ant": ["Faro", 0.6, Vector2(2.7, 0.3)],
	"lampada_h4": ["Lampada H4", 0.17, Vector2(0.6, 0.35)],
	"fanale_post": ["Fanale", 0.65, Vector2(-0.5, 0.25)],
	"clacson": ["Clacson", 0.27, Vector2(2.6, 0.3)],
	"motorino_tergicristallo": ["Tergi", 0.35, Vector2(2.6, 0.5)],
	"pompa_lavavetri": ["Lavavetri", 0.2, Vector2(2.6, 0.3)],
	"sensore_temperatura": ["Temperatura", 0.13, Vector2(-0.6, 0.4)],
	"sensore_pressione": ["Pressione aria", 0.14, Vector2(-0.6, 0.5)],
	"pressostato_olio": ["Press. olio", 0.13, Vector2(-0.6, 0.35)],
	"sensore_detonazione": ["Detonazione", 0.14, Vector2(-0.6, 0.35)],
	"sensore_farfalla": ["Farfalla", 0.14, Vector2(-0.6, 0.5)],
	"attuatore_minimo": ["Minimo", 0.15, Vector2(-0.6, 0.35)],
	"interruttore_retromarcia": ["Retromarcia", 0.13, Vector2(2.4, 0.35)],
	"interruttore_stop": ["Stop", 0.2, Vector2(-0.6, 0.35)],
	"interruttore_freno_mano": ["Freno a mano", 0.12, Vector2(0.6, 0.35)],
	"sensore_abs_post": ["ABS dietro", 0.14, Vector2(2.2, 0.3)],
	"cablaggio_motore": ["Motore", 1.1, Vector2(-0.6, 0.7)],
	"cablaggio_anteriore": ["Anteriore", 2.2, Vector2(2.6, 0.5)],
	"cablaggio_plancia": ["Plancia", 1.5, Vector2(-0.7, 0.5)],
	"cablaggio_posteriore": ["Posteriore", 3.2, Vector2(0.7, 0.6)],
	"impianto_elettrico": ["Elettrico", 4.0, Vector2(0.85, 0.62)],
	"schema_elettrico": ["Schema", 1.0, Vector2(0.0, 0.0)],
	"diagnosi": ["Diagnosi", 1.0, Vector2(0.0, 0.0)],
	"cassetta": ["Attrezzi", 2.7, Vector2(0.3, 0.3)],
	"radiatore": ["Radiatore", 0.95, Vector2(-0.6, 0.3)],
	"elettroventola": ["Ventola", 0.85, Vector2(-0.6, 0.3)],
	"manicotto_superiore": ["Man. alto", 0.55, Vector2(-1.2, 0.4)],
	"manicotto_inferiore": ["Man. basso", 0.38, Vector2(0.9, 0.3)],
	"tubo_acqua": ["Tubo ferro", 0.72, Vector2(0.9, 0.3)],
	"vite_tubo_acqua": ["Vite tubo", 0.07, Vector2(0.6, 0.35)],
	"vite_ventola": ["Vite ventola", 0.07, Vector2(0.6, 0.35)],
	"vite_spurgo_radiatore": ["Vite spurgo", 0.07, Vector2(0.6, 0.35)],
	"gommino_radiatore": ["Gommino", 0.09, Vector2(0.6, 0.5)],
	"vaschetta_acqua": ["Vaschetta", 0.42, Vector2(2.6, 0.35)],
	"tappo_vaschetta": ["Tappo", 0.15, Vector2(0.6, -0.3)],
	"fascetta_grande": ["Fasc. grande", 0.13, Vector2(0.6, 0.6)],
	"fascetta_media": ["Fasc. media", 0.12, Vector2(0.6, 0.6)],
	"serbatoio_benzina": ["Serbatoio", 1.35, Vector2(0.75, 0.55)],
	"pompa_benzina": ["Pompa benz.", 0.62, Vector2(-0.6, 0.35)],
	"guarnizione_pompa": ["Guarnizione", 0.32, Vector2(0.6, 0.6)],
	"ghiera_pompa": ["Ghiera", 0.38, Vector2(0.6, 0.6)],
	"vite_serbatoio": ["Vite serb.", 0.09, Vector2(0.6, 0.35)],
	"bocchettone_benzina": ["Bocchettone", 1.2, Vector2(0.65, 0.3)],
	"tappo_benzina": ["Tappo benz.", 0.18, Vector2(0.6, 0.4)],
	"manicotto_benzina": ["Manicotto", 0.27, Vector2(-0.6, 0.4)],
	"fascetta_benzina": ["Fascetta", 0.15, Vector2(0.6, 0.6)],
	"tubo_mandata": ["Mandata", 3.2, Vector2(0.95, 0.4)],
	"tubo_sfiato_serbatoio": ["Sfiato", 1.2, Vector2(0.65, 0.3)],
	"canister": ["Filtro carb.", 0.48, Vector2(2.4, 0.3)],
	"vite_canister": ["Vite filtro", 0.07, Vector2(0.6, 0.35)],
	"tubo_vapori_serbatoio": ["Vapori serb.", 0.5, Vector2(0.75, 0.4)],
	"tubo_vapori_motore": ["Vapori motore", 3.2, Vector2(0.95, 0.4)],
	"valvola_vapori": ["Valvola vap.", 0.19, Vector2(0.4, 0.4)],
	"tubo_vapori_aspirazione": ["Tubetto", 0.27, Vector2(0.6, 0.4)],
	"interruttore_inerziale": ["Inerziale", 0.18, Vector2(0.6, 0.45)],
	"alimentazione": ["Benzina", 3.4, Vector2(0.95, 0.42)],
	"raffreddamento": ["Raffredd.", 1.55, Vector2(2.45, 0.35)],
	"compressore_clima": ["Compressore", 0.5, Vector2(0.9, 0.35)],
	"puleggia_clima": ["Puleggia", 0.26, Vector2(0.7, 0.3)],
	"bobina_clima": ["Bobina", 0.27, Vector2(0.7, 0.35)],
	"seeger_clima": ["Anello el.", 0.12, Vector2(0.6, 0.5)],
	"piattello_clima": ["Piattello", 0.25, Vector2(0.7, 0.3)],
	"staffa_clima": ["Staffa", 0.65, Vector2(0.6, 0.3)],
	"tenditore_clima": ["Tenditore", 0.24, Vector2(0.7, 0.3)],
	"cinghia_clima": ["Cinghia", 0.85, Vector2(0.7, 0.2)],
	"puleggia_motore_clima": ["Pul. albero", 0.34, Vector2(0.7, 0.3)],
	"alternatore_clima": ["Alternatore", 0.42, Vector2(0.7, 0.3)],
	"supporto_motore_clima": ["Supp. motore", 0.5, Vector2(0.7, 0.3)],
	"radiatore_clima": ["Radiatore", 1.3, Vector2(2.6, 0.3)],
	"elettroventola_clima": ["Ventola", 1.2, Vector2(-0.5, 0.3)],
	"vaschetta_clima": ["Vaschetta", 0.5, Vector2(2.4, 0.4)],
	"condensatore_clima": ["Condensatore", 1.35, Vector2(2.7, 0.3)],
	"filtro_disidratatore": ["Filtro disidr.", 0.42, Vector2(2.6, 0.3)],
	"staffa_filtro_clima": ["Staffa filtro", 0.18, Vector2(2.4, 0.4)],
	"sensore_pressione_clima": ["Sensore pr.", 0.13, Vector2(0.7, 0.35)],
	"tubo_mandata_clima": ["Tubo mandata", 1.3, Vector2(0.9, 0.6)],
	"tubo_aspirazione_clima": ["Tubo aspir.", 0.75, Vector2(0.9, 0.5)],
	"tubo_liquido_clima": ["Tubo liquido", 1.7, Vector2(0.9, 0.6)],
	"valvola_espansione": ["Valvola", 0.2, Vector2(2.5, 0.4)],
	"evaporatore_clima": ["Evaporatore", 0.65, Vector2(0.8, 0.3)],
	"termostato_clima": ["Termostato", 0.28, Vector2(0.7, 0.4)],
	"filtro_abitacolo": ["Filtro abit.", 0.5, Vector2(2.6, 0.3)],
	"scatola_clima": ["Scatola", 1.0, Vector2(0.8, 0.3)],
	"vaschetta_condensa": ["Condensa", 0.65, Vector2(0.7, 0.6)],
	"cablaggio_clima": ["Fili clima", 2.2, Vector2(0.95, 0.6)],
	"comandi_clima": ["Comandi", 0.4, Vector2(-1.2, 0.3)],
	"stazione_clima": ["Stazione", 3.0, Vector2(-0.5, 0.3)],
	"or_clima_grande": ["Anello gr.", 0.09, Vector2(0.6, 0.6)],
	"or_clima_medio": ["Anello medio", 0.075, Vector2(0.6, 0.6)],
	"or_clima_piccolo": ["Anello picc.", 0.06, Vector2(0.6, 0.6)],
	"tappo_alta_clima": ["Tappo alta", 0.1, Vector2(0.6, 0.4)],
	"tappo_bassa_clima": ["Tappo bassa", 0.1, Vector2(0.6, 0.4)],
	"vite_clima_m10": ["Vite M10", 0.24, Vector2(0.6, 0.3)],
	"vite_staffa_clima": ["Vite staffa", 0.14, Vector2(0.6, 0.35)],
	"vite_clima_m6": ["Vite M6", 0.09, Vector2(0.6, 0.35)],
	"vite_valvola_clima": ["Vite valvola", 0.2, Vector2(0.6, 0.3)],
	"vite_piattello_clima": ["Vite piatt.", 0.09, Vector2(0.6, 0.35)],
	"vite_condensa_clima": ["Vite cond.", 0.07, Vector2(0.6, 0.35)],
	"dado_clima_m6": ["Dado M6", 0.06, Vector2(0.6, 0.6)],
	"clima": ["Clima", 1.75, Vector2(0.75, 0.42)],
	"tubo_scarico_centrale": ["Tubo centr.", 2.6, Vector2(0.9, 0.3)],
	"silenziatore_post": ["Silenziatore", 1.15, Vector2(-0.6, -0.55)],
	"guarnizione_scarico": ["Guarnizione", 0.18, Vector2(0.6, 0.8)],
	"dado_scarico": ["Dado", 0.06, Vector2(0.6, 0.6)],
	"fascetta_scarico": ["Collare sil.", 0.2, Vector2(2.4, 0.4)],
	"fascetta_catalizzatore": ["Collare cat.", 0.2, Vector2(2.4, 0.4)],
	"gommino_scarico": ["Gommino", 0.14, Vector2(0.5, 0.4)],
	"gancio_scarico": ["Gancio", 0.17, Vector2(0.7, 0.2)],
	"paracalore_scarico": ["Paracalore", 0.32, Vector2(2.5, 0.35)],
	"vite_paracalore": ["Vite parac.", 0.06, Vector2(0.6, 0.35)],
	"staffa_catalizzatore": ["Staffa cat.", 0.18, Vector2(2.4, 0.35)],
	"vite_staffa_scarico": ["Vite staffa", 0.07, Vector2(0.6, 0.35)],
	"paracalore_pianale": ["Scudo pavim.", 0.95, Vector2(0.8, -0.3)],
	"scarico": ["Scarico", 3.6, Vector2(0.95, 0.35)],
	"longherone_ant": ["Puntone", 0.65, Vector2(2.6, 0.35)],
	"traversa_rinforzo_ant": ["Trav. rinforzo", 1.5, Vector2(2.7, 0.3)],
	"traversa_superiore_ant": ["Trav. alta", 1.3, Vector2(2.7, 0.45)],
	"staffa_radiatore": ["Staffa rad.", 0.2, Vector2(-0.6, 0.5)],
	"supporto_batteria": ["Supp. batteria", 0.6, Vector2(2.6, 0.6)],
	"staffa_batteria": ["Fascia batt.", 0.45, Vector2(2.4, 0.35)],
	"pianale": ["Pianale", 3.6, Vector2(0.8, 0.6)],
	"vite_scocca_m6": ["Vite M6", 0.07, Vector2(0.6, 0.35)],
	"vite_scocca_m8": ["Vite M8", 0.09, Vector2(0.6, 0.35)],
	"vite_scocca_m10": ["Vite M10", 0.11, Vector2(0.6, 0.35)],
	"cofano_ant": ["Cofano", 2.0, Vector2(2.5, 0.6)],
	"cerniera_cofano": ["Cerniera", 0.24, Vector2(2.3, 0.4)],
	"asta_cofano": ["Asta", 0.9, Vector2(2.2, 0.4)],
	"tampone_cofano": ["Tampone", 0.13, Vector2(2.4, 0.3)],
	"serratura_cofano": ["Serratura", 0.26, Vector2(2.75, 0.3)],
	"cavo_cofano": ["Cavo", 1.9, Vector2(2.3, 0.5)],
	"griglia_ant": ["Griglia", 1.2, Vector2(2.7, 0.3)],
	"paraurti_ant": ["Paraurti", 2.2, Vector2(2.6, 0.3)],
	"fendinebbia": ["Fendinebbia", 0.24, Vector2(2.6, 0.25)],
	"cornice_fendinebbia": ["Cornice", 0.42, Vector2(2.6, 0.25)],
	"portatarga_ant": ["Portatarga", 0.6, Vector2(2.7, 0.2)],
	"targa_ant": ["Targa", 0.55, Vector2(2.9, 0.1)],
	"parafango_ant": ["Parafango", 1.5, Vector2(2.2, 0.25)],
	"passaruota_ant": ["Passaruota", 1.1, Vector2(0.9, 0.2)],
	"ossatura_parafango": ["Longherina", 1.6, Vector2(2.2, 0.3)],
	"vite_carrozzeria_m6": ["Vite M6", 0.07, Vector2(0.6, 0.35)],
	"vite_cerniera_m8": ["Vite M8", 0.09, Vector2(0.6, 0.35)],
	"vite_paraurti": ["Vite T30", 0.08, Vector2(0.6, 0.7)],
	"vite_autofilettante": ["Autofil.", 0.07, Vector2(0.6, 0.35)],
	"filtro_aria": ["Filtro aria", 0.42, Vector2(2.6, 0.6)],
	"scatola_filtro": ["Scat. filtro", 0.6, Vector2(2.6, 0.7)],
	"coperchio_filtro": ["Coperchio", 0.6, Vector2(2.6, 0.6)],
	"gancio_filtro": ["Gancio", 0.08, Vector2(1.9, 0.3)],
	"guarnizione_farfalla": ["Anello", 0.11, Vector2(2.4, 0.6)],
	"vite_filtro_aria": ["Vite M6", 0.07, Vector2(0.6, 0.35)],
	"manicotto_aria": ["Soffietto", 0.6, Vector2(2.2, 0.4)],
	"presa_aria": ["Presa aria", 0.24, Vector2(2.5, 0.4)],
	"tubo_vapori_olio": ["Vapori olio", 0.28, Vector2(1.2, 0.3)],
	"radiatore_riscaldamento": ["Radiatore", 0.42, Vector2(-0.8, 0.3)],
	"tubi_riscaldamento": ["Tubi", 0.4, Vector2(-1.2, 0.35)],
	"riparo_tubi": ["Riparo", 0.4, Vector2(-1.2, 0.3)],
	"guarnizione_paratia": ["Spugna", 0.6, Vector2(2.6, 0.2)],
	"mezza_scatola_dx": ["Metà destra", 0.75, Vector2(0.7, 0.3)],
	"mezza_scatola_sx": ["Metà sin.", 0.75, Vector2(-0.8, 0.3)],
	"sportello_miscela": ["Miscela", 0.4, Vector2(-0.8, 0.3)],
	"sportelli_aria": ["Sportelli", 0.6, Vector2(-0.8, 0.3)],
	"ventola_abitacolo": ["Ventola", 0.32, Vector2(0.8, 0.3)],
	"resistenza_ventola": ["Resistenza", 0.17, Vector2(-1.0, 0.4)],
	"comandi_riscaldatore": ["Comandi", 0.36, Vector2(0.25, 0.25)],
	"cavi_riscaldatore": ["Cavi", 0.55, Vector2(-0.7, 0.4)],
	"manicotto_riscaldamento": ["Mandata", 0.65, Vector2(-1.6, 0.3)],
	"manicotto_ritorno": ["Ritorno", 0.95, Vector2(-2.2, 0.5)],
	"fascetta_riscaldamento": ["Fascetta", 0.08, Vector2(0.6, 0.5)],
	"vite_riscaldatore": ["Vite plast.", 0.07, Vector2(0.6, 0.35)],
	"vite_spurgo_riscaldamento": ["Vite spurgo", 0.07, Vector2(0.6, 0.35)],
	"rivestimento_plancia": ["Plancia", 1.7, Vector2(-0.4, 0.3)],
	"cornice_quadro": ["Cornice", 0.55, Vector2(-0.4, 0.3)],
	"cassetto_plancia": ["Cassetto", 0.6, Vector2(0.4, 0.35)],
	"autoradio": ["Autoradio", 0.42, Vector2(-0.6, 0.35)],
	"altoparlante": ["Altoparlante", 0.42, Vector2(2.2, 0.35)],
	"vite_altoparlante": ["Vite M5", 0.05, Vector2(0.6, 0.35)],
	"antenna": ["Antenna", 0.75, Vector2(0.6, 0.2)],
	"dado_antenna": ["Dado M10", 0.06, Vector2(0.6, 0.6)],
	"cavo_antenna": ["Cavo antenna", 2.0, Vector2(-0.6, 0.4)],
	"airbag_guida": ["Airbag guida", 0.28, Vector2(-0.6, 0.6)],
	"airbag_passeggero": ["Airbag pass.", 0.45, Vector2(-0.75, 0.4)],
	"staffa_airbag": ["Staffa airbag", 0.55, Vector2(0.6, 0.35)],
	"vite_airbag": ["Vite airbag", 0.05, Vector2(0.6, 0.35)],
	"centralina_airbag": ["Centralina M60", 0.36, Vector2(0.6, 0.6)],
	"dado_airbag": ["Dado M6", 0.04, Vector2(0.6, 0.6)],
	"interruttore_airbag": ["Interr. airbag", 0.12, Vector2(-0.8, 0.35)],
	"vano_plancia": ["Vano centr.", 0.5, Vector2(-0.4, 0.6)],
	"bocchetta_plancia": ["Bocchetta", 0.2, Vector2(0.6, 0.6)],
	"condotto_centrale": ["Cond. centr.", 0.5, Vector2(-0.6, 0.3)],
	"condotto_laterale": ["Cond. later.", 0.8, Vector2(-0.5, 0.3)],
	"condotto_parabrezza": ["Cond. vetro", 0.9, Vector2(-0.5, 0.4)],
	"condotto_piedi": ["Cond. piedi", 0.55, Vector2(-0.6, -0.3)],
	"traversa_plancia": ["Traversa", 1.7, Vector2(-0.6, 0.3)],
	"montante_plancia": ["Montante", 0.6, Vector2(-1.2, 0.2)],
	"vite_traversa_plancia": ["Vite M8", 0.08, Vector2(0.6, 0.35)],
	"dado_piantone": ["Dado M8", 0.05, Vector2(0.6, 0.6)],
	"vite_plancia": ["Vite plancia", 0.07, Vector2(0.6, 0.35)],
	"paratia": ["Paratia", 1.6, Vector2(1.9, 0.3)],
	"tunnel_pianale": ["Dorso", 0.6, Vector2(0.6, 0.5)],
	"sottoporta": ["Sottoporta", 1.6, Vector2(0.5, 0.3)],
	"fiancata": ["Fiancata", 3.0, Vector2(0.25, 0.12)],
	"tetto": ["Tetto", 2.6, Vector2(2.2, 0.6)],
	"passaruota_post": ["Passaruota", 0.9, Vector2(2.2, 0.5)],
	"pannello_coda": ["Coda", 1.6, Vector2(-1.1, 0.35)],
	"porta_ant": ["Porta ant.", 1.6, Vector2(0.3, 0.15)],
	"porta_post": ["Porta post.", 1.6, Vector2(0.3, 0.15)],
	"vetro_porta_ant": ["Vetro ant.", 1.1, Vector2(0.4, 0.2)],
	"vetro_porta_post": ["Vetro post.", 1.1, Vector2(0.4, 0.2)],
	"vetro_laterale": ["Vetrino", 0.6, Vector2(0.4, 0.2)],
	"cerniera_porta": ["Cerniera", 0.2, Vector2(0.8, 0.35)],
	"maniglia_porta": ["Maniglia", 0.3, Vector2(0.35, 0.25)],
	"specchio_est": ["Specchio", 0.45, Vector2(-0.9, 0.2)],
	"portellone": ["Portellone", 1.7, Vector2(-1.2, 0.2)],
	"lunotto": ["Lunotto", 1.4, Vector2(-1.2, 0.2)],
	"parabrezza": ["Parabrezza", 1.8, Vector2(1.9, 0.35)],
	"griglia_parabrezza": ["Base vetro", 1.4, Vector2(1.9, 0.6)],
	"paraurti_post": ["Paraurti post.", 2.0, Vector2(-1.0, 0.3)],
	"sportello_benzina": ["Sportello", 0.25, Vector2(0.4, 0.2)],
	"guarnizione_porta_ant": ["Guarn. ant.", 1.8, Vector2(0.5, 0.2)],
	"guarnizione_porta_post": ["Guarn. post.", 1.8, Vector2(0.5, 0.2)],
	"cilindretto_porta": ["Cilindretto", 0.42, Vector2(0.9, 0.25)],
	"tirante_porta": ["Tirante", 0.13, Vector2(2.4, 0.35)],
	"serratura_porta": ["Serratura", 0.34, Vector2(2.7, 0.25)],
	"scontrino_porta": ["Scontrino", 0.15, Vector2(2.5, 0.35)],
	"vite_scontrino": ["Vite scontr.", 0.07, Vector2(0.6, 0.35)],
	"vite_serratura_porta": ["Vite serr.", 0.07, Vector2(0.6, 0.35)],
	"alzacristallo_ant": ["Alzacr. el.", 0.65, Vector2(2.6, 0.2)],
	"alzacristallo_post": ["Alzacr. man.", 0.65, Vector2(2.6, 0.2)],
	"dado_alzacristallo": ["Dado M6", 0.04, Vector2(0.6, 0.6)],
	"maniglia_interna": ["Man. interna", 0.22, Vector2(2.8, 0.2)],
	"manovella_vetro": ["Manovella", 0.22, Vector2(2.7, 0.25)],
	"cablaggio_porta_ant": ["Fili ant.", 1.0, Vector2(2.5, 0.3)],
	"cablaggio_porta_post": ["Fili post.", 0.9, Vector2(2.5, 0.3)],
	"interruttore_alzacristallo": ["Int. vetri", 0.12, Vector2(0.5, 0.35)],
	"pulsantiera_plancia": ["Pulsantiera", 0.28, Vector2(0.25, 0.3)],
	"cablaggio_fendinebbia": ["Fendinebbia", 1.6, Vector2(2.4, 0.5)],
	"cablaggio_porte": ["Porte", 2.3, Vector2(-0.5, 0.5)],
	"serratura_portellone": ["Serratura", 0.26, Vector2(2.7, 0.3)],
	"scontrino_portellone": ["Scontrino", 0.2, Vector2(2.3, 0.35)],
	"vite_scontrino_portellone": ["Vite scontr.", 0.07, Vector2(0.6, 0.35)],
	"vite_portellone": ["Vite M6", 0.07, Vector2(0.6, 0.35)],
	"molla_gas_portellone": ["Molla a gas", 0.6, Vector2(-0.6, 0.15)],
	"perno_molla_gas": ["Perno a sfera", 0.08, Vector2(0.6, 0.3)],
	"motorino_tergilunotto": ["Tergilunotto", 0.36, Vector2(2.6, 0.3)],
	"braccio_tergilunotto": ["Spazzola", 0.62, Vector2(-1.4, 0.25)],
	"dado_tergilunotto": ["Dado tergi", 0.05, Vector2(0.6, 0.6)],
	"cablaggio_portellone": ["Fili", 1.3, Vector2(2.5, 0.25)],
	"pannello_portellone": ["Pannello", 1.3, Vector2(2.4, 0.2)],
	"bottone_portellone": ["Bottone", 0.05, Vector2(0.6, 0.35)],
	"cerniera_portellone": ["Cerniera", 0.2, Vector2(-0.8, 0.35)],
	"vite_cerniera_portellone": ["Vite M8", 0.07, Vector2(0.6, 0.35)],
	"dado_portellone": ["Dado M6", 0.04, Vector2(0.6, 0.6)],
	"tampone_portellone": ["Tampone", 0.08, Vector2(0.6, 0.35)],
	"serbatoio_lavavetri": ["Serbatoio", 1.2, Vector2(-0.6, 0.2)],
	"vite_lavavetri": ["Vite serb.", 0.07, Vector2(0.6, 0.35)],
	"tubo_lavacristallo": ["Tubo acqua", 1.5, Vector2(2.6, 0.5)],
	"ugello_lavacristallo": ["Ugello", 0.07, Vector2(2.6, 0.5)],
	"tiranteria_tergicristallo": ["Tiranteria", 1.3, Vector2(2.6, 0.7)],
	"vite_tergicristallo": ["Vite M6", 0.07, Vector2(0.6, 0.35)],
	"dado_tergicristallo": ["Dado M8", 0.07, Vector2(0.6, 0.35)],
	"braccio_tergicristallo_guida": ["Braccio sx", 0.95, Vector2(2.6, 0.7)],
	"braccio_tergicristallo_pass": ["Braccio dx", 0.8, Vector2(2.6, 0.7)],
	"spazzola_tergicristallo_guida": ["Spazzola sx", 1.2, Vector2(2.6, 0.7)],
	"spazzola_tergicristallo_pass": ["Spazzola dx", 0.9, Vector2(2.6, 0.7)],
	"ugello_lavalunotto": ["Ugello", 0.07, Vector2(-1.1, 0.35)],
	"tubo_lavalunotto": ["Tubo acqua", 3.6, Vector2(0.6, 0.3)],
	"guarnizione_portellone": ["Guarnizione", 1.7, Vector2(-0.8, 0.25)],
	"maniglia_portellone": ["Maniglione", 0.6, Vector2(-1.3, -0.35)],
	"luce_targa": ["Luce targa", 0.14, Vector2(-1.2, -0.5)],
	"lampada_c5w": ["C5W", 0.07, Vector2(0.6, 0.35)],
	"targa_post": ["Targa post.", 0.7, Vector2(-1.3, 0.15)],
	"terzo_stop": ["Terzo stop", 0.36, Vector2(-1.2, 0.3)],
	"lampada_w5w": ["W5W", 0.06, Vector2(0.6, 0.35)],
	"lampada_p21w": ["P21W", 0.11, Vector2(0.6, 0.35)],
	"plafoniera_ant": ["Plafoniera", 0.2, Vector2(0.5, -0.5)],
	"plafoniera_bagagliaio": ["Luce bagagl.", 0.14, Vector2(0.9, 0.25)],
	"specchietto_int": ["Specchietto", 0.45, Vector2(0.6, 0.3)],
	"aletta_parasole": ["Aletta", 0.6, Vector2(0.6, 0.3)],
	"maniglia_tetto": ["Maniglia tetto", 0.38, Vector2(0.6, 0.3)],
	"soglia": ["Soglia", 1.0, Vector2(0.6, 0.3)],
	"raccordo_soglia": ["Raccordo", 0.5, Vector2(0.6, 0.3)],
	"rivestimento_montante_ant": ["Mont. ant.", 0.6, Vector2(-0.7, 0.3)],
	"rivestimento_montante_sup": ["Mont. alto", 0.95, Vector2(-0.7, 0.3)],
	"rivestimento_montante_inf": ["Mont. basso", 0.5, Vector2(-0.7, 0.3)],
	"pannello_laterale_post": ["Pann. lato", 0.6, Vector2(-0.7, 0.3)],
	"rivestimento_quarto": ["Finestrino", 0.95, Vector2(-0.7, 0.3)],
	"rivestimento_bagagliaio": ["Fianco bag.", 0.7, Vector2(-0.7, 0.3)],
	"ruota_scorta": ["Scorta", 0.85, Vector2(0.5, 0.6)],
	"fermo_ruota_scorta": ["Fermo", 0.2, Vector2(0.6, 0.35)],
	"contenitore_attrezzi": ["Attrezzi", 0.5, Vector2(0.5, 0.8)],
	"cric": ["Cric", 0.36, Vector2(0.8, 0.4)],
	"tappeto_bagagliaio": ["Coperchio", 1.3, Vector2(0.6, 0.3)],
	"cintura_post": ["Cintura post.", 0.9, Vector2(-0.7, 0.3)],
	"fibbia_post": ["Fibbia", 0.45, Vector2(0.6, 0.3)],
	"vite_cintura_post": ["Vite M10", 0.09, Vector2(0.6, 0.3)],
	"vite_rivestimento": ["Vite M5", 0.07, Vector2(0.6, 0.3)],
	"mostrina_tunnel": ["Mostrina", 0.32, Vector2(0.6, 0.45)],
	"presa_accendisigari": ["Presa 12 V", 0.17, Vector2(0.6, 0.5)],
	"accendisigari": ["Accendisigari", 0.12, Vector2(0.6, -0.3)],
	"tappeto_pavimento": ["Tappeto", 1.9, Vector2(0.6, 0.6)],
	"freccia_laterale": ["Freccia lat.", 0.16, Vector2(0.4, 0.25)],
	"lampada_wy5w": ["WY5W", 0.06, Vector2(0.6, 0.35)],
	"lampada_py21w": ["PY21W", 0.11, Vector2(0.6, 0.35)],
	"cablaggio_airbag": ["Cavi airbag", 2.4, Vector2(-0.6, 0.5)],
	"cablaggio_frecce": ["Frecce", 4.0, Vector2(-0.6, 0.5)],
	"vite_cerniera_porta": ["Vite M8", 0.08, Vector2(0.6, 0.35)],
	"vite_paraurti_post": ["Vite M6", 0.07, Vector2(0.6, 0.35)],
	"sedile_ant": ["Sedile ant.", 1.2, Vector2(0.8, 0.25)],
	"guida_sedile": ["Guida", 0.7, Vector2(0.6, 0.4)],
	"poggiatesta": ["Poggiatesta", 0.5, Vector2(0.9, 0.25)],
	"sedile_post": ["Seduta post.", 1.5, Vector2(0.9, 0.4)],
	"schienale_post": ["Schienale", 1.6, Vector2(0.9, 0.25)],
	"cintura_ant": ["Cintura", 1.4, Vector2(2.8, 0.15)],
	"pannello_porta_ant": ["Pannello ant.", 1.3, Vector2(2.8, 0.2)],
	"pannello_porta_post": ["Pannello post.", 1.2, Vector2(2.8, 0.2)],
	"mobiletto": ["Mobiletto", 0.7, Vector2(0.5, 0.5)],
	"cielo_tetto": ["Cielo", 2.8, Vector2(0.6, -0.4)],
	"mensola_bagagli": ["Mensola", 1.4, Vector2(-0.8, 0.5)],
	"vite_sedile": ["Vite M8", 0.08, Vector2(0.6, 0.35)],
	"vite_cintura": ["Vite 7/16", 0.09, Vector2(0.6, 0.35)],
	"cellula": ["Cellula", 4.4, Vector2(2.3, 0.35)],
	"porte": ["Porte", 4.6, Vector2(2.2, 0.3)],
	"interni": ["Interni", 3.6, Vector2(0.4, 0.3)],
	"tergi": ["Tergi e lavavetri", 2.8, Vector2(2.6, 0.5)],
	"plancia": ["Plancia", 2.2, Vector2(-0.45, 0.3)],
	"aria": ["Aria", 1.95, Vector2(-2.35, 0.45)],
	"carrozzeria": ["Carrozz.", 3.6, Vector2(2.45, 0.35)],
	"scocca": ["Scocca", 4.7, Vector2(2.2, 0.55)],
	"comandi": ["Comandi", 1.35, Vector2(-0.95, 0.4)],
	"cambio": ["Cambio", 1.5, Vector2(2.6, 0.3)],
	"motore": ["Motore", 1.75, Vector2(0.62, 0.28)],
	"sospensione_post": ["Assale dietro", 0.95, Vector2(1.0, 0.02)],
	"sterzo": ["Sterzo", 2.0, Vector2(-1.0, 0.32)],
	"impianto_freni": ["Freni", 3.5, Vector2(0.72, 0.6)],
	"posteriore": ["Freno dietro", 0.62, Vector2(0.55, 0.2)],
	"banco": ["Al banco", 1.15, Vector2(0.35, 0.12)],
	"montati": ["Davanti", 0.76, Vector2(0.55, 0.2)],
}
## Pulsanti divisi per gruppo: se ne vede uno alla volta.
const GRUPPI := {
	"Ruota": ["cerchio_ant", "pneumatico_ant", "bullone_ruota", "mozzo_ant", "cuscinetto_ruota_ant", "anello_cuscinetto_ant"],
	"Freno": ["disco_freno_ant", "pastiglia_freno_ant", "pinza_freno_ant", "pistoncino_freno_ant", "perno_guida_pinza_ant", "supporto_pinza_ant", "vite_supporto_ant",
		"perno_inferiore_pinza_ant", "coppiglia_pinza_ant", "tubo_freno_ant", "raccordo_tubo_freno_ant", "vite_spina_disco_ant", "vite_disco_ant"],
	"Sospens.": ["montante_ant", "bullone_montante_ant", "dado_montante_ant", "ammortizzatore_ant", "molla_ant", "piattello_superiore_ant", "cuscinetto_ammortizzatore_ant",
		"supporto_ammortizzatore_ant", "tampone_ant", "cuffia_ammortizzatore_ant", "dado_stelo_ant", "dado_duomo_ant", "scodellino_duomo_ant", "duomo_ant"],
	"Braccio": ["braccio_ant", "bullone_sfera_ant", "dado_sfera_ant", "bullone_braccio_ant", "bullone_braccio_ant_post", "culla_ant", "bielletta_ant", "dado_bielletta_ant", "barra_stabilizzatrice_ant"],
	"Sterzo": ["testina_sterzo_ant", "dado_testina_ant", "tirante_sterzo_ant", "cuffia_sterzo_ant", "scatola_sterzo_ant", "vite_scatola_sterzo", "traversa_ant", "albero_sterzo", "bullone_snodo_sterzo", "piantone_sterzo", "volante", "vite_volante"],
	"Impianto": ["pedale_freno", "servofreno", "tubo_depressione", "dado_servofreno", "pompa_freni", "dado_pompa_freni", "serbatoio_freni", "centralina_abs", "tubi_freno", "fascetta_tubi_freno", "tubo_freno_post", "tubo_assale_post", "leva_freno_mano", "cavo_freno_mano", "bottiglia_spurgo"],
	"Semiasse": ["semiasse_ant", "dado_semiasse_ant", "sensore_abs_ant", "vite_sensore_ant"],
	"Tamburo": ["tamburo_post", "ganascia_post", "cilindretto_post", "registro_post", "leva_freno_mano_post", "cavo_freno_mano_post", "molla_superiore_post", "molla_inferiore_post",
		"fermo_ganascia_post", "piatto_post", "mozzo_post", "dado_mozzo_post", "coperchietto_post", "vite_cilindretto_post", "fuso_post"],
	"Assale": ["assale_post", "molla_post", "ammortizzatore_post", "boccola_assale_post", "staffa_assale_post", "tampone_post", "piattello_molla_post", "vite_ammortizzatore_post", "bullone_ammortizzatore_post",
		"bullone_boccola_post", "dado_assale_post", "vite_staffa_assale_post", "scocca_post"],
	"Blocco": ["blocco_motore", "cappello_banco", "vite_banco", "semicuscinetto_banco", "albero_motore", "biella", "vite_biella", "semicuscinetto_biella", "pistone", "fasce_pistone",
		"pompa_olio", "valvola_olio", "vite_pompa_olio", "pescante_olio", "coppa_olio", "vite_coppa", "tappo_coppa", "filtro_olio", "flangia_paraolio", "volano", "vite_volano", "astina_olio"],
	"Testata": ["testata", "guarnizione_testata", "vite_testata", "albero_camme", "cappello_camme", "vite_camme", "valvola_aspirazione",
		"valvola_scarico", "molla_valvola", "piattello_valvola", "paraolio_valvola", "punteria", "coperchio_punterie", "vite_coperchio"],
	"Distrib.": ["cinghia_distribuzione", "tenditore", "dado_tenditore", "pompa_acqua", "vite_pompa_acqua", "puleggia_camme",
		"vite_puleggia_camme", "ingranaggio_albero_motore", "vite_ingranaggio", "carter_distribuzione", "vite_carter", "puleggia_albero_motore", "vite_puleggia"],
	"Accessori": ["candela", "bobina_accensione", "collettore_aspirazione", "corpo_farfallato", "rampa_iniettori", "collettore_scarico", "dado_collettore", "sonda_lambda",
		"alternatore", "cinghia_servizi", "motorino_avviamento", "termostato", "sensore_giri", "sensore_fase", "supporto_motore", "vite_accessori"],
	"Frizione": ["disco_frizione", "spingidisco", "reggispinta", "forcella_frizione", "vite_spingidisco"],
	"Cambio": ["campana_cambio", "scatola_cambio", "coperchio_quinta", "supporto_cambio", "tappo_cambio", "vite_campana", "vite_cambio", "vite_coperchio_quinta", "vite_supporto_cambio",
		"forcella_12", "forcella_34", "forcella_5", "asta_5r", "leva_retro", "telaio_forcelle", "albero_comando", "vite_telaio_forcelle", "staffa_cavi", "vite_staffa_cavi", "rinvio_selezione", "sfera_scatto", "molla_scatto", "tappo_scatto"],
	"Comandi": ["pedale_frizione", "cavo_frizione", "registro_frizione", "leva_cambio", "cavo_innesto", "cavo_selezione", "molletta_cavo"],
	"Marce": ["albero_primario", "albero_secondario", "ingranaggio_prima", "ingranaggio_seconda", "ingranaggio_terza", "ingranaggio_quarta", "ingranaggio_quinta", "conduttore_quinta", "mozzo_12", "mozzo_34", "mozzo_5", "manicotto_12", "manicotto_sincronizzatore", "rullo_sincronizzatore", "molla_sincronizzatore", "cursore_sincronizzatore", "anello_sincronizzatore", "ingranaggio_retro", "perno_retro", "cuscinetto_primario", "cuscinetto_secondario", "paraolio_primario", "dado_quinta"],
	"Differenz.": ["corona_differenziale", "scatola_differenziale", "planetario", "satellite", "perno_satelliti", "vite_corona", "cuscinetto_differenziale", "paraolio_semiasse", "anello_semiasse", "sensore_velocita"],
	"Batteria": ["batteria", "vaschetta_batteria", "morsetto_positivo", "morsetto_negativo", "cavo_positivo", "cavo_massa", "cavo_alternatore", "centralina_vano_motore", "fusibile", "maxifusibile", "rele", "cablaggio_motore", "cablaggio_anteriore", "cablaggio_plancia", "cablaggio_posteriore", "cablaggio_fendinebbia", "cablaggio_porte", "cablaggio_frecce", "cablaggio_airbag"],
	"Elettrico": ["centralina_motore", "body_computer", "presa_diagnosi", "quadro_strumenti", "blocchetto_accensione", "devioguida", "faro_ant", "lampada_h4", "fanale_post", "freccia_laterale", "lampada_py21w", "lampada_p21w", "lampada_wy5w", "clacson", "motorino_tergicristallo", "pompa_lavavetri", "interruttore_alzacristallo", "pulsantiera_plancia"],
	"Sensori": ["sensore_temperatura", "sensore_pressione", "pressostato_olio", "sensore_detonazione", "sensore_farfalla", "attuatore_minimo", "interruttore_retromarcia", "interruttore_stop", "interruttore_freno_mano", "sensore_abs_post", "sonda_valle"],
	"Raffredd.": ["radiatore", "elettroventola", "vite_ventola", "vite_spurgo_radiatore", "gommino_radiatore", "manicotto_superiore", "manicotto_inferiore", "tubo_acqua", "vite_tubo_acqua",
		"vaschetta_acqua", "tappo_vaschetta", "fascetta_grande", "fascetta_media"],
	"Benzina": ["serbatoio_benzina", "pompa_benzina", "guarnizione_pompa", "ghiera_pompa", "vite_serbatoio", "bocchettone_benzina", "tappo_benzina", "manicotto_benzina", "fascetta_benzina", "tubo_mandata",
		"tubo_sfiato_serbatoio", "canister", "vite_canister", "tubo_vapori_serbatoio", "tubo_vapori_motore", "valvola_vapori", "tubo_vapori_aspirazione", "interruttore_inerziale"],
	"Scarico": ["tubo_scarico_centrale", "silenziatore_post", "guarnizione_scarico", "dado_scarico", "fascetta_catalizzatore", "fascetta_scarico", "gommino_scarico", "gancio_scarico", "paracalore_scarico", "vite_paracalore", "staffa_catalizzatore", "vite_staffa_scarico", "paracalore_pianale"],
	"Scocca": ["longherone_ant", "traversa_rinforzo_ant", "traversa_superiore_ant", "staffa_radiatore", "supporto_batteria", "staffa_batteria", "pianale", "vite_scocca_m6", "vite_scocca_m8", "vite_scocca_m10"],
	"Carrozz.": ["cofano_ant", "cerniera_cofano", "asta_cofano", "tampone_cofano", "serratura_cofano", "cavo_cofano", "griglia_ant", "paraurti_ant", "fendinebbia", "cornice_fendinebbia", "portatarga_ant", "targa_ant", "parafango_ant", "passaruota_ant", "ossatura_parafango", "vite_carrozzeria_m6", "vite_cerniera_m8", "vite_paraurti", "vite_autofilettante"],
	"Tergi": ["tiranteria_tergicristallo", "braccio_tergicristallo_guida", "braccio_tergicristallo_pass", "spazzola_tergicristallo_guida", "spazzola_tergicristallo_pass", "dado_tergicristallo", "vite_tergicristallo", "serbatoio_lavavetri", "vite_lavavetri", "tubo_lavacristallo", "ugello_lavacristallo"],
	"Aria": ["filtro_aria", "scatola_filtro", "coperchio_filtro", "gancio_filtro", "guarnizione_farfalla", "vite_filtro_aria", "manicotto_aria", "presa_aria", "tubo_vapori_olio"],
	"Riscald.": ["radiatore_riscaldamento", "tubi_riscaldamento", "riparo_tubi", "guarnizione_paratia", "mezza_scatola_dx", "mezza_scatola_sx", "sportello_miscela", "sportelli_aria", "ventola_abitacolo", "resistenza_ventola", "comandi_riscaldatore", "cavi_riscaldatore", "manicotto_riscaldamento", "manicotto_ritorno", "fascetta_riscaldamento", "vite_riscaldatore", "vite_spurgo_riscaldamento"],
	"Plancia": ["rivestimento_plancia", "cornice_quadro", "cassetto_plancia", "vano_plancia", "bocchetta_plancia", "condotto_centrale", "condotto_laterale", "condotto_parabrezza", "condotto_piedi", "traversa_plancia", "montante_plancia", "vite_traversa_plancia", "dado_piantone", "vite_plancia"],
	"Radio": ["autoradio", "altoparlante", "vite_altoparlante", "antenna", "dado_antenna", "cavo_antenna"],
	"Airbag": ["airbag_guida", "airbag_passeggero", "staffa_airbag", "vite_airbag", "centralina_airbag", "dado_airbag", "interruttore_airbag"],
	"Cellula": ["paratia", "tunnel_pianale", "sottoporta", "fiancata", "tetto", "passaruota_post", "pannello_coda"],
	"Porte": ["porta_ant", "porta_post", "serratura_porta", "scontrino_porta", "alzacristallo_ant", "alzacristallo_post", "maniglia_interna", "manovella_vetro", "cablaggio_porta_ant", "cablaggio_porta_post", "vite_serratura_porta", "vite_scontrino", "dado_alzacristallo", "vetro_porta_ant", "vetro_porta_post", "vetro_laterale", "cerniera_porta", "tirante_porta", "guarnizione_porta_ant", "guarnizione_porta_post", "maniglia_porta", "cilindretto_porta", "specchio_est", "parabrezza", "griglia_parabrezza", "paraurti_post", "sportello_benzina", "vite_cerniera_porta", "vite_paraurti_post"],
	"Portell.": ["portellone", "serratura_portellone", "scontrino_portellone", "molla_gas_portellone", "perno_molla_gas", "motorino_tergilunotto", "braccio_tergilunotto", "cablaggio_portellone", "vite_portellone", "vite_scontrino_portellone", "dado_tergilunotto", "pannello_portellone", "bottone_portellone", "cerniera_portellone", "vite_cerniera_portellone", "dado_portellone", "guarnizione_portellone", "tampone_portellone", "ugello_lavalunotto", "tubo_lavalunotto", "maniglia_portellone", "luce_targa", "lampada_c5w", "targa_post", "terzo_stop", "lampada_w5w", "lunotto"],
	"Interni": ["sedile_ant", "guida_sedile", "poggiatesta", "sedile_post", "schienale_post", "cintura_ant", "mobiletto", "mensola_bagagli", "plafoniera_ant", "plafoniera_bagagliaio", "presa_accendisigari", "accendisigari", "ruota_scorta", "contenitore_attrezzi", "cric", "fermo_ruota_scorta", "specchietto_int", "aletta_parasole", "maniglia_tetto", "cintura_post", "fibbia_post", "vite_cintura_post", "vite_sedile", "vite_cintura"],
	"Rivestim.": ["soglia", "raccordo_soglia", "rivestimento_montante_ant", "rivestimento_montante_sup", "rivestimento_montante_inf", "pannello_laterale_post", "rivestimento_quarto", "rivestimento_bagagliaio", "tappeto_bagagliaio", "tappeto_pavimento", "cielo_tetto", "pannello_porta_ant", "pannello_porta_post", "mostrina_tunnel", "vite_rivestimento"],
	"Clima": ["compressore_clima", "puleggia_clima", "bobina_clima", "seeger_clima", "piattello_clima", "staffa_clima", "tenditore_clima", "cinghia_clima", "puleggia_motore_clima", "alternatore_clima", "supporto_motore_clima", "radiatore_clima", "elettroventola_clima", "vaschetta_clima", "condensatore_clima", "filtro_disidratatore", "staffa_filtro_clima", "sensore_pressione_clima", "tubo_mandata_clima", "tubo_aspirazione_clima", "tubo_liquido_clima", "valvola_espansione", "evaporatore_clima", "termostato_clima", "filtro_abitacolo", "scatola_clima", "vaschetta_condensa", "comandi_clima", "cablaggio_clima", "stazione_clima"],
	"Viti clima": ["or_clima_grande", "or_clima_medio", "or_clima_piccolo", "tappo_alta_clima", "tappo_bassa_clima", "vite_clima_m10", "vite_staffa_clima", "vite_clima_m6", "vite_valvola_clima", "vite_piattello_clima", "vite_condensa_clima", "dado_clima_m6"],
	"Insieme": ["motore", "cambio", "comandi", "raffreddamento", "clima", "alimentazione", "scarico", "scocca", "cellula", "porte", "interni", "carrozzeria", "tergi", "aria", "plancia", "impianto_elettrico", "schema_elettrico", "diagnosi", "cassetta", "montati", "posteriore", "sospensione_post", "banco", "sterzo", "impianto_freni"],
}
## Sequenza di smontaggio: testo del pulsante, proprieta' animata, valore finale, spiegazione.
const PASSI := [
	["Allenta il dado da 32", "dado_semiasse_allentato", 1.0, "Auto a terra. Raddrizza il collare, poi mezzo giro: chiave 32 e leva lunga, freno a mano tirato. Allenta anche i bulloni ruota. Serve solo per togliere il montante."],
	["Alza l'auto", "a_terra", 0.0, "Cavalletti sotto i punti del libretto, mai solo il cric. Guarda la gamba: senza peso la ruota scende e lo stelo esce."],
	["Svita i bulloni", "bulloni_tolti", 1.0, "Ruota sollevata, bulloni già allentati a terra. Chiave 17, in croce."],
	["Togli la ruota", "ruota_tolta", 1.0, "Tieni la ruota mentre togli l'ultimo bullone: la spina la guida, ma non la regge."],
	["Togli la coppiglia", "coppiglia_tolta", 1.0, "Ruota via. Sporgenza pistoncino: %s mm. Per la coppiglia serve una pinza a becchi tondi."],
	["Sfila il perno", "perno_tolto", 1.0, "Coppiglia tolta: conservala. Ora il perno esce verso l'interno, con cacciaspine e martello."],
	["Apri la pinza", "apertura", 1.0, "Niente la blocca più: ruota verso l'alto sul perno di guida."],
	["Sgancia il tubo", "tubo_sganciato", 1.0, "Per le sole pastiglie salta questo e i due passi dopo. Per il disco la pinza si stacca: sfila il gommino dalla staffa dell'ammortizzatore, o il tubo tira."],
	["Svita il perno di guida", "guida_tolta", 1.0, "È avvitato nel supporto: svitalo finché lascia il filetto e fai scorrere la pinza indietro con lui. Tienila con l'altra mano: ora non la regge più niente."],
	["Togli la pinza", "pinza_tolta", 1.0, "Un poco verso l'interno, poi via col suo perno. Appendila alla molla con un filo robusto. Il tubo resta collegato: non deve reggere il peso."],
	["Estrai le pastiglie", "scostamento", 1.0, "Restano nel supporto: tirale via una alla volta. Da ora non premere il pedale: il pistoncino può uscire."],
	["Svita il supporto", "viti_tolte", 1.0, "Pinza appesa, pastiglie via. Due viti, chiave 18, dal lato interno."],
	["Togli il supporto", "supporto_tolto", 1.0, "Esce da solo, in avanti. Controlla le guide delle pastiglie: ruggine e solchi le fanno piantare."],
	["Svita il disco", "viti_disco_tolte", 1.0, "Supporto via. Ora le due viti del disco: chiave 12, e una ha la spina che guida il cerchio."],
	["Sfila il disco", "disco_tolto", 1.0, "Se è incollato dalla ruggine, colpi di mazzuolo di gomma sulla campana."],
	["Stacca il sensore ABS", "sensore_tolto", 1.0, "Negativo della batteria staccato, spina scollegata nel passaruota. Poi esagono incassato da 5, poi libera il cavo dall'ammortizzatore. Se la sonda è bloccata, sbloccante e pazienza: tirando il cavo si rompe."],
	["Stacca la bielletta", "bielletta_tolta", 1.0, "Solo il dado sull'ammortizzatore: chiave 16, perno fermo con l'esagono da 6."],
	["Svita il montante", "bulloni_montante_tolti", 1.0, "Spazzola e sbloccante, poi due bulloni: 15 sulla testa, 17 sul dado. Il disco poteva anche restare."],
	["Svita il dado in alto", "dado_duomo_tolto", 1.0, "Dal cofano: solo il dado da 19, tenendo lo stelo con l'esagono incassato. Sotto lo scodellino c'è quello da 27: NON toccarlo, trattiene la molla compressa."],
	["Togli la gamba", "ammortizzatore_tolto", 1.0, "Sostieni la gamba prima di togliere l'ultimo filetto: cade. Lega anche il montante. Il fondo rientra, poi si scende."],
	["Stacca la testina", "testina_tolta", 1.0, "Per la sola gamba basta così. Per il montante: dado da 17, poi estrattore per testine. Il martello sul filetto lo rovina."],
	["Togli il dado da 32", "dado_semiasse_tolto", 1.0, "Era già allentato a terra: ora viene a mano. Da buttare, si monta sempre nuovo."],
	["Togli il bullone della sfera", "bullone_sfera_tolto", 1.0, "Chiavi 13 e 16. Va sfilato del tutto: passa accanto al perno e lo trattiene."],
	["Togli il montante", "montante_tolto", 1.0, "Abbassa il braccio con una leva finché il perno esce, poi sfila il montante dalla semiasse. Non tirare la semiasse: il giunto interno può aprirsi."],
	["Svita il braccio", "bulloni_braccio_tolti", 1.0, "Due bulloni sulla culla, uno per boccola. Segna il verso: la testa di quello davanti guarda avanti."],
	["Togli il braccio", "braccio_tolto", 1.0, "Si sfila verso di te. Sfera e boccole consumate: si cambia il braccio intero, sui due lati."],
	["Rimetti il braccio", "braccio_tolto", 0.0, "Pulisci gli attacchi della culla e cerca crepe. Le boccole entrano a filo, senza forzare."],
	["Avvita il braccio", "bulloni_braccio_tolti", 0.0, "Solo accostati. Si stringono alla fine, ruote a terra e auto carica: pieno, scorta e attrezzi. Il manuale vuole 631 mm fra centro ruota e bordo del parafango. 120 Nm nella tabella Fiat, 85 nella procedura. A ruota appesa le boccole si strappano."],
	["Rimetti il montante", "montante_tolto", 0.0, "Lega la semiasse, non deve pendere. Controlla le cuffie, pulisci lo scanalato e infila prima quello, poi il perno della sfera."],
	["Stringi la sfera", "bullone_sfera_tolto", 0.0, "Perno a fondo nel morsetto, bullone nuovo: 32 Nm, dal manuale Fiat."],
	["Imbocca il dado da 32", "dado_semiasse_tolto", 0.0, "Dado nuovo, accostato: la coppia vera si dà con la ruota a terra."],
	["Attacca la testina", "testina_tolta", 0.0, "Coni puliti e senza grasso. Dado nuovo: 40 Nm, dal manuale Fiat."],
	["Rimonta la gamba", "ammortizzatore_tolto", 0.0, "La gamba è al banco: per cambiare molla o ammortizzatore vai in 'Al banco'. Si cambiano in coppia, destra e sinistra."],
	["Avvita il dado in alto", "dado_duomo_tolto", 0.0, "Scodellino e dado da 19, solo appuntato: 45 Nm quando l'auto è a terra, dal manuale Fiat. Lo stelo va tenuto fermo."],
	["Avvita il montante", "bulloni_montante_tolti", 0.0, "Infila i bulloni a mano. Mentre stringi spingi il montante in su, per togliere il gioco: 75 Nm, dal manuale Fiat. Alla fine controlla la convergenza."],
	["Attacca la bielletta", "bielletta_tolta", 0.0, "Dado da 16 e perno fermo con l'esagono: 50 Nm, dal manuale Fiat."],
	["Rimonta il sensore", "sensore_tolto", 0.0, "Sede e punta pulite, poca coppia: 7 Nm, dal manuale Fiat. Cavo nel fermaglio, lontano dalla gomma."],
	["Rimonta il disco", "disco_tolto", 0.0, "Mozzo scoperto. Spazzola la faccia: con la ruggine il disco appoggia storto e il pedale vibra."],
	["Avvita il disco", "viti_disco_tolte", 0.0, "Poca coppia: 12 Nm, dal manuale Fiat."],
	["Rimonta il supporto", "supporto_tolto", 0.0, "Disco sgrassato con pulitore freni. Pulisci anche le guide del supporto."],
	["Avvita il supporto", "viti_tolte", 0.0, "Imbocca le viti a mano, poi dinamometrica: 55 Nm nella tabella Fiat, 57 nella procedura."],
	["Rimetti le pastiglie", "scostamento", 0.0, "Vanno nel supporto, prima della pinza. Se sono nuove, prima fai rientrare il pistoncino."],
	["Rimetti la pinza", "pinza_tolta", 0.0, "Togli il filo e riportala in sede. Controlla che il tubo non si sia attorcigliato."],
	["Avvita il perno di guida", "guida_tolta", 0.0, "Pulito e con grasso per freni sul gambo, mai sul filetto. Imboccalo a mano: 55 Nm nella tabella Fiat, 57 nella procedura."],
	["Aggancia il tubo", "tubo_sganciato", 0.0, "Gommino ben dentro la staffa e tubo senza torsioni: non deve toccare la gomma."],
	["Chiudi la pinza", "apertura", 0.0, "Pastiglie in sede, con la guarnizione verso il disco."],
	["Infila il perno", "perno_tolto", 0.0, "La linguetta della pinza va tra le due orecchie del supporto."],
	["Rimetti la coppiglia", "coppiglia_tolta", 0.0, "Guarda che non sia storta e che entri a fondo nel perno. Senza coppiglia il perno può sfilarsi: è un pezzo di sicurezza."],
	["Monta la ruota", "ruota_tolta", 0.0, "Freno completo. Infila il cerchio sulla spina: i fori si allineano da soli."],
	["Avvita i bulloni", "bulloni_tolti", 0.0, "Primo bullone vicino alla valvola, filetti senza grasso. Accostali in croce."],
	["Abbassa l'auto", "a_terra", 1.0, "Via i cavalletti, piano. Lo stelo rientra di circa 4 cm e la cuffia si chiude: il peso ora è sulla molla."],
	["Stringi il dado da 32", "dado_semiasse_allentato", 0.0, "Ora che la ruota è ferma: dado da 32 a 240 Nm e ribadisci il collare, bulloni ruota a 86 Nm in croce (98 coi cerchi in lega). Dal manuale Fiat. Poi convergenza."],
]

## Smontaggio della gamba al banco.
const PASSI_BANCO := [
	["Comprimi la molla", "compressa", 1.0, "Molla montata: spinge %s N, come %s kg. PERICOLO: monta il compressore su spire opposte e stringi poco per volta, senza stare davanti."],
	["Svita il dado da 27", "dado_tolto", 1.0, "Prima verifica che la molla non tocchi più il piattello e che il supporto giri a mano. Stelo fermo con l'esagono incassato."],
	["Togli la testa", "testa_tolta", 1.0, "Supporto, cuscinetto e piattello escono in quest'ordine: segna la posizione del piattello rispetto alla molla."],
	["Togli il tampone", "tampone_tolto", 1.0, "Il tampone tiene la cuffia: escono insieme. Se uno è rovinato si cambiano entrambi."],
	["Allenta il compressore", "rilasciata", 1.0, "Allenta un po' per lato, piano, finché la molla è libera. Non lasciarla mai compressa sul banco senza sorvegliarla."],
	["Togli la molla", "molla_tolta", 1.0, "Molla libera: %s mm. Confrontala con quella nuova: stessa lunghezza, stesso filo, stesso colore dei segni sulle spire. Dal manuale Fiat: marrone senza servosterzo elettrico, bianco con riscaldatore, blu col clima."],
	["Rimetti la molla", "molla_tolta", 0.0, "Ora prova l'ammortizzatore: premi lo stelo, deve rientrare con sforzo costante e tornare da solo."],
	["Stringi il compressore", "rilasciata", 0.0, "La punta bassa della molla va contro il fermo del piattello. Poi comprimi."],
	["Rimetti il tampone", "tampone_tolto", 0.0, "Molla stretta. Il bordo della cuffia va nella gola del tampone, il fondo sopra il corpo."],
	["Rimonta la testa", "testa_tolta", 0.0, "Piattello, cuscinetto, supporto. Il rilievo del piattello entra nella spira alta."],
	["Avvita il dado da 27", "dado_tolto", 0.0, "Dado nuovo: 45 Nm nella tabella Fiat, 40 nella procedura. Fermo lo stelo, mai con l'avvitatore. Prima allinea la tacca della flangia."],
	["Libera la molla", "compressa", 0.0, "Allenta il compressore guardando che la molla si appoggi bene, sopra e sotto."],
]

## Freno posteriore a tamburo.
const PASSI_POSTERIORE := [
	["Rilascia il freno a mano", "freno_a_mano_rilasciato", 1.0, "Bulloni allentati a terra, cunei alle ruote davanti, marcia inserita, auto sui cavalletti. Solo ora giù il freno a mano: se resta tirato il tamburo non esce."],
	["Svita i bulloni", "bulloni_tolti", 1.0, "Freno rilasciato: la ruota gira. Chiave 17, in croce."],
	["Togli la ruota", "ruota_tolta", 1.0, "Stessa ruota e stessi bulloni dell'anteriore."],
	["Svita il tamburo", "viti_tamburo_tolte", 1.0, "Due viti, chiave 12: una ha la spina che guida il cerchio."],
	["Sfila il tamburo", "tamburo_tolto", 1.0, "Se è incollato, mazzuolo di gomma tutt'attorno. Se si pianta a metà, lo scalino d'usura prende le ganasce: vanno richiuse. Non respirare la polvere."],
	["Togli il coperchietto", "coperchietto_tolto", 1.0, "Per guardare le ganasce basta così. Per cambiarle, togliere il mozzo dà spazio per lavorare."],
	["Svita il dado da 32", "dado_tolto", 1.0, "È strettissimo: leva lunga e auto ben ferma sui cavalletti. Il fuso non gira, quindi non serve bloccare nulla. Dado da buttare."],
	["Sfila il mozzo", "mozzo_tolto", 1.0, "Mozzo e cuscinetto escono insieme. Fallo girare: se ronza, si cambia intero."],
	["Togli la molla bassa", "molla_bassa_tolta", 1.0, "Fotografa tutto prima di toccare. Occhiali: le molle saltano via. Lavora su una ruota sola, l'altra ti fa da modello."],
	["Togli i fermi", "fermi_tolti", 1.0, "Tieni il perno da dietro, premi il piattello e gira di un quarto: esce verso di te."],
	["Stacca il cavo", "cavo_staccato", 1.0, "Schiaccia la molla del cavo con una pinza e sgancialo dalla leva del freno a mano."],
	["Togli le ganasce", "ganasce_tolte", 1.0, "Escono insieme, con puntone e molla alta. Da ora non premere il pedale: i pistoncini salterebbero fuori."],
	["Separa le ganasce", "ganasce_separate", 1.0, "Sul banco: molla alta, puntone, e la leva resta sulla ganascia dietro. Segna i versi."],
	["Togli il cilindretto", "cilindretto_tolto", 1.0, "Solo se perde. Prima il raccordo del tubo con la sua chiave, poi le due viti da dietro. Tappa il tubo: il liquido rovina la vernice."],
	["Monta il cilindretto", "cilindretto_tolto", 0.0, "Raccordo imboccato a mano, poi le due viti: 10 Nm, dal manuale Fiat. Alla fine lo spurgo è obbligatorio."],
	["Unisci le ganasce", "ganasce_separate", 0.0, "Ganasce nuove su tutte e due le ruote. Puntone accorciato al minimo, filetto pulito."],
	["Rimetti le ganasce", "ganasce_tolte", 0.0, "Velo di grasso per alte temperature sui sei appoggi del piatto, mai sulle guarnizioni. Le punte vanno sui pistoncini."],
	["Aggancia il cavo", "cavo_staccato", 0.0, "L'occhio va nel foro in basso della leva. Tira e lascia: deve tornare da solo."],
	["Rimetti i fermi", "fermi_tolti", 0.0, "Perno da dietro, molla e piattello: premi, gira di un quarto e controlla che sia agganciato."],
	["Rimetti la molla bassa", "molla_bassa_tolta", 0.0, "Tutte e due le ganasce devono poggiare in basso sul fermo."],
	["Infila il mozzo", "mozzo_tolto", 0.0, "Fuso pulito. Spingi sull'anello interno, mai a martellate sulla flangia."],
	["Stringi il dado da 32", "dado_tolto", 0.0, "Dado nuovo: 280 Nm, dal manuale Fiat. Poi si ribadisce il collare nella cava del fuso."],
	["Metti il coperchietto", "coperchietto_tolto", 0.0, "Bordo dritto e tutto a contatto: tiene fuori l'acqua."],
	["Infila il tamburo", "tamburo_tolto", 0.0, "Sgrassato con pulitore freni. Allunga il puntone finché striscia appena, poi torna un poco indietro."],
	["Avvita il tamburo", "viti_tamburo_tolte", 0.0, "Poca coppia: 12 Nm, dal manuale Fiat."],
	["Monta la ruota", "ruota_tolta", 0.0, "Il cerchio va sulla spina, come davanti."],
	["Avvita i bulloni", "bulloni_tolti", 0.0, "Accostali in croce. A terra 86 Nm coi cerchi in acciaio, 98 con quelli in lega."],
	["Tira il freno a mano", "freno_a_mano_rilasciato", 0.0, "Prima premi il pedale più volte, piano: centra le ganasce. Poi conta gli scatti e prova da fermo, a 5 km/h, prima della strada."],
]

## Sospensione posteriore.
const PASSI_ASSALE := [
	["Alza l'auto", "a_terra", 0.0, "Bulloni ruota allentati, cunei davanti, marcia inserita. A terra la molla spinge %s N, come %s kg: alzando, l'assale scende e lei si scarica."],
	["Svita i bulloni", "bulloni_tolti", 1.0, "Auto sui cavalletti, appoggiati alla scocca e non all'assale. Chiave 17, in croce."],
	["Togli la ruota", "ruota_tolta", 1.0, "Togli tutte e due le ruote: l'assale è un pezzo solo."],
	["Svita in alto", "vite_alta_tolta", 1.0, "PRIMA metti un cric sotto l'assale: l'ammortizzatore è ciò che lo trattiene. Poi spazzola, sbloccante e chiave 15."],
	["Togli il bullone basso", "bullone_basso_tolto", 1.0, "Chiave 19. Attraversa il longherone e spesso è arrugginito: sbloccante e pazienza."],
	["Togli l'ammortizzatore", "ammortizzatore_tolto", 1.0, "Esce all'indietro. Fai lo stesso dall'altra parte: si cambiano in coppia."],
	["Abbassa l'assale", "assale_abbassato", 1.0, "Cala il cric piano, tenendo d'occhio tubi freno e cavi del freno a mano: non devono tirare. Se tirano, vanno staccati."],
	["Togli la molla", "molla_tolta", 1.0, "Libera: %s mm. Segna com'era girata, inclinala e sfilala. Se è ancora in tensione fermati e abbassa di più."],
	["Togli il tampone", "tampone_tolto", 1.0, "Il tampone si sfila dal perno, l'anello di gomma sta sopra la molla. Per molle e ammortizzatori basta così."],
	["Svita la staffa", "staffa_svitata", 1.0, "Per togliere l'assale stacca prima tubi freno e cavi. Segna la staffa sulla scocca, poi tre viti per lato."],
	["Cala l'assale", "assale_calato", 1.0, "Pesa circa 18 kg senza i freni: in due, o su un cric largo."],
	["Togli la staffa", "staffa_tolta", 1.0, "Sul banco: dado, bullone, staffa. Ora si vede la boccola: si cambia con l'estrattore, non col martello."],
	["Rimonta la staffa", "staffa_tolta", 0.0, "Bullone solo accostato: si stringe alla fine, con l'auto a terra."],
	["Rialza l'assale", "assale_calato", 0.0, "Alza piano e guida le due staffe insieme sotto la scocca."],
	["Avvita la staffa", "staffa_svitata", 0.0, "Rimetti la staffa sul segno: decide la direzione delle ruote. Coppia sul manuale d'officina."],
	["Rimetti il tampone", "tampone_tolto", 0.0, "Spingilo a fondo sul perno. Anello di gomma pulito, contro la scocca."],
	["Rimetti la molla", "molla_tolta", 0.0, "Prima gratta la ruggine dal piatto. La molla va girata come prima, bene in sede sotto e sopra."],
	["Alza l'assale", "assale_abbassato", 0.0, "Piano, guardando la molla: deve restare dritta. Mani lontane dalle spire."],
	["Metti l'ammortizzatore", "ammortizzatore_tolto", 0.0, "Prima muovilo a mano 3-5 volte per togliere l'aria. Il corpo va in basso."],
	["Infila il bullone basso", "bullone_basso_tolto", 0.0, "Solo accostato, con dado nuovo: 65 Nm quando l'assale è all'altezza di marcia, dal manuale Fiat."],
	["Avvita in alto", "vite_alta_tolta", 0.0, "Imboccala a mano. Poi alza l'assale di 10-15 cm col cric e stringi i due fissaggi: 70 Nm qui, 65 in basso."],
	["Monta la ruota", "ruota_tolta", 0.0, "Il cerchio va sulla spina."],
	["Avvita i bulloni", "bulloni_tolti", 0.0, "Accostali in croce."],
	["Abbassa l'auto", "a_terra", 1.0, "A terra: bulloni ruota 86 Nm, poi i bulloni delle boccole, 115 Nm. Dopo aver tolto l'assale: spurgo dei freni e controllo dell'assetto."],
]

## Viste con piu' pezzi: hanno i passi e si vedono da tutti e due i lati.
const COMPLESSIVI := ["montati", "posteriore", "sospensione_post", "banco"]
## Viste con tutta l'auto: hanno i passi ma non un lato.
const AUTO := {
	"sterzo": ["Sterzo", "Dal volante alle ruote. Trascina il cursore: tutto si muove con le misure vere.\n\nIl servosterzo è elettrico e sta sul piantone; la scatola è solo meccanica.\n\nManca la carrozzeria: molte posizioni sono stimate."],
	"impianto_freni": ["Impianto freni", "Due circuiti incrociati più il freno a mano, che è solo meccanico.\n\nGiallo e azzurro si accendono quando c'è pressione.\n\nPercorso dei tubi e posizione dell'ABS sono stimati."],
	"motore": ["Motore 1.2 8v", "Tutto il motore, con le misure vere dove ci sono: alesaggio 70,8 e corsa 78,86 mm.\n\nTrascina il cursore per girare l'albero motore: due giri fanno un ciclo.\n\nForme dei getti e posizione nell'auto sono stimate."],
	"cambio": ["Frizione e cambio", "Cambio C514 a cinque marce, coi rapporti veri della 1.2 8v: i denti si contano.\n\nTrascina il cursore per girare il motore: col pedale giù o in folle le ruote stanno ferme.\n\nForme dei getti e disposizione interna sono stimate."],
	"comandi": ["Comandi del cambio", "Pedale e leva, tre cavi, cambio. Ogni cavo ha la sua lunghezza vera: quello che entra da un lato esce dall'altro.\n\nArancione: frizione. Giallo: innesto. Azzurro: selezione. Sull'auto sono neri.\n\nMotore non disegnato. Posizioni e percorso delle guaine sono stimati."],
	"impianto_elettrico": ["Impianto elettrico", "Batteria, fusibili, centraline, sensori e tutti i cavi. I fasci veri sono neri: qui un colore dice quale è.\n\nVerde: motore. Azzurro: anteriore. Viola: plancia. Rosa: posteriore. Giallo: fendinebbia. Turchese: porte. Arancione: frecce e portellone. Giallo vivo: airbag. Bianco: antenna.\n\nFusibili e codici sono del manuale Fiat; posizioni e percorsi sono stimati."],
	"schema_elettrico": ["Schema elettrico", "Tocca un filo per misurarlo, un simbolo per sapere cos'è. Nero e rosso sono i puntali del tester.\n\nPercorsi principali e fusibili dal manuale Fiat; schema semplificato, resistenze stimate."],
	"diagnosi": ["Diagnosi", "Un'auto intera con un difetto: sintomo, spie, strumento, prove a mano. Trova il pezzo.\n\nPressioni, temperature e ohm dal manuale Fiat. Minuti e valori dei guasti sono stimati."],
	"cassetta": ["Cassetta degli attrezzi", "Tutti gli attrezzi del meccanico: tocca un pezzo per sapere a cosa serve.\n\nPer usarli apri una vista di 'Insieme' e premi 'Lavora', in alto.\n\nMisure di bussole, leve e chiavi da catalogo dove ci sono, le altre stimate."],
	"raffreddamento": ["Raffreddamento", "Trascina il cursore: è la temperatura del motore, da 20 a 110 gradi. Termostato, ventola e livello rispondono da soli.\n\nPalline rosse: acqua calda. Azzurre: raffreddata.\n\nVersione senza clima, con la vaschetta attaccata al radiatore. Posizioni e soglie della ventola sono stimate."],
	"clima": ["Climatizzatore", "Compressore, condensatore, valvola, evaporatore, e la stazione che recupera e ricarica il gas.\n\nRosso: gas caldo, circa 12 bar. Arancio: liquido. Azzurro: gas freddo, circa 2 bar.\n\nÈ la versione col clima: cinghia, alternatore, radiatore e vaschetta sono diversi da quelli delle altre viste. Procedure e coppie dal manuale Fiat; posizioni e percorsi stimati."],
	"alimentazione": ["Alimentazione benzina", "Trascina il cursore: sono i litri nel serbatoio, da 0 a 35. Livello, galleggiante e spia rispondono da soli.\n\nPalline gialle: benzina. Verdi: vapori e aria che esce. Azzurre: aria che lava il filtro a carboni.\n\nForma del serbatoio, posizioni e percorsi sono stimati."],
	"scarico": ["Impianto di scarico", "Dal catalizzatore alla coda: 2,9 metri appesi a quattro gommini.\n\nLunghezze di tubo e silenziatore di catalogo.\n\nI ganci sono saldati alla scocca. Percorso e forma del silenziatore sono stimati."],
	"scocca": ["Scocca anteriore e pianale", "Chi regge che cosa: traverse, staffe, supporto della batteria, pianale.\n\nGrigio: saldato. Nero: si svita.\n\nViti e coppie delle traverse dal manuale Fiat. Sagome e misure delle lamiere sono stimate."],
	"carrozzeria": ["Carrozzeria anteriore", "Cofano, serratura, griglia, paraurti, parafanghi: quasi tutto è avvitato e si toglie.\n\nBlu e nero: si smonta. Grigio: saldato.\n\nNumero e posto delle viti dai disegni Fiat, pesi dai cataloghi. Le superfici sono stimate."],
	"cellula": ["Scocca dell'abitacolo", "Paratia, pianale, sottoporta, fiancate, tetto: è tutto saldato, i passi la aprono solo per vederla.\n\nGrigio: struttura. Blu: lamiera a vista.\n\nAltezza, larghezza, lunghezza e passo dal libretto. Le sagome sono stimate."],
	"porte": ["Porte e vetri", "Porte con serrature e alzacristalli, vetri, portellone e paraurti dietro.\n\nCerniere a 32 Nm, scontrini a 24, numero di viti e dadi dal manuale Fiat.\n\nMolle a gas di catalogo. Forme stimate. Portellone completo: cerniere a 30 Nm, dadi a 8. Tiranti 25 e 12 Nm."],
	"interni": ["Interni", "Sedili, cinture, rivestimenti, soglie, mobiletto, cielo e mensola. Tetto e fiancata destra non sono disegnati, per guardare dentro.\n\nViti dei sedili 24 Nm, cinture 40 e 20 Nm dal manuale Fiat.\n\nForme e posizioni stimate. Airbag e radio sono nella vista 'Plancia'."],
	"tergi": ["Tergi e lavavetri", "Tiranteria, bracci, spazzole, serbatoio, pompa e ugelli davanti. Il primo passo li aziona.\n\nPerni a 16 Nm, tiranteria a 10 dal manuale Fiat. Spazzole da 575 e 400 mm di catalogo, serbatoio da 1,8 litri dal libretto.\n\nForme e posizioni stimate."],
	"plancia": ["Plancia", "Rivestimento, bocchette, condotti dell'aria e la traversa d'acciaio che regge tutto.\n\nPezzi e ordine dei lavori dal manuale Fiat, uscite dell'aria dal libretto.\n\nProfondità e consolle da foto misurate, le altre forme e il numero delle viti sono stimati. PERICOLO: airbag solo a batteria staccata da 10 minuti, mai col tester."],
	"aria": ["Aria e riscaldamento", "Trascina il cursore: è la manopola della temperatura.\n\nLa plancia ha la sua vista. In trasparenza gli sportelli sono segnati in ocra: quelli veri sono neri.\n\nFiltro e radiatore di catalogo; sagome stimate."],
}
## Viste e gruppi con la vernice lucida dell'auto.
const VERNICIATE := ["cellula", "carrozzeria", "porte", "interni", "tergi"]
## Con la ruota montata, o con il duomo in vista, la camera arretra.
const LONTANO := 1.95
const LONTANO_ASSALE := 1.2
const ALZATA := 0.17  ## m: quanto sale lo sguardo per vedere il duomo.

var vista := ""
var parte: Parte
var variante := ""
var contenuto: Node3D
var rotazione := Vector2.ZERO
var distanza := 0.44
var passo := 0
var gruppi: GridContainer
var lati: HBoxContainer
var cursore: HSlider  ## Il volante, nella vista Sterzo.
var menu: VBoxContainer  ## Scelta del pezzo: aperta copre il resto, cosi' il testo ha sempre posto.
var resto: VBoxContainer
var _attesa_fps := 0.0
var _dove_diagnosi := DiagnosiAuto.TUTTI  ## Gruppo scelto nella diagnosi: resta passando da un pezzo all'altro.
var fotogrammi := 16  ## Quanti ne somma una foto. Le prove veloci ne usano meno.
var scegli: Button
var grafica: Button
var officina: Officina  ## Ambiente realistico: solo per i pezzi in LibreriaMateriali.
var _ambiente_grigio: Environment
var sinistra := false  ## Mostra il lato sinistro: stesso gruppo, specchiato.
var lavoro: Lavoro  ## I passi fatti con gli attrezzi, vite per vite.
var attrezzi: Button
var _in_pianta := 0.0  ## m: mezzo ingombro in pianta del pezzo singolo.
var _mezza_altezza := 0.0  ## m: del pezzo singolo mostrato, perche' una fiancata non entri nel pavimento.
var gioco: Gioco  ## Lavori su commissione. Senza, il visore e' l'officina libera di sempre.
var _tira := false  ## Il dito sta tirando la leva: la camera non si muove.
var _premuto := Vector2.INF  ## Dove e' cominciato il tocco: se non si sposta e' un tocco, non un trascinamento.

@onready var perno: Node3D = $Perno
@onready var camera: Camera3D = $Perno/Camera
@onready var esito: Label = %Esito


func _ready() -> void:
	officina = Officina.new()
	add_child(officina)
	_ambiente_grigio = $Ambiente.environment
	_prepara_pannello()
	gruppi = GridContainer.new()
	gruppi.columns = 4
	gruppi.add_theme_constant_override("h_separation", 2)
	gruppi.add_theme_constant_override("v_separation", 2)
	menu.add_child(gruppi)
	menu.move_child(gruppi, 0)
	for g in GRUPPI:
		var b := _pulsante(g)
		b.add_theme_font_size_override("font_size", 13)
		b.set_meta("gruppo", g)
		b.pressed.connect(_mostra_gruppo.bind(g))
		gruppi.add_child(b)
	for id in PEZZI:
		var b := _pulsante(PEZZI[id][0])
		b.custom_minimum_size.x = 80
		b.add_theme_font_size_override("font_size", 13)
		b.set_meta("vista", id)
		b.pressed.connect(apri.bind(id))
		b.pressed.connect(_apri_menu.bind(false))
		%Viste.add_child(b)
	lati = HBoxContainer.new()
	%Titolo.get_parent().add_child(lati)
	%Titolo.get_parent().move_child(lati, %Titolo.get_index())
	for s in [["Lato destro", false], ["Lato sinistro", true]]:
		var b := _pulsante(s[0])
		b.set_meta("sinistra", s[1])
		b.pressed.connect(scegli_lato.bind(s[1]))
		lati.add_child(b)
	cursore = HSlider.new()
	cursore.min_value = -1.0
	cursore.max_value = 1.0
	cursore.step = 0.005
	cursore.custom_minimum_size.y = 28
	cursore.value_changed.connect(_gira_volante)
	%Azione.get_parent().add_child(cursore)
	%Azione.get_parent().move_child(cursore, %Azione.get_index())
	%Azione.pressed.connect(_azione)
	lavoro = Lavoro.new()
	lavoro.visore = self
	lavoro.finito_passo.connect(_mostra_passo)
	add_child(lavoro)
	apri("disco_freno_ant")
	_foto_da_riga_di_comando()


## Divide il pannello in due: la scelta del pezzo e il pezzo scelto. Se ne vede uno alla volta.
func _prepara_pannello() -> void:
	var colonna := %Titolo.get_parent()
	var testa := HBoxContainer.new()
	menu = VBoxContainer.new()
	resto = VBoxContainer.new()
	resto.add_theme_constant_override("separation", 6)
	for n in [testa, menu, resto]:
		colonna.add_child(n)  # prima nell'albero: reparent tiene il proprietario, e con lui i nomi %
	for n in [%Titolo, %Info, %Varianti, %Azione, %Esito]:
		n.reparent(resto, false)
	%Viste.reparent(menu, false)
	scegli = _pulsante("Cambia pezzo")
	scegli.toggled.connect(_apri_menu)
	grafica = _pulsante("")
	grafica.tooltip_text = "Tocca per cambiare: grafica alta o leggera"
	grafica.toggled.connect(_scegli_grafica)
	attrezzi = _pulsante("Lavora")
	attrezzi.tooltip_text = "Fai i passi con gli attrezzi, una vite alla volta"
	attrezzi.toggled.connect(_lavora)
	testa.add_child(scegli)
	testa.add_child(attrezzi)
	testa.add_child(grafica)
	grafica.set_pressed_no_signal(Officina.scelta_salvata())
	officina.leggera = grafica.button_pressed
	_scrivi_grafica()
	_apri_menu(false)


func _apri_menu(aperto: bool) -> void:
	menu.visible = aperto
	resto.visible = not aperto
	scegli.set_pressed_no_signal(aperto)


func _scrivi_grafica() -> void:
	grafica.text = "%s  %d fps" % ["Leggera" if grafica.button_pressed else "Alta", Engine.get_frames_per_second()]


func _scegli_grafica(leggera: bool) -> void:
	_scrivi_grafica()
	officina.leggera = leggera
	officina.salva()
	_ambienta()


## Vero se la vista ha gia' i materiali realistici.
func _realistica() -> bool:
	return LibreriaMateriali.conosce(vista)


## Sceglie ambiente e materiali. Le viste non ancora rifatte restano con la luce di prima.
func _ambienta() -> void:
	var si := _realistica()
	officina.visible = si
	$Luce.visible = not si
	$LuceBassa.visible = not si
	$Ambiente.environment = officina.ambiente if si else _ambiente_grigio
	if si:
		officina.applica(get_viewport(), officina.leggera)
		LibreriaMateriali.vesti(contenuto, officina.leggera, vista in LibreriaMateriali.VISTE and variante == "usurati")
		if contenuto is Cassetta:
			contenuto.rivesti(officina.leggera, variante == "usurati")
		if contenuto.has_method("rivestito"):
			contenuto.rivestito()
		officina.allarga({"sterzo": 1.7, "impianto_freni": 2.6, "raffreddamento": 1.3, "clima": 1.7, "aria": 1.4, "impianto_elettrico": 2.3, "scocca": 2.4, "cellula": 2.7, "carrozzeria": 2.3, "porte": 2.7, "interni": 2.3, "tergi": 2.3, "plancia": 1.7, "alimentazione": 2.4, "scarico": 2.4, "cassetta": 1.7}.get(vista, 1.0 if vista in AUTO else clampf(PEZZI[vista][1] / 1.25, 1.0, 2.6)))
		officina.specchia(0.0 if vista in VERNICIATE or parte and parte.dati.gruppo in VERNICIATE else 1.0)
		officina.posa(_suolo())
		officina.sul_banco(-_mezza_altezza, _in_pianta if parte and _in_pianta < Banco.MASSIMO / 2.0 else 0.0)
		for n: MeshInstance3D in contenuto.find_children("Terra", "MeshInstance3D", true, false):
			n.layers = 0  # al suo posto c'e' il pavimento dell'officina
	else:
		officina.spegni(get_viewport())


## Altezza del pavimento: sotto la gomma con l'auto a terra, piu' giu' quando e' alzata.
func _suolo() -> float:
	if contenuto is FrenoAnteriore:
		return (contenuto.transform * Vector3(contenuto.terra.position.x - 0.01, 0, 0)).y
	if contenuto is Motore:  # le gomme toccano terra; fuori dall'auto il motore pende dalla gru e si guarda anche da sotto
		return lerpf(-0.559, -1.15, contenuto.estratto)
	if contenuto is SospensionePosteriore:
		return (contenuto.transform * Vector3(contenuto.suolo(), 0, 0)).y
	if contenuto is Cambio:
		return (contenuto.transform * Vector3(contenuto.suolo(), 0, 0)).y
	if vista in ["raffreddamento", "clima", "aria", "impianto_elettrico", "scocca", "cellula", "carrozzeria", "porte", "interni", "plancia"]:  # gomme a terra
		return (contenuto.transform * Vector3(0.289, 0, 0)).y
	if vista in ["comandi", "posteriore", "sterzo", "impianto_freni", "tergi"]:  # auto sul ponte, gomme a 10 cm da terra
		return (contenuto.transform * Vector3(0.385, 0, 0)).y
	if contenuto is Cassetta:
		return contenuto.centro.x
	if officina.banco.visible:
		return -_mezza_altezza - Banco.ALTO
	return minf(-0.6, -_mezza_altezza - 0.05)


func _process(delta: float) -> void:
	_attesa_fps -= delta
	if _attesa_fps < 0.0:
		_attesa_fps = 0.5
		_scrivi_grafica()
	if officina.visible and contenuto is FrenoAnteriore:
		officina.posa(_suolo())
		officina.appoggia(contenuto.transform * Vector3(0.28, 0.005, 0), contenuto.a_terra if contenuto.ruota.visible else 0.0)
	elif officina.visible and contenuto is SospensionePosteriore:
		officina.posa(_suolo())
		var gomma: Vector3 = contenuto.impronta()
		officina.appoggia(contenuto.transform * gomma, contenuto.a_terra if contenuto.freno.ruota.visible else 0.0)
	elif officina.visible:
		officina.posa(_suolo())
		if contenuto is Motore:
			officina.appoggia(contenuto.transform * Vector3(0.28, -0.035, 0), 1.0 if contenuto.auto.visible and contenuto.estratto == 0.0 else 0.0)
		else:
			officina.appoggia(Vector3.ZERO, 0.0)


func scegli_lato(s: bool) -> void:
	sinistra = s
	var prima := variante
	apri(vista)
	mostra(prima)


func _mostra_gruppo(g: String) -> void:
	%Viste.columns = 4
	for b in gruppi.get_children():
		b.button_pressed = b.get_meta("gruppo") == g
	for b in %Viste.get_children():
		b.visible = b.get_meta("vista") in GRUPPI[g]


## I passi da fare nelle viste con piu' pezzi; vuoto per i pezzi singoli.
func _passi() -> Array:
	if gioco and gioco.passi():
		return gioco.passi()
	return {"montati": PASSI, "posteriore": PASSI_POSTERIORE, "sospensione_post": PASSI_ASSALE, "banco": PASSI_BANCO, "sterzo": Sterzo.PASSI, "impianto_freni": ImpiantoFreni.PASSI, "motore": Motore.PASSI, "cambio": Cambio.PASSI, "comandi": Comandi.PASSI, "raffreddamento": Raffreddamento.PASSI, "clima": Clima.PASSI, "alimentazione": Alimentazione.PASSI, "scarico": Scarico.PASSI, "scocca": Scocca.PASSI, "carrozzeria": Carrozzeria.PASSI, "aria": Aria.PASSI, "plancia": Plancia.PASSI, "cellula": Cellula.PASSI, "porte": Porte.PASSI, "interni": Interni.PASSI, "tergi": Tergi.PASSI, "impianto_elettrico": ImpiantoElettrico.PASSI, "schema_elettrico": contenuto.passi if contenuto is SchemaElettrico else SchemaElettrico.PASSI, "diagnosi": contenuto.passi if contenuto is DiagnosiAuto else DiagnosiAuto.PASSI, "cassetta": Cassetta.PASSI}.get(vista, [])


## Si puo' lavorare nelle viste coi passi di smontaggio: non nello schema, nella diagnosi e nella cassetta.
func _lavorabile() -> bool:
	return not _passi().is_empty() and not vista in ["schema_elettrico", "diagnosi", "cassetta"]


func _lavora(si: bool) -> void:
	lavoro.accendi(si)
	mostra(variante)  # si ricomincia dal primo passo, con le viti al loro posto


## Camera su un punto del mondo (m), con distanza e rotazione.
var _volo: Tween  ## Il movimento di camera in corso: uno solo alla volta, l'ultimo vince.


func _nuovo_volo() -> Tween:
	if _volo:
		_volo.kill()
	_volo = create_tween().set_trans(Tween.TRANS_CUBIC)
	return _volo


func vai_a(punto: Vector3, lontano: float, giro: Vector2) -> void:
	var da := [perno.position, distanza, rotazione]
	giro.x = da[2].x + wrapf(giro.x - da[2].x, -PI, PI)  # dalla parte piu' corta
	_nuovo_volo().tween_method(func(t: float) -> void:
		perno.position = da[0].lerp(punto, t)
		distanza = lerpf(da[1], lontano, t)
		rotazione = da[2].lerp(giro, t)
		_aggiorna_camera(), 0.0, 1.0, 0.7)


func apri(nome: String) -> void:
	vista = nome
	if lavoro.attivo and not _lavorabile():
		attrezzi.set_pressed_no_signal(false)
		lavoro.accendi(false)
	_mostra_gruppo(GRUPPI.keys().filter(func(g): return nome in GRUPPI[g])[0])
	distanza = PEZZI[nome][1]
	rotazione = PEZZI[nome][2]
	if sinistra and not nome in AUTO and (nome in COMPLESSIVI or Parte.carica(nome).ha_lato()):
		rotazione.x *= -1.0  # il davanti dell'auto e' dall'altra parte
	_aggiorna_camera()
	for b in %Viste.get_children():
		b.button_pressed = b.get_meta("vista") == nome
	for b in lati.get_children():
		b.button_pressed = b.get_meta("sinistra") == sinistra
	cursore.visible = nome in ["sterzo", "motore", "cambio", "raffreddamento", "alimentazione", "aria"]
	var limiti: Vector2 = {"motore": Vector2(0.0, 1.995), "cambio": Vector2(0.0, 1.995), "raffreddamento": Vector2(20.0, 110.0), "alimentazione": Vector2(0.0, 35.0), "aria": Vector2(0.0, 1.0)}.get(nome, Vector2(-1.0, 1.0))
	cursore.set_block_signals(true)
	cursore.max_value = maxf(limiti.y, cursore.min_value)
	cursore.min_value = limiti.x
	cursore.max_value = limiti.y
	cursore.step = 0.5 if nome in ["raffreddamento", "alimentazione"] else 0.005
	cursore.set_block_signals(false)
	if nome in AUTO:
		parte = null
		lati.visible = false
		%Titolo.text = AUTO[nome][0]
		%Info.text = AUTO[nome][1]
		_pulsanti({"nuovi": "Tutto funziona", "usurati": "Trova il guasto"} if nome in ["schema_elettrico", "diagnosi"] else {"nuovi": "Nuovi", "usurati": "Usati"} if nome == "cassetta" else {"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	lati.visible = nome in COMPLESSIVI or Parte.carica(nome).ha_lato()
	if nome == "banco":
		parte = null
		%Titolo.text = "Gamba al banco"
		%Info.text = "Ammortizzatore, molla e supporto superiore fuori dall'auto.\n\nLa molla resta compressa anche qui: la trattiene solo il dado da 27.\n\nIl compressore non è disegnato, ma sull'auto vera è obbligatorio."
		_pulsanti({"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	if nome == "sospensione_post":
		parte = null
		%Titolo.text = "Sospensione posteriore"
		%Info.text = "Un solo assale lega le due ruote e gira sulle boccole davanti.\n\nLa molla regge il peso, l'ammortizzatore frena i rimbalzi: qui sono separati.\n\nGrigio opaco: tratto di scocca."
		_pulsanti({"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	if nome == "posteriore":
		parte = null
		%Titolo.text = "Ruota posteriore"
		%Info.text = "Freno a tamburo: il cilindretto allarga due ganasce contro il tamburo che gira.\n\nIl freno a mano usa le stesse ganasce: cavo, leva, puntone.\n\nDietro si vede l'assale."
		_pulsanti({"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	if nome == "montati":
		parte = null
		%Titolo.text = "Ruota anteriore"
		%Info.text = "La pinza sta davanti all'asse.\n\nIl montante porta mozzo e pinza. In alto lo tiene la gamba, in basso il braccio, dietro lo sterzo. La semiasse lo attraversa.\n\nGrigio opaco: tratti di scocca."
		_pulsanti({"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	parte = Parte.carica(nome)
	%Titolo.text = parte.dati.nome
	var righe := ["%s" % parte.dati.veicolo]
	var codici: Dictionary = parte.dati.get("codici_sinistro", parte.dati.codici) if sinistra and parte.ha_lato() else parte.dati.codici
	if not codici.oem.is_empty():
		righe.append("Codice OEM %s" % codici.oem[0])
	elif not codici.equivalenti.is_empty():
		righe.append("Ricambio %s" % codici.equivalenti[0])
	righe.append("")
	for r in parte.dati.mostra:
		righe.append(_riga(r[0], parte.dati.quote[r[1]]))
	righe += ["", "Quote da verificare: %d su %d" % [parte.da_verificare().size(), parte.dati.quote.size()]]
	%Info.text = "\n".join(righe)
	var etichette := {}
	for v in parte.dati.varianti:
		etichette[v] = parte.dati.varianti[v].etichetta
	_pulsanti(etichette)
	mostra(parte.dati.varianti.keys()[0])


## "Corsa  78,9 mm", "Denti  129": i conteggi senza unita', le misure sottili con due decimali.
func _riga(nome: String, q: Dictionary) -> String:
	if q.unita == "n":
		return "%s  %d" % [nome, q.valore]
	return "%s  %s %s" % [nome, italiano("%.2f" if q.valore < 5.0 else "%.1f", q.valore), {"gradi": "°"}.get(q.unita, q.unita)]


func mostra(nome: String) -> void:
	variante = nome
	for b in %Varianti.get_children():
		b.button_pressed = b.get_meta("variante") == nome
	if contenuto:
		$Supporto.remove_child(contenuto)
		contenuto.queue_free()
	esito.modulate = Color.WHITE
	perno.position = Vector3.ZERO
	lavoro.nuova_vista()
	attrezzi.visible = _lavorabile()
	if vista == "montati":
		distanza = PEZZI[vista][1] * LONTANO  # parte con la ruota montata
		_aggiorna_camera()
		var freno := FrenoAnteriore.new()
		if nome == "nuovi":
			freno.monta("nuovo", "nuova", "nuova", sinistra)
		else:
			freno.monta("usurato", "usurata", "usata", sinistra)
		freno.a_terra = 1.0
		# In piedi come sull'auto: alto = +Y, ruota verso chi guarda. A sinistra il davanti sta dall'altra parte.
		freno.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra else Vector3.LEFT)
		contenuto = freno
		passo = 0
	elif vista == "posteriore":
		distanza = PEZZI[vista][1] * LONTANO
		_aggiorna_camera()
		var dietro := FrenoPosteriore.new()
		dietro.monta(nome == "usurati", sinistra)
		dietro.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra else Vector3.LEFT)
		contenuto = dietro
		passo = 0
	elif vista == "sospensione_post":
		distanza = PEZZI[vista][1] * LONTANO_ASSALE
		_aggiorna_camera()
		var assale := SospensionePosteriore.new()
		assale.monta(nome == "usurati", sinistra)
		assale.a_terra = 1.0
		assale.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra else Vector3.LEFT)
		contenuto = assale
		passo = 0
	elif vista in AUTO:
		contenuto = {"sterzo": Sterzo, "impianto_freni": ImpiantoFreni, "motore": Motore, "cambio": Cambio, "comandi": Comandi, "raffreddamento": Raffreddamento, "clima": Clima, "alimentazione": Alimentazione, "scarico": Scarico, "scocca": Scocca, "carrozzeria": Carrozzeria, "aria": Aria, "plancia": Plancia, "cellula": Cellula, "porte": Porte, "interni": Interni, "tergi": Tergi, "impianto_elettrico": ImpiantoElettrico, "schema_elettrico": SchemaElettrico, "diagnosi": DiagnosiAuto, "cassetta": Cassetta}[vista].new()
		if contenuto is DiagnosiAuto:
			contenuto.guarda_pezzo.connect(_guarda_pezzo)
			contenuto.dove = _dove_diagnosi
		if gioco:
			contenuto = gioco.contenuto(contenuto)
		contenuto.monta(nome == "usurati")
		contenuto.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT)
		cursore.set_value_no_signal(Alimentazione.LITRI if vista == "alimentazione" else 0.0)
		distanza = PEZZI[vista][1]
		_aggiorna_camera()
		passo = 0
	elif vista == "banco":
		var gamba := GambaMolleggiata.new()
		gamba.monta(nome == "usurati", sinistra)
		if sinistra:
			gamba.scale.z = -1.0
		contenuto = gamba
		passo = 0
	else:
		contenuto = parte.modello(nome, sinistra and parte.ha_lato())
		if sinistra and parte.ha_lato():
			contenuto.scale.z *= -1.0
		if parte.dati.gruppo in ["motore", "cambio", "frizione", "comandi", "raffreddamento", "clima", "alimentazione", "scarico", "scocca", "carrozzeria", "aria", "plancia", "elettrico", "cellula", "porte", "interni", "tergi"] and parte.dati.montaggio.has("alto_godot"):
			# In piedi, come sull'auto; a sinistra specchiato di lato.
			contenuto.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT) * Basis.from_scale(Vector3(1, -1 if sinistra and parte.ha_lato() else 1, 1))
		var prova: Dictionary = parte.dati.get("ispezione", parte.dati.get("controllo"))
		%Azione.text = prova.get("azione", "Misura con il %s" % prova.get("strumento", ""))
		esito.text = prova.invito
	$Supporto.add_child(contenuto)
	_solidi_chiusi()
	_centra()
	_ambienta()
	if _passi():
		_mostra_passo()


## I modelli arrivano a doppia faccia: nel gruppo specchiato la luce verrebbe rovesciata. Sono solidi chiusi, basta la faccia esterna.
func _solidi_chiusi() -> void:
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i) as BaseMaterial3D
			if mat:
				mat.cull_mode = BaseMaterial3D.CULL_BACK


func _mostra_passo() -> void:
	if lavoro.attivo and lavoro.in_sospeso():
		return  # il pezzo e' a posto, le viti ancora no
	var p: Array = _passi()[passo]
	%Azione.text = p[0]
	var testo: String = p[3]
	match testo.count("%s"):
		1:
			testo = testo % italiano("%.1f" if vista == "montati" else "%.0f", contenuto.sporgenza if vista == "montati" else Parte.carica("molla_post").quota("lunghezza_libera") if vista == "sospensione_post" else contenuto.molla.quota("lunghezza_libera"))
		2:
			var n: float = contenuto.spinta()
			testo = testo % [italiano("%.0f", snappedf(n, 50.0)), italiano("%.0f", snappedf(n / 9.81, 5.0))]
	esito.text = testo
	esito.modulate = Color.WHITE
	if lavoro.attivo:
		lavoro.prepara(p)
	if gioco:
		gioco.passo_mostrato()


func _azione() -> void:
	if gioco and not gioco.si_puo():
		return
	if _passi():
		var p: Array = _passi()[passo]
		if lavoro.attivo:
			if not lavoro.premi():
				return
			if lavoro.in_sospeso():
				get_tree().create_timer(_durata(p[1]) + 0.05).timeout.connect(lavoro.dopo_il_movimento)
		if p[2] is String or contenuto is DiagnosiAuto:
			contenuto.set(p[1], p[2])  # una scelta, non un movimento
		else:
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(contenuto, p[1], p[2], _durata(p[1]))
		var lezione: bool = gioco != null and gioco.modo == "impara"  # la camera la porta la Scuola
		if lezione:
			pass
		elif p[1] == "ruota_tolta":
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza / _lontano() if p[2] == 1.0 else distanza * _lontano(), 0.9)
		elif p[1] == "dado_duomo_tolto":
			var va: bool = p[2] == 1.0
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (1.35 if va else 1 / 1.35), 0.9)
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(perno, "position:y", ALZATA if va else 0.0, 0.9)
		elif p[1] == "testina_tolta":  # dalla gamba si scende a braccio e sterzo
			var giu: bool = p[2] == 1.0
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(perno, "position:y", -0.02 if giu else ALZATA, 0.9)
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (0.75 if giu else 1 / 0.75), 0.9)
		elif p[1] == "tamburo_tolto":  # si guarda dentro il freno
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (0.72 if p[2] == 1.0 else 1 / 0.72), 0.9)
		elif p[1] == "ganasce_tolte":  # si posano sotto al piatto: lo sguardo scende
			var posate: bool = p[2] == 1.0
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(perno, "position:y", -0.08 if posate else 0.0, 0.9)
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (1.6 if posate else 1 / 1.6), 0.9)
		elif p[1] in ["pinza_tolta", "supporto_tolto"]:  # arretra per tenere tutto nell'inquadratura
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (1.25 if p[2] == 1.0 else 1 / 1.25), 0.9)
		if vista in AUTO:
			var chiave: String = "%s %d" % [p[1], p[2]] if p[1] in ["spurgo", "circuito"] else p[1]
			if passo == _passi().size() - 1:
				chiave = ""  # finito il giro si torna a vedere tutto
			_guarda(contenuto.SGUARDI.get(chiave, [contenuto.centro, PEZZI[vista][1], PEZZI[vista][2]]))
		if vista == "sterzo" and p[1] == "volante_giro":
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(cursore.set_value_no_signal, cursore.value, -p[2], 0.9)
		if vista == "cambio" and p[1] in ["giri", "giri_curva"]:
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(func(g: float) -> void: cursore.set_value_no_signal(fposmod(g, 2.0)), contenuto.giri, p[2], Cambio.DURATE.giri)
		if p[1] in ["temperatura", "litri", "miscela"]:
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(cursore.set_value_no_signal, contenuto.get(p[1]), p[2], _durata(p[1]))
		if vista == "motore" and p[1] == "giri":
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(func(g: float) -> void: cursore.set_value_no_signal(fposmod(g, 2.0)), contenuto.giri, p[2], Motore.DURATE.giri)
		passo = (passo + 1) % _passi().size()
		_mostra_passo()
		if p[1] == "nuovo_guasto":  # il testo e' quello del guasto nuovo
			get_tree().create_timer(1.0).timeout.connect(_mostra_passo)
		return
	var r := parte.controlla(variante)
	esito.text = r.testo
	if r.has("misura"):
		esito.text = "%s: %s mm\n%s" % [parte.dati.controllo.cosa, italiano("%.2f", r.misura), r.testo]
	esito.modulate = COLORI[r.esito]


func _durata(proprieta: String) -> float:
	return {"motore": Motore.DURATE, "cambio": Cambio.DURATE}.get(vista, {}).get(proprieta, 0.9)


## Porta la camera su un punto dell'auto: [punto in metri, distanza, rotazione].
func _guarda(meta: Array) -> void:
	var da := [perno.position, distanza, rotazione]
	var a: Vector3 = contenuto.basis * (meta[0] - contenuto.centro)
	_nuovo_volo().tween_method(func(t: float) -> void:
		perno.position = da[0].lerp(a, t)
		distanza = lerpf(da[1], meta[1], t)
		rotazione = da[2].lerp(meta[2], t)
		_aggiorna_camera(), 0.0, 1.0, 0.9)


## Il cursore va da destra a sinistra come il volante. A sterzo smontato non fa nulla.
func _gira_volante(v: float) -> void:
	if contenuto is Raffreddamento:
		contenuto.temperatura = v
		esito.text = "Acqua a %.0f°. Termostato %s, ventola %s.\n%s" % [v, "chiuso" if contenuto.apertura() == 0.0 else "aperto al %.0f%%" % (contenuto.apertura() * 100.0), ["ferma", "alla prima velocità", "alla seconda velocità"][contenuto.ventola],
			"Fermati e spegni: sta per bollire." if v > 105.0 else "Livello salito di %s mm." % italiano("%.0f", contenuto.salita())]
	if contenuto is Aria:
		contenuto.miscela = v
		esito.text = "Aria calda %.0f%%, fredda %.0f%%.\n%s" % [contenuto.calda() * 100.0, 100.0 - contenuto.calda() * 100.0, "Tutta attraverso il radiatore." if v >= 1.0 else "Il radiatore è chiuso, ma l'acqua ci gira lo stesso." if v <= 0.0 else "Lo sportello mescola le due strade."]
	if contenuto is Alimentazione:
		contenuto.litri = v
		esito.text = "%s litri%s.\n%s" % [italiano("%.0f", contenuto.litri), ", spia della riserva accesa" if contenuto.in_riserva() else "",
			"La pompa non pesca più: il motore si spegne." if v < 1.0 else "Pieno: fermati al primo scatto della pistola." if v >= 35.0 else "La lancetta ne segna %s." % italiano("%.0f", contenuto.indicati(v))]
	if contenuto is Motore:
		contenuto.giri = v
		var fasi := range(4).map(func(c: int) -> String: return "%d %s" % [c + 1, Motore.FASI[contenuto.fase(c)]])
		esito.text = "Albero motore %.0f°, camme %.0f°.\n%s" % [contenuto.gradi, contenuto.gradi / 2.0, ", ".join(fasi)]
	if contenuto is Cambio:
		# Il cursore ricomincia da zero ogni due giri: conta solo di quanto lo si sposta.
		contenuto.giri += v - fposmod(contenuto.giri, 2.0)
		var staccata: bool = contenuto.pedale >= 0.5
		var rapporto: float = 0.0 if contenuto.marcia == "" or staccata else absf(contenuto.moti.finale[1] / contenuto.moti.finale[0] / contenuto._rapporto(contenuto.marcia))
		esito.text = "Marcia: %s, frizione %s.\n%s" % [Cambio.NOMI[contenuto.marcia], "staccata" if staccata else "attaccata", "Ruote ferme." if rapporto == 0.0 else "%s giri di motore per uno di ruota." % italiano("%.2f", rapporto)]
	if contenuto is Sterzo and contenuto.testine_tolte == 0.0:
		contenuto.volante_giro = -v
		esito.text = "Volante %s giri, cremagliera %s mm.\nRuota destra %s°, sinistra %s°." % [italiano("%.2f", absf(v) * 1.5), italiano("%.0f", absf(contenuto.corsa)), italiano("%.0f", absf(contenuto.gradi[0])), italiano("%.0f", absf(contenuto.gradi[1]))]


func _lontano() -> float:
	return LONTANO_ASSALE if vista == "sospensione_post" else LONTANO


## Dalla diagnosi al pezzo rovinato.
func _guarda_pezzo(pezzo: String, nome: String) -> void:
	apri(pezzo)
	mostra(nome)


func _pulsanti(etichette: Dictionary) -> void:
	for b in %Varianti.get_children():
		%Varianti.remove_child(b)
		b.queue_free()
	for v in etichette:
		var b := _pulsante(etichette[v])
		b.set_meta("variante", v)
		b.pressed.connect(mostra.bind(v))
		%Varianti.add_child(b)


func _pulsante(testo: String) -> Button:
	var b := Button.new()
	b.text = testo
	b.toggle_mode = true
	b.custom_minimum_size.y = 28
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", 14)
	return b


## Numero con la virgola decimale.
func italiano(formato: String, valore: float) -> String:
	return (formato % valore).replace(".", ",")


## Mette il centro dell'ingombro nel punto osservato.
func _centra() -> void:
	if contenuto is SospensionePosteriore or contenuto is Sterzo or contenuto is ImpiantoFreni or contenuto is Motore or contenuto is Cambio or contenuto is Comandi or contenuto is Raffreddamento or contenuto is Alimentazione or contenuto is Scarico or contenuto is Scocca or contenuto is Carrozzeria or contenuto is Aria or contenuto is Plancia or contenuto is GruppoAuto or contenuto is ImpiantoElettrico or contenuto is SchemaElettrico or contenuto is DiagnosiAuto or contenuto is Cassetta:
		contenuto.position = -(contenuto.basis * contenuto.centro)
		return
	var tutto := AABB()
	var primo := true
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		if m.get_parent() is Skeleton3D or contenuto is FrenoPosteriore and [contenuto.ruota, contenuto.pezzi.Fuso, contenuto.pezzi.Assale].any(func(n): return n == m or n.is_ancestor_of(m)) or contenuto is FrenoAnteriore and [contenuto.ruota, contenuto.gamba, contenuto.attacco, contenuto.avantreno, contenuto.terra].any(func(n): return n.is_ancestor_of(m)):
			continue  # tubo, ruota, ammortizzatore e assale non devono spostare il centro: conta il freno
		var a := contenuto.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		tutto = a if primo else tutto.merge(a)
		primo = false
	contenuto.position = -(contenuto.basis * tutto.get_center())
	var ingombro := (Transform3D(contenuto.basis) * tutto).size
	_mezza_altezza = _sotto(ingombro.y / 2.0) if parte else ingombro.y / 2.0
	_in_pianta = maxf(ingombro.x, ingombro.z) / 2.0


## Quanto scende il punto piu' basso del pezzo singolo, dai suoi vertici: con l'ingombro squadrato un pezzo storto resterebbe sospeso sul banco.
func _sotto(mezza: float) -> float:
	var basso := INF
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		if m.get_parent() is Skeleton3D or not m.mesh:
			return mezza
		var t := m.global_transform
		for s in m.mesh.get_surface_count():
			for p: Vector3 in m.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
				basso = minf(basso, (t * p).y)
	return -basso if basso < INF else mezza


func _unhandled_input(evento: InputEvent) -> void:
	if evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_LEFT:
		if evento.pressed:
			_premuto = evento.position
			_tira = lavoro.vicino_alla_leva(evento.position)
		elif _premuto.distance_to(evento.position) < 12.0:
			if contenuto is Cassetta:
				esito.text = contenuto.tocca(camera, evento.position)
			else:
				lavoro.tocca(evento.position)
		return
	if evento is InputEventMouseMotion and evento.button_mask & MOUSE_BUTTON_MASK_LEFT:
		if _tira:  # fino a dito alzato e' della leva, anche se intanto la vite e' uscita
			lavoro.trascina(evento.position - evento.relative, evento.position)
			return
		rotazione += Vector2(-evento.relative.x, evento.relative.y) * 0.008
	elif evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_WHEEL_UP:
		distanza *= 0.92
	elif evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		distanza *= 1.08
	elif evento is InputEventMagnifyGesture:
		distanza /= evento.factor
	else:
		return
	_aggiorna_camera()


func _allontana(d: float) -> void:
	distanza = d
	_aggiorna_camera()


func _aggiorna_camera() -> void:
	rotazione.y = clampf(rotazione.y, -1.5, 1.5)
	distanza = clampf(distanza, 0.07, 5.0)
	perno.rotation = Vector3(-rotazione.y, rotazione.x, 0)
	camera.position = Vector3(0, 0, distanza)
	camera.h_offset = -distanza * 0.193  # lascia libero il pannello a sinistra
	officina.metti_a_fuoco(camera, distanza, maxf(_in_pianta, _mezza_altezza) if parte else 0.0)


## Uso: godot --path game -- --foto=/tmp/a.png --vista=pastiglia_freno_ant --variante=usurata --azione
## Nella vista montati --azione si puo' ripetere: ogni volta avanza di un passo.
func _foto_da_riga_di_comando() -> void:
	var file := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--foto="):
			file = a.trim_prefix("--foto=")
		elif a.begins_with("--vista="):
			apri(a.trim_prefix("--vista="))
		elif a.begins_with("--variante="):
			mostra(a.trim_prefix("--variante="))
		elif a.begins_with("--angolo="):  # giro,inclinazione in radianti
			var g := a.trim_prefix("--angolo=").split_floats(",")
			rotazione = Vector2(g[0], g[1])
			_aggiorna_camera()
		elif a.begins_with("--mira="):  # punto guardato, in metri: x,y,z,distanza
			var m := a.trim_prefix("--mira=").split_floats(",")
			perno.position = Vector3(m[0], m[1], m[2])
			distanza = m[3]
			_aggiorna_camera()
		elif a.begins_with("--grafica="):  # alta o leggera, solo per questa foto
			officina.leggera = a.ends_with("leggera")
			grafica.set_pressed_no_signal(officina.leggera)
			_scrivi_grafica()
			_ambienta()
		elif a.begins_with("--scatta="):  # foto intermedia: in un solo lancio se ne fanno molte
			await _scatta(a.trim_prefix("--scatta="))
		elif a.begins_with("--fotogrammi="):
			fotogrammi = int(a.trim_prefix("--fotogrammi="))
		elif a == "--lavora":
			attrezzi.button_pressed = true
			await get_tree().create_timer(0.9).timeout
		elif a.begins_with("--prendi="):  # cricchetto_38,bussola_38_13,altra:chiave_15
			for x in a.trim_prefix("--prendi=").split(","):
				lavoro.prendi(x.trim_prefix("altra:"), x.begins_with("altra:"))
		elif a.begins_with("--vite="):  # numero della vite da lavorare
			await lavoro.lavora(int(a.trim_prefix("--vite=")))
		elif a.begins_with("--tieni="):  # attrezzo fermo sulla vite, per la foto
			var f: Dictionary = lavoro.viti[int(a.trim_prefix("--tieni="))]
			lavoro._monta_attrezzo(f, lavoro.accesso(f)[1])
		elif a == "--ripeti":
			await lavoro.ripeti()
		elif a.begins_with("--nm="):
			lavoro.presa.nm = float(a.trim_prefix("--nm="))
			lavoro._aggiorna()
		elif a == "--indizio":
			lavoro.indizio()
		elif a == "--collaudo":
			lavoro.mostra_collaudo()
		elif a.begins_with("--cassetta="):
			lavoro.apri_cassetta(true)
			lavoro._apri_scheda(int(a.trim_prefix("--cassetta=")))
		elif a == "--menu":
			_apri_menu(true)
		elif a == "--solo_pezzo":
			$UI.visible = false
		elif a == "--sinistra":
			scegli_lato(true)
		elif a.begins_with("--passi="):  # avanza di piu' passi
			for i in int(a.trim_prefix("--passi=")):
				_azione()
				await get_tree().create_timer(1.1 if not vista in ["motore", "cambio"] else _durata(_passi()[posmod(passo - 1, _passi().size())][1]) + 0.2).timeout
		elif a.begins_with("--salta=") and vista == "montati":  # niente animazioni: la camera va messa con --mira
			for i in int(a.trim_prefix("--salta=")):
				contenuto.set(_passi()[passo][1], _passi()[passo][2])
				passo = (passo + 1) % _passi().size()
			_mostra_passo()
		elif a.begins_with("--salta=") and vista in AUTO:  # come --passi, ma senza animazioni: molto piu' veloce
			for i in int(a.trim_prefix("--salta=")):
				var p: Array = _passi()[passo]
				contenuto.set(p[1], p[2])
				if p[1] in ["temperatura", "litri", "miscela"]:
					cursore.set_value_no_signal(p[2])
				passo = (passo + 1) % _passi().size()
				var meta: Array = contenuto.SGUARDI.get("%s %d" % [p[1], p[2]] if p[1] == "circuito" else p[1], [contenuto.centro, PEZZI[vista][1], PEZZI[vista][2]])
				perno.position = contenuto.basis * (meta[0] - contenuto.centro)
				distanza = meta[1]
				rotazione = meta[2]
			_aggiorna_camera()
			_mostra_passo()
		elif a == "--azione":
			_azione()
			if _passi():
				await get_tree().create_timer(1.1).timeout
		elif a.begins_with("--guasto=") and (contenuto is SchemaElettrico or contenuto is DiagnosiAuto):
			contenuto.scegli_guasto(a.trim_prefix("--guasto="))
			passo = 0
			_mostra_passo()
		elif a.begins_with("--prova=") and contenuto is DiagnosiAuto:
			contenuto.prova(a.trim_prefix("--prova="))
		elif a.begins_with("--pagina=") and contenuto is DiagnosiAuto:
			contenuto.mostra_pagina(int(a.trim_prefix("--pagina=")))
		elif a.begins_with("--motore=") and contenuto is DiagnosiAuto:  # mar, minimo, alto
			contenuto.letti = true
			contenuto.accendi(a.trim_prefix("--motore="), true)
		elif a.begins_with("--cambia=") and contenuto is DiagnosiAuto:
			contenuto.accusa(a.trim_prefix("--cambia="))
		elif a.begins_with("--comando=") and contenuto is SchemaElettrico:  # chiave,1
			var c := a.trim_prefix("--comando=").split(",")
			contenuto.set(c[0], float(c[1]))
		elif a.begins_with("--cursore="):  # volante o albero motore
			cursore.value = float(a.trim_prefix("--cursore="))
	if file:
		await _scatta(file)
		get_tree().quit()


func _scatta(file: String) -> void:
	await get_tree().create_timer(1.0).timeout
	for i in fotogrammi if officina.visible and not officina.leggera else 2:  # l'antialiasing somma piu' fotogrammi
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(file)
