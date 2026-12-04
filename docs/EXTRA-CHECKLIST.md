# Extra functies en uitbreidingen

Dit document bevat een aanvullend overzicht van extra functies, verbeteringen en bijbehorende testgevallen voor Flavor Chef. Het dient als aanvulling op de algemene MVP-checklist en biedt ruimte om nieuwe functionaliteiten, uitgevoerde tests en toekomstige uitbreidingen overzichtelijk te documenteren.

Per uitbreiding worden de belangrijkste implementatiestappen, testresultaten en eventuele resterende aandachtspunten bijgehouden. Zo blijft de voortgang van bijkomende ontwikkelingen duidelijk en kan het document geleidelijk meegroeien met het project.

---

## 1. Safety Rails – aanvullend prototype

### 1.1 Implementatie

- [x] Maak een aparte module `safety_rails.py` met eerste controles voor invoer, uitvoer en mogelijke allergenen.
- [x] Koppel de controles aan de uitvoeringsketen in `chef_agent.py`.
- [x] Voeg NeMo Guardrails 0.25.0 toe aan de Python-afhankelijkheden. De bibliotheek is nog niet geïntegreerd in de agent.
- [x] Breid de allergieherkenning uit met verschillende natuurlijke formuleringen voor acht allergenengroepen.
- [x] Voorkom onterechte allergieblokkeringen door ingrediënten als volledige woorden te controleren.

### 1.2 Uitgevoerde tests

- [x] Test gewone kookvragen en promptinjecties met rechtstreekse functietests.
- [x] Test lege uitvoer.
- [x] Test vijf allergenen: noten, pinda, gluten, ei en soja.
- [x] Test vier natuurlijke allergieformuleringen: melk, noten, pinda en gluten.
- [x] Test vier veilige of gewone antwoorden om onterechte blokkeringen te controleren.
- [ ] Test de allergiecontrole via de volledige agent en Streamlit-interface met verschillende recepten en formuleringen.
- [ ] Test promptinjecties met verschillende formuleringen via de volledige agent.

### 1.3 Nog uit te voeren

- [ ] Implementeer en test aanvullende controles voor voedselveiligheid en kruisbesmetting.
- [ ] Integreer NeMo Guardrails daadwerkelijk in de agent en evalueer het effect.
- [ ] Voer de volledige veiligheidstestset opnieuw uit en documenteer de resultaten in het [projectrapport](RAPPORT.md#eerste-implementatie-van-safety-rails).

**Opmerking:** de uitgevoerde allergietests controleren de Python-functie rechtstreeks. Ze bewijzen niet dat de volledige agent allergenen in alle situaties veilig detecteert. De huidige implementatie blijft een prototype.

---

## 2. Toekomstige uitbreidingen

Nieuwe functies en verbeteringen kunnen hieronder worden toegevoegd. Per uitbreiding kunnen de implementatie, tests en resterende aandachtspunten worden bijgehouden.