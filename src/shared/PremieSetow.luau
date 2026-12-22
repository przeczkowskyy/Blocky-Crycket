-- WYGENEROWANE przez swiat/postacie/premie_setow.py — nie edytuj ręcznie.
-- Premie setów (propozycja, liczby robocze; Paweł 5.12.2026): komplet 5 części zbroi = procent statystyk.
-- Liczy serwer kuźni (źródło Modyfikatorów „sety”), pokazuje podpowiedź przedmiotu.
local P = {}
P.status = "propozycja"
P.zestawy = {
	bagno_swietlikarz = { nazwa = "Firefly Keeper", klasa = "mag", rzadkosc = "rare", czesci = { "bagno_swietlikarz_helm", "bagno_swietlikarz_klata", "bagno_swietlikarz_rekawice", "bagno_swietlikarz_pas", "bagno_swietlikarz_buty" }, premia = { Constitution = 0.05, Intelligence = 0.08 }, opis = "+8% Intelligence, +5% Constitution" },
	bagno_wedkarz = { nazwa = "Wizard Angler", klasa = "mag", rzadkosc = "common", czesci = { "bagno_wedkarz_helm", "bagno_wedkarz_klata", "bagno_wedkarz_rekawice", "bagno_wedkarz_pas", "bagno_wedkarz_buty" }, premia = { Intelligence = 0.06, Luck = 0.04 }, opis = "+6% Intelligence, +4% Luck" },
	bagno_zarodnikarz = { nazwa = "Sporecaster", klasa = "mag", rzadkosc = "common", czesci = { "bagno_zarodnikarz_helm", "bagno_zarodnikarz_klata", "bagno_zarodnikarz_rekawice", "bagno_zarodnikarz_pas", "bagno_zarodnikarz_buty" }, premia = { Dexterity = 0.04, Intelligence = 0.06 }, opis = "+6% Intelligence, +4% Dexterity" },
	dzungla_influencer = { nazwa = "Jungle Influencer", klasa = "mag", rzadkosc = "common", czesci = { "dzungla_influencer_helm", "dzungla_influencer_klata", "dzungla_influencer_rekawice", "dzungla_influencer_pas", "dzungla_influencer_buty" }, premia = { Constitution = 0.05, Intelligence = 0.07 }, opis = "+7% Intelligence, +5% Constitution" },
	dzungla_kokos = { nazwa = "Coconut Shaman", klasa = "mag", rzadkosc = "common", czesci = { "dzungla_kokos_helm", "dzungla_kokos_klata", "dzungla_kokos_rekawice", "dzungla_kokos_pas", "dzungla_kokos_buty" }, premia = { Intelligence = 0.07, Luck = 0.05 }, opis = "+7% Intelligence, +5% Luck" },
	dzungla_wrozbita = { nazwa = "Parrot Seer", klasa = "mag", rzadkosc = "rare", czesci = { "dzungla_wrozbita_helm", "dzungla_wrozbita_klata", "dzungla_wrozbita_rekawice", "dzungla_wrozbita_pas", "dzungla_wrozbita_buty" }, premia = { Dexterity = 0.06, Intelligence = 0.09 }, opis = "+9% Intelligence, +6% Dexterity" },
	mag1 = { nazwa = "Homebody Wizard", klasa = "mag", rzadkosc = "common", czesci = { "mag_szpiczasty_lejek", "mag_szlafrok_w_gwiazdki", "mag_rekawice_do_zmywania", "mag_sznur_od_szlafroka", "mag_kapcie_z_pomponem" }, premia = { Constitution = 0.03, Intelligence = 0.05 }, opis = "+5% Intelligence, +3% Constitution" },
	mag2 = { nazwa = "Picnic Mage", klasa = "mag", rzadkosc = "common", czesci = { "mag_kapelusz_z_gazety", "mag_peleryna_z_obrusa", "mag_mitenki_w_gwiazdki", "mag_szarfa_w_gwiazdki", "mag_sandaly_pielgrzyma" }, premia = { Intelligence = 0.05, Luck = 0.03 }, opis = "+5% Intelligence, +3% Luck" },
	mag3 = { nazwa = "Night Sage", klasa = "mag", rzadkosc = "common", czesci = { "mag_szlafmyca_medrca", "mag_szata_z_zaslony", "mag_rekawiczki_kuglarza", "mag_pas_z_fiolkami", "mag_pantofle_z_zawijasem" }, premia = { Dexterity = 0.03, Intelligence = 0.05 }, opis = "+5% Intelligence, +3% Dexterity" },
	mag4 = { nazwa = "Alchemist", klasa = "mag", rzadkosc = "common", czesci = { "mag_turban_z_recznika", "mag_kamizelka_alchemika", "mag_rekawice_alchemika", "mag_pas_alchemika", "mag_filcowe_buty" }, premia = { Constitution = 0.03, Intelligence = 0.05 }, opis = "+5% Intelligence, +3% Constitution" },
	bagno_bulgotnik = { nazwa = "Bubbler's Robes", klasa = "mag", rzadkosc = "epic", czesci = { "bagno_bulgotnik_helm", "bagno_bulgotnik_klata", "bagno_bulgotnik_rekawice", "bagno_bulgotnik_pas", "bagno_bulgotnik_buty" }, premia = { Intelligence = 0.1, Luck = 0.06 }, opis = "+10% Intelligence, +6% Luck" },
	dzungla_kaplan_slonca = { nazwa = "Sun Priest", klasa = "mag", rzadkosc = "epic", czesci = { "dzungla_kaplan_slonca_helm", "dzungla_kaplan_slonca_klata", "dzungla_kaplan_slonca_rekawice", "dzungla_kaplan_slonca_pas", "dzungla_kaplan_slonca_buty" }, premia = { Dexterity = 0.06, Intelligence = 0.1 }, opis = "+10% Intelligence, +6% Dexterity" },
	legenda_arcydruid = { nazwa = "Ancient Toad Archdruid", klasa = "mag", rzadkosc = "legendary", czesci = { "legenda_arcydruid_helm", "legenda_arcydruid_klata", "legenda_arcydruid_rekawice", "legenda_arcydruid_pas", "legenda_arcydruid_buty" }, premia = { Constitution = 0.1, Intelligence = 0.15 }, opis = "+15% Intelligence, +10% Constitution" },
	legenda_kaplan_zacmienia = { nazwa = "Eclipse Priest", klasa = "mag", rzadkosc = "legendary", czesci = { "legenda_kaplan_zacmienia_helm", "legenda_kaplan_zacmienia_klata", "legenda_kaplan_zacmienia_rekawice", "legenda_kaplan_zacmienia_pas", "legenda_kaplan_zacmienia_buty" }, premia = { Intelligence = 0.15, Luck = 0.1 }, opis = "+15% Intelligence, +10% Luck" },
	unique_arcykot = { nazwa = "Cosmic Archcat", klasa = "mag", rzadkosc = "unique", czesci = { "unique_arcykot_helm", "unique_arcykot_klata", "unique_arcykot_rekawice", "unique_arcykot_pas", "unique_arcykot_buty" }, premia = { Dexterity = 0.15, Intelligence = 0.25 }, opis = "+25% Intelligence, +15% Dexterity" },
	uczen = { nazwa = "Apprentice", klasa = "mag", rzadkosc = "rare", czesci = { "uczen_kapelusz", "uczen_szata", "uczen_rekawiczki", "uczen_szarfa", "uczen_trzewiki" }, premia = { Constitution = 0.04, Intelligence = 0.07 }, opis = "+7% Intelligence, +4% Constitution" },
	las_epik_szlam = { nazwa = "Slime Sorcerer", klasa = "mag", rzadkosc = "epic", czesci = { "las_epik_szlam_helm", "las_epik_szlam_klata", "las_epik_szlam_rekawice", "las_epik_szlam_pas", "las_epik_szlam_buty" }, premia = { Intelligence = 0.1, Luck = 0.06 }, opis = "+10% Intelligence, +6% Luck" },
	las_legenda_zoladz = { nazwa = "Golden Acorn", klasa = "mag", rzadkosc = "legendary", czesci = { "las_legenda_zoladz_helm", "las_legenda_zoladz_klata", "las_legenda_zoladz_rekawice", "las_legenda_zoladz_pas", "las_legenda_zoladz_buty" }, premia = { Dexterity = 0.1, Intelligence = 0.15 }, opis = "+15% Intelligence, +10% Dexterity" },
	pustynia_legenda_faraon = { nazwa = "Cat Pharaoh", klasa = "mag", rzadkosc = "legendary", czesci = { "pustynia_legenda_faraon_helm", "pustynia_legenda_faraon_klata", "pustynia_legenda_faraon_rekawice", "pustynia_legenda_faraon_pas", "pustynia_legenda_faraon_buty" }, premia = { Constitution = 0.1, Intelligence = 0.15 }, opis = "+15% Intelligence, +10% Constitution" },
	pustynia_epik_piaskowir = { nazwa = "Sandwhirl Robes", klasa = "mag", rzadkosc = "epic", czesci = { "pustynia_epik_piaskowir_helm", "pustynia_epik_piaskowir_klata", "pustynia_epik_piaskowir_rekawice", "pustynia_epik_piaskowir_pas", "pustynia_epik_piaskowir_buty" }, premia = { Intelligence = 0.1, Luck = 0.06 }, opis = "+10% Intelligence, +6% Luck" },
	pustynia_rzadki_astronom = { nazwa = "Star Astronomer", klasa = "mag", rzadkosc = "rare", czesci = { "pustynia_rzadki_astronom_helm", "pustynia_rzadki_astronom_klata", "pustynia_rzadki_astronom_rekawice", "pustynia_rzadki_astronom_pas", "pustynia_rzadki_astronom_buty" }, premia = { Dexterity = 0.06, Intelligence = 0.09 }, opis = "+9% Intelligence, +6% Dexterity" },
	pustynia_zwykly_plazowicz = { nazwa = "Sunbather Mage", klasa = "mag", rzadkosc = "common", czesci = { "pustynia_zwykly_plazowicz_helm", "pustynia_zwykly_plazowicz_klata", "pustynia_zwykly_plazowicz_rekawice", "pustynia_zwykly_plazowicz_pas", "pustynia_zwykly_plazowicz_buty" }, premia = { Constitution = 0.05, Intelligence = 0.08 }, opis = "+8% Intelligence, +5% Constitution" },
	pustynia_zwykly_zaklinacz = { nazwa = "Snake Charmer", klasa = "mag", rzadkosc = "common", czesci = { "pustynia_zwykly_zaklinacz_helm", "pustynia_zwykly_zaklinacz_klata", "pustynia_zwykly_zaklinacz_rekawice", "pustynia_zwykly_zaklinacz_pas", "pustynia_zwykly_zaklinacz_buty" }, premia = { Intelligence = 0.08, Luck = 0.05 }, opis = "+8% Intelligence, +5% Luck" },
	gory_epik_orzel = { nazwa = "Galewing Robes", klasa = "mag", rzadkosc = "epic", czesci = { "gory_epik_orzel_helm", "gory_epik_orzel_klata", "gory_epik_orzel_rekawice", "gory_epik_orzel_pas", "gory_epik_orzel_buty" }, premia = { Dexterity = 0.06, Intelligence = 0.1 }, opis = "+10% Intelligence, +6% Dexterity" },
	gory_legenda_burza = { nazwa = "Stormcrown Oracle", klasa = "mag", rzadkosc = "legendary", czesci = { "gory_legenda_burza_helm", "gory_legenda_burza_klata", "gory_legenda_burza_rekawice", "gory_legenda_burza_pas", "gory_legenda_burza_buty" }, premia = { Dexterity = 0.1, Intelligence = 0.15 }, opis = "+15% Intelligence, +10% Dexterity" },
	bagno_flisak = { nazwa = "Raftsman", klasa = "wojownik", rzadkosc = "common", czesci = { "bagno_flisak_helm", "bagno_flisak_klata", "bagno_flisak_rekawice", "bagno_flisak_pas", "bagno_flisak_buty" }, premia = { Constitution = 0.04, Strength = 0.06 }, opis = "+6% Strength, +4% Constitution" },
	bagno_komarnik = { nazwa = "Mosquito Hunter", klasa = "wojownik", rzadkosc = "rare", czesci = { "bagno_komarnik_helm", "bagno_komarnik_klata", "bagno_komarnik_rekawice", "bagno_komarnik_pas", "bagno_komarnik_buty" }, premia = { Luck = 0.05, Strength = 0.08 }, opis = "+8% Strength, +5% Luck" },
	bagno_muchomor = { nazwa = "Toadstool Knight", klasa = "wojownik", rzadkosc = "common", czesci = { "bagno_muchomor_helm", "bagno_muchomor_klata", "bagno_muchomor_rekawice", "bagno_muchomor_pas", "bagno_muchomor_buty" }, premia = { Dexterity = 0.04, Strength = 0.06 }, opis = "+6% Strength, +4% Dexterity" },
	dzungla_ananas = { nazwa = "Pineapple Knight", klasa = "wojownik", rzadkosc = "common", czesci = { "dzungla_ananas_helm", "dzungla_ananas_klata", "dzungla_ananas_rekawice", "dzungla_ananas_pas", "dzungla_ananas_buty" }, premia = { Constitution = 0.05, Strength = 0.07 }, opis = "+7% Strength, +5% Constitution" },
	dzungla_pirat = { nazwa = "Parrot Pirate", klasa = "wojownik", rzadkosc = "rare", czesci = { "dzungla_pirat_helm", "dzungla_pirat_klata", "dzungla_pirat_rekawice", "dzungla_pirat_pas", "dzungla_pirat_buty" }, premia = { Luck = 0.06, Strength = 0.09 }, opis = "+9% Strength, +6% Luck" },
	dzungla_turysta = { nazwa = "Machete Tourist", klasa = "wojownik", rzadkosc = "common", czesci = { "dzungla_turysta_helm", "dzungla_turysta_klata", "dzungla_turysta_rekawice", "dzungla_turysta_pas", "dzungla_turysta_buty" }, premia = { Dexterity = 0.05, Strength = 0.07 }, opis = "+7% Strength, +5% Dexterity" },
	giermek = { nazwa = "Squire", klasa = "wojownik", rzadkosc = "rare", czesci = { "kot_rycerz_giermek_helm", "kot_rycerz_giermek_zbroja", "kot_rycerz_giermek_rekawice", "kot_rycerz_giermek_pas", "kot_rycerz_giermek_buty" }, premia = { Constitution = 0.04, Strength = 0.07 }, opis = "+7% Strength, +4% Constitution" },
	kuchenny = { nazwa = "Kitchen", klasa = "wojownik", rzadkosc = "common", czesci = { "kot_rycerz_kuchenny_helm", "kot_rycerz_kuchenny_zbroja", "kot_rycerz_kuchenny_rekawice", "kot_rycerz_kuchenny_pas", "kot_rycerz_kuchenny_buty" }, premia = { Luck = 0.03, Strength = 0.05 }, opis = "+5% Strength, +3% Luck" },
	mleczarz = { nazwa = "Milkman", klasa = "wojownik", rzadkosc = "common", czesci = { "kot_rycerz_mleczarz_helm", "kot_rycerz_mleczarz_zbroja", "kot_rycerz_mleczarz_rekawice", "kot_rycerz_mleczarz_pas", "kot_rycerz_mleczarz_buty" }, premia = { Dexterity = 0.03, Strength = 0.05 }, opis = "+5% Strength, +3% Dexterity" },
	podworkowy = { nazwa = "Backyard", klasa = "wojownik", rzadkosc = "common", czesci = { "kot_rycerz_podworkowy_helm", "kot_rycerz_podworkowy_zbroja", "kot_rycerz_podworkowy_rekawice", "kot_rycerz_podworkowy_pas", "kot_rycerz_podworkowy_buty" }, premia = { Constitution = 0.03, Strength = 0.05 }, opis = "+5% Strength, +3% Constitution" },
	targowy = { nazwa = "Market", klasa = "wojownik", rzadkosc = "common", czesci = { "kot_rycerz_targowy_helm", "kot_rycerz_targowy_zbroja", "kot_rycerz_targowy_rekawice", "kot_rycerz_targowy_pas", "kot_rycerz_targowy_buty" }, premia = { Luck = 0.03, Strength = 0.05 }, opis = "+5% Strength, +3% Luck" },
	bagno_klodoklap = { nazwa = "Logjaw Armor", klasa = "wojownik", rzadkosc = "epic", czesci = { "bagno_klodoklap_helm", "bagno_klodoklap_klata", "bagno_klodoklap_rekawice", "bagno_klodoklap_pas", "bagno_klodoklap_buty" }, premia = { Dexterity = 0.06, Strength = 0.1 }, opis = "+10% Strength, +6% Dexterity" },
	legenda_krol_topieli = { nazwa = "Drowned King", klasa = "wojownik", rzadkosc = "legendary", czesci = { "legenda_krol_topieli_helm", "legenda_krol_topieli_klata", "legenda_krol_topieli_rekawice", "legenda_krol_topieli_pas", "legenda_krol_topieli_buty" }, premia = { Constitution = 0.1, Strength = 0.15 }, opis = "+15% Strength, +10% Constitution" },
	legenda_pancernik = { nazwa = "Ruin Armadillo", klasa = "wojownik", rzadkosc = "legendary", czesci = { "legenda_pancernik_helm", "legenda_pancernik_klata", "legenda_pancernik_rekawice", "legenda_pancernik_pas", "legenda_pancernik_buty" }, premia = { Luck = 0.1, Strength = 0.15 }, opis = "+15% Strength, +10% Luck" },
	unique_smok = { nazwa = "Storm Dragon", klasa = "wojownik", rzadkosc = "unique", czesci = { "unique_smok_helm", "unique_smok_klata", "unique_smok_rekawice", "unique_smok_pas", "unique_smok_buty" }, premia = { Dexterity = 0.15, Strength = 0.25 }, opis = "+25% Strength, +15% Dexterity" },
	dzungla_straznik_slonca = { nazwa = "Sun Guardian", klasa = "wojownik", rzadkosc = "epic", czesci = { "dzungla_straznik_slonca_helm", "dzungla_straznik_slonca_klata", "dzungla_straznik_slonca_rekawice", "dzungla_straznik_slonca_pas", "dzungla_straznik_slonca_buty" }, premia = { Constitution = 0.06, Strength = 0.1 }, opis = "+10% Strength, +6% Constitution" },
	las_epik_troll = { nazwa = "Forest Troll", klasa = "wojownik", rzadkosc = "epic", czesci = { "las_epik_troll_helm", "las_epik_troll_klata", "las_epik_troll_rekawice", "las_epik_troll_pas", "las_epik_troll_buty" }, premia = { Luck = 0.06, Strength = 0.1 }, opis = "+10% Strength, +6% Luck" },
	las_legenda_straznik = { nazwa = "Grove Guardian", klasa = "wojownik", rzadkosc = "legendary", czesci = { "las_legenda_straznik_helm", "las_legenda_straznik_klata", "las_legenda_straznik_rekawice", "las_legenda_straznik_pas", "las_legenda_straznik_buty" }, premia = { Dexterity = 0.1, Strength = 0.15 }, opis = "+15% Strength, +10% Dexterity" },
	pustynia_legenda_klepsydra = { nazwa = "Hourglass Warden", klasa = "wojownik", rzadkosc = "legendary", czesci = { "pustynia_legenda_klepsydra_helm", "pustynia_legenda_klepsydra_klata", "pustynia_legenda_klepsydra_rekawice", "pustynia_legenda_klepsydra_pas", "pustynia_legenda_klepsydra_buty" }, premia = { Constitution = 0.1, Strength = 0.15 }, opis = "+15% Strength, +10% Constitution" },
	pustynia_epik_skarabeusz = { nazwa = "Scarab Plate", klasa = "wojownik", rzadkosc = "epic", czesci = { "pustynia_epik_skarabeusz_helm", "pustynia_epik_skarabeusz_klata", "pustynia_epik_skarabeusz_rekawice", "pustynia_epik_skarabeusz_pas", "pustynia_epik_skarabeusz_buty" }, premia = { Luck = 0.06, Strength = 0.1 }, opis = "+10% Strength, +6% Luck" },
	pustynia_rzadki_karawana = { nazwa = "Caravan Guard", klasa = "wojownik", rzadkosc = "rare", czesci = { "pustynia_rzadki_karawana_helm", "pustynia_rzadki_karawana_klata", "pustynia_rzadki_karawana_rekawice", "pustynia_rzadki_karawana_pas", "pustynia_rzadki_karawana_buty" }, premia = { Dexterity = 0.06, Strength = 0.09 }, opis = "+9% Strength, +6% Dexterity" },
	pustynia_zwykly_kaktus = { nazwa = "Cactus Brawler", klasa = "wojownik", rzadkosc = "common", czesci = { "pustynia_zwykly_kaktus_helm", "pustynia_zwykly_kaktus_klata", "pustynia_zwykly_kaktus_rekawice", "pustynia_zwykly_kaktus_pas", "pustynia_zwykly_kaktus_buty" }, premia = { Constitution = 0.05, Strength = 0.08 }, opis = "+8% Strength, +5% Constitution" },
	pustynia_zwykly_piaskownica = { nazwa = "Sandbox Knight", klasa = "wojownik", rzadkosc = "common", czesci = { "pustynia_zwykly_piaskownica_helm", "pustynia_zwykly_piaskownica_klata", "pustynia_zwykly_piaskownica_rekawice", "pustynia_zwykly_piaskownica_pas", "pustynia_zwykly_piaskownica_buty" }, premia = { Luck = 0.05, Strength = 0.08 }, opis = "+8% Strength, +5% Luck" },
	gory_epik_dzwonnik = { nazwa = "Bellhorn Plate", klasa = "wojownik", rzadkosc = "epic", czesci = { "gory_epik_dzwonnik_helm", "gory_epik_dzwonnik_klata", "gory_epik_dzwonnik_rekawice", "gory_epik_dzwonnik_pas", "gory_epik_dzwonnik_buty" }, premia = { Dexterity = 0.06, Strength = 0.1 }, opis = "+10% Strength, +6% Dexterity" },
	gory_legenda_pasterz = { nazwa = "Stone Shepherd", klasa = "wojownik", rzadkosc = "legendary", czesci = { "gory_legenda_pasterz_helm", "gory_legenda_pasterz_klata", "gory_legenda_pasterz_rekawice", "gory_legenda_pasterz_pas", "gory_legenda_pasterz_buty" }, premia = { Constitution = 0.1, Strength = 0.15 }, opis = "+15% Strength, +10% Constitution" },
	bagno_lowca_wazek = { nazwa = "Dragonfly Hunter", klasa = "zwiadowca", rzadkosc = "rare", czesci = { "bagno_lowca_wazek_helm", "bagno_lowca_wazek_klata", "bagno_lowca_wazek_rekawice", "bagno_lowca_wazek_pas", "bagno_lowca_wazek_buty" }, premia = { Dexterity = 0.08, Luck = 0.05 }, opis = "+8% Dexterity, +5% Luck" },
	bagno_szperacz = { nazwa = "Scavenger", klasa = "zwiadowca", rzadkosc = "common", czesci = { "bagno_szperacz_helm", "bagno_szperacz_klata", "bagno_szperacz_rekawice", "bagno_szperacz_pas", "bagno_szperacz_buty" }, premia = { Constitution = 0.04, Dexterity = 0.06 }, opis = "+6% Dexterity, +4% Constitution" },
	bagno_trzcinowy = { nazwa = "Reed Wanderer", klasa = "zwiadowca", rzadkosc = "common", czesci = { "bagno_trzcinowy_helm", "bagno_trzcinowy_klata", "bagno_trzcinowy_rekawice", "bagno_trzcinowy_pas", "bagno_trzcinowy_buty" }, premia = { Dexterity = 0.06, Strength = 0.04 }, opis = "+6% Dexterity, +4% Strength" },
	dzungla_banan = { nazwa = "Banana Archer", klasa = "zwiadowca", rzadkosc = "common", czesci = { "dzungla_banan_helm", "dzungla_banan_klata", "dzungla_banan_rekawice", "dzungla_banan_pas", "dzungla_banan_buty" }, premia = { Dexterity = 0.07, Luck = 0.05 }, opis = "+7% Dexterity, +5% Luck" },
	dzungla_papuga = { nazwa = "Rainbow Parrot", klasa = "zwiadowca", rzadkosc = "rare", czesci = { "dzungla_papuga_helm", "dzungla_papuga_klata", "dzungla_papuga_rekawice", "dzungla_papuga_pas", "dzungla_papuga_buty" }, premia = { Constitution = 0.06, Dexterity = 0.09 }, opis = "+9% Dexterity, +6% Constitution" },
	dzungla_poszukiwacz = { nazwa = "Treasure Seeker", klasa = "zwiadowca", rzadkosc = "common", czesci = { "dzungla_poszukiwacz_helm", "dzungla_poszukiwacz_klata", "dzungla_poszukiwacz_rekawice", "dzungla_poszukiwacz_pas", "dzungla_poszukiwacz_buty" }, premia = { Dexterity = 0.07, Strength = 0.05 }, opis = "+7% Dexterity, +5% Strength" },
	zwiad1 = { nazwa = "Vagabond", klasa = "zwiadowca", rzadkosc = "common", czesci = { "zwiad_kaptur_z_worka", "zwiad_kurtka_z_kory", "zwiad_rekawiczki_bez_palcow", "zwiad_pasek_z_pnacza", "zwiad_trampki_wiewiorki" }, premia = { Dexterity = 0.05, Luck = 0.03 }, opis = "+5% Dexterity, +3% Luck" },
	zwiad2 = { nazwa = "Mushroom Picker", klasa = "zwiadowca", rzadkosc = "common", czesci = { "zwiad_czapka_grzybiarza", "zwiad_kamizelka_z_kieszeniami", "zwiad_rekawice_zbieracza_jagod", "zwiad_pas_zbieracza", "zwiad_lapcie_z_lyka" }, premia = { Constitution = 0.03, Dexterity = 0.05 }, opis = "+5% Dexterity, +3% Constitution" },
	zwiad3 = { nazwa = "Lumberjack", klasa = "zwiadowca", rzadkosc = "common", czesci = { "zwiad_opaska_z_lopianu", "zwiad_kubrak_drwala", "zwiad_opaski_lucznika", "zwiad_pas_z_szyszkami", "zwiad_mokasyny_z_lisci" }, premia = { Dexterity = 0.05, Strength = 0.03 }, opis = "+5% Dexterity, +3% Strength" },
	zwiad4 = { nazwa = "Poacher", klasa = "zwiadowca", rzadkosc = "common", czesci = { "zwiad_kaptur_klusownika", "zwiad_plaszcz_z_mchu", "zwiad_rekawice_z_pajeczyny", "zwiad_pas_klusownika", "zwiad_buty_klusownika" }, premia = { Dexterity = 0.05, Luck = 0.03 }, opis = "+5% Dexterity, +3% Luck" },
	bagno_rechotek = { nazwa = "Croaker Suit", klasa = "zwiadowca", rzadkosc = "epic", czesci = { "bagno_rechotek_helm", "bagno_rechotek_klata", "bagno_rechotek_rekawice", "bagno_rechotek_pas", "bagno_rechotek_buty" }, premia = { Constitution = 0.06, Dexterity = 0.1 }, opis = "+10% Dexterity, +6% Constitution" },
	legenda_lowca_ognikow = { nazwa = "Wisp Hunter", klasa = "zwiadowca", rzadkosc = "legendary", czesci = { "legenda_lowca_ognikow_helm", "legenda_lowca_ognikow_klata", "legenda_lowca_ognikow_rekawice", "legenda_lowca_ognikow_pas", "legenda_lowca_ognikow_buty" }, premia = { Dexterity = 0.15, Strength = 0.1 }, opis = "+15% Dexterity, +10% Strength" },
	legenda_jaguar = { nazwa = "Shadow Jaguar", klasa = "zwiadowca", rzadkosc = "legendary", czesci = { "legenda_jaguar_helm", "legenda_jaguar_klata", "legenda_jaguar_rekawice", "legenda_jaguar_pas", "legenda_jaguar_buty" }, premia = { Dexterity = 0.15, Luck = 0.1 }, opis = "+15% Dexterity, +10% Luck" },
	unique_ninja = { nazwa = "Moonshadow", klasa = "zwiadowca", rzadkosc = "unique", czesci = { "unique_ninja_helm", "unique_ninja_klata", "unique_ninja_rekawice", "unique_ninja_pas", "unique_ninja_buty" }, premia = { Constitution = 0.15, Dexterity = 0.25 }, opis = "+25% Dexterity, +15% Constitution" },
	tropiciel = { nazwa = "Tracker", klasa = "zwiadowca", rzadkosc = "rare", czesci = { "tropiciel_kaptur", "tropiciel_kaftan", "tropiciel_karwasze", "tropiciel_pas", "tropiciel_buty" }, premia = { Dexterity = 0.07, Strength = 0.04 }, opis = "+7% Dexterity, +4% Strength" },
	dzungla_zloty_jaguar = { nazwa = "Golden Jaguar", klasa = "zwiadowca", rzadkosc = "epic", czesci = { "dzungla_zloty_jaguar_helm", "dzungla_zloty_jaguar_klata", "dzungla_zloty_jaguar_rekawice", "dzungla_zloty_jaguar_pas", "dzungla_zloty_jaguar_buty" }, premia = { Dexterity = 0.1, Luck = 0.06 }, opis = "+10% Dexterity, +6% Luck" },
	las_epik_wilk = { nazwa = "Thorn Wolf", klasa = "zwiadowca", rzadkosc = "epic", czesci = { "las_epik_wilk_helm", "las_epik_wilk_klata", "las_epik_wilk_rekawice", "las_epik_wilk_pas", "las_epik_wilk_buty" }, premia = { Constitution = 0.06, Dexterity = 0.1 }, opis = "+10% Dexterity, +6% Constitution" },
	las_legenda_jelen = { nazwa = "Spirit Stag", klasa = "zwiadowca", rzadkosc = "legendary", czesci = { "las_legenda_jelen_helm", "las_legenda_jelen_klata", "las_legenda_jelen_rekawice", "las_legenda_jelen_pas", "las_legenda_jelen_buty" }, premia = { Dexterity = 0.15, Strength = 0.1 }, opis = "+15% Dexterity, +10% Strength" },
	pustynia_legenda_sfinks = { nazwa = "Sphinx Gaze", klasa = "zwiadowca", rzadkosc = "legendary", czesci = { "pustynia_legenda_sfinks_helm", "pustynia_legenda_sfinks_klata", "pustynia_legenda_sfinks_rekawice", "pustynia_legenda_sfinks_pas", "pustynia_legenda_sfinks_buty" }, premia = { Dexterity = 0.15, Luck = 0.1 }, opis = "+15% Dexterity, +10% Luck" },
	pustynia_epik_cierniogon = { nazwa = "Thorntail Garb", klasa = "zwiadowca", rzadkosc = "epic", czesci = { "pustynia_epik_cierniogon_helm", "pustynia_epik_cierniogon_klata", "pustynia_epik_cierniogon_rekawice", "pustynia_epik_cierniogon_pas", "pustynia_epik_cierniogon_buty" }, premia = { Constitution = 0.06, Dexterity = 0.1 }, opis = "+10% Dexterity, +6% Constitution" },
	pustynia_rzadki_wydmy = { nazwa = "Dune Runner", klasa = "zwiadowca", rzadkosc = "rare", czesci = { "pustynia_rzadki_wydmy_helm", "pustynia_rzadki_wydmy_klata", "pustynia_rzadki_wydmy_rekawice", "pustynia_rzadki_wydmy_pas", "pustynia_rzadki_wydmy_buty" }, premia = { Dexterity = 0.09, Strength = 0.06 }, opis = "+9% Dexterity, +6% Strength" },
	pustynia_zwykly_daktyle = { nazwa = "Date Picker", klasa = "zwiadowca", rzadkosc = "common", czesci = { "pustynia_zwykly_daktyle_helm", "pustynia_zwykly_daktyle_klata", "pustynia_zwykly_daktyle_rekawice", "pustynia_zwykly_daktyle_pas", "pustynia_zwykly_daktyle_buty" }, premia = { Dexterity = 0.08, Luck = 0.05 }, opis = "+8% Dexterity, +5% Luck" },
	pustynia_zwykly_latawiec = { nazwa = "Kite Flyer", klasa = "zwiadowca", rzadkosc = "common", czesci = { "pustynia_zwykly_latawiec_helm", "pustynia_zwykly_latawiec_klata", "pustynia_zwykly_latawiec_rekawice", "pustynia_zwykly_latawiec_pas", "pustynia_zwykly_latawiec_buty" }, premia = { Constitution = 0.05, Dexterity = 0.08 }, opis = "+8% Dexterity, +5% Constitution" },
	gory_epik_skalnik = { nazwa = "Cragtooth Garb", klasa = "zwiadowca", rzadkosc = "epic", czesci = { "gory_epik_skalnik_helm", "gory_epik_skalnik_klata", "gory_epik_skalnik_rekawice", "gory_epik_skalnik_pas", "gory_epik_skalnik_buty" }, premia = { Dexterity = 0.1, Strength = 0.06 }, opis = "+10% Dexterity, +6% Strength" },
	gory_legenda_yeti = { nazwa = "Rimebeard Stalker", klasa = "zwiadowca", rzadkosc = "legendary", czesci = { "gory_legenda_yeti_helm", "gory_legenda_yeti_klata", "gory_legenda_yeti_rekawice", "gory_legenda_yeti_pas", "gory_legenda_yeti_buty" }, premia = { Dexterity = 0.15, Luck = 0.1 }, opis = "+15% Dexterity, +10% Luck" },
}
-- przedmiot → id setu
P.czesc = {}
for id, s in P.zestawy do
	for _, c in s.czesci do
		P.czesc[c] = id
	end
end

-- ile części setu jest wśród założonych przedmiotów (lista albo słownik id → true)
function P.ileZalozonych(sid: string, zalozone: { [any]: any }): number
	local s = P.zestawy[sid]
	if not s then
		return 0
	end
	local jest = {}
	for k, v in zalozone do
		jest[if type(k) == "string" and v == true then k else v] = true
	end
	local n = 0
	for _, c in s.czesci do
		if jest[c] then
			n += 1
		end
	end
	return n
end

-- premie wszystkich pełnych setów: { Strength = 0.05, … } (sumowane)
function P.premieKompletow(zalozone: { [any]: any }): ({ [string]: number }, { string })
	local suma, pelne, widziane = {}, {}, {}
	for _, id in zalozone do
		local sid = P.czesc[id]
		if sid and not widziane[sid] then
			widziane[sid] = true
			local s = P.zestawy[sid]
			if P.ileZalozonych(sid, zalozone) >= #s.czesci then
				table.insert(pelne, sid)
				for k, v in s.premia do
					suma[k] = (suma[k] or 0) + v
				end
			end
		end
	end
	table.sort(pelne)
	return suma, pelne
end

return P
