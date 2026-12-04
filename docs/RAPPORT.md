# Flavor Chef

**Projectrapport · NLP & Agentic AI**

| Project | Flavor Chef | Evaluatie | 4 december 2026 |
| --- | --- | --- | --- |
| Mijn bijdrage | Werkpakket 4: lokale interface en demo | Dataset | 36 recepten |

---

## 1. Receptendataset en chunking

**Rubric: 25%.**

De dataset bevat 36 recepten: drie van Health Canada en 33 Nederlandse bewerkingen uit het Open Recipe Corpus. Per recept bewaren we ingrediënten, porties, bereiding, kooktijd, dieetlabels en de bron. De bronnen en licentie staan in de [datasetbeschrijving](../data/README.md#herkomst-van-de-agentrecepten). We hebben de kooktijden niet zelf getest.

We gebruikten LlamaIndex om recepten op te delen, FastEmbed om tekst om te zetten in vectoren (reeksen getallen) en Qdrant als lokale zoekindex. We vergeleken twee manieren om recepten in tekstblokken op te delen. De eerste maakt blokken van maximaal 96 tokens met 16 tokens overlap. De tweede houdt receptonderdelen, zoals ingrediënten en bereiding, eerst bij elkaar. Beide gebruiken hetzelfde omzettingsmodel en dezelfde index.

| Zoektest | Op tokenlengte | Per receptonderdeel |
| --- | ---: | ---: |
| Volledig bewijs in de top drie van de agenttest | 11/12 | 12/12 |
| Volledig bewijs in de aparte zoektest | 17/23 | 19/23 |

Bij deze vragen leverden receptonderdelen vaker het volledige bewijs in de eerste drie resultaten. Daarom gebruiken we die indeling in de demo.

## 2. Agent en MCP

**Rubric: 35%.**

De workflow in LangGraph houdt de vraag, route, bronnen en resultaten bij. De agent kan een recept opzoeken, hoeveelheden schalen, grammen en kilogrammen omrekenen of gewoon antwoorden. In de Groq-modus stelt `openai/gpt-oss-20b` een route voor. De code controleert die aan de hand van de vraag.

Via MCP roept de agent twee lokale Python-tools aan: `scale_ingredients` en `convert_units`. Voor schalen is de berekening **420 × 7 / 4 = 735 ml water** voor de curry van vier naar zeven porties. Voor de omrekening is **250 g = 0,25 kg**. De tool voert de berekening uit, zodat het taalmodel de hoeveelheid niet zelf hoeft te rekenen.

## 3. Evaluatie en foutanalyse

**Rubric: 20%.**

De testset bevat 20 vragen: twaalf vragen met een controleerbaar receptantwoord, één vraag over ontbrekende informatie, vijf schaalvragen, één omrekening en één begroeting. Dezelfde recepten en vragen zijn gebruikt voor beide zoekmethodes.

| Resultaat na de aanpassingen | Op tokenlengte | Per receptonderdeel |
| --- | ---: | ---: |
| Juiste routes, live met Groq | 20/20 | 20/20 |
| Correcte gecontroleerde MCP-uitkomsten | 6/6 | 6/6 |
| Volledig bronbewijs in de top drie | 11/12 | 12/12 |
| Bronantwoorden met juiste kernfeiten | 11/12 | 12/12 |

De nulmeting vóór de aanpassingen kwam uit op 18/20 juiste routes en 9/12 vragen met volledig bronbewijs in de top drie. De nieuwe versie haalde 20/20 routes. De ricottahoeveelheid valt met tokenblokken nog buiten de top drie; de agent geeft dan aan dat de gevonden bron geen antwoord bevat.

We beoordeelden de twaalf bronvragen met Ragas 0.4.4 en hetzelfde lokale Ollama-model (`qwen3.5:4b-q4_K_M`) voor beide methodes. Ragas controleert of relevante informatie is opgehaald en of het antwoord door de bron wordt ondersteund.

De tabel toont de gemiddelde score over die twaalf vragen per methode.

| Ragas-meting | Op tokenlengte | Per receptonderdeel |
| --- | ---: | ---: |
| Context Precision | 0,7222 | 0,8055 |
| Context Recall | 0,9167 | 1,0000 |
| Faithfulness | 0,8542 | 0,8750 |

De juiste waterregel vermeldt 420 ml. In een eerdere versie telde het model daar 375 ml uit een bereidingsstap bij op en antwoordde 795 ml. De interface bevat deze fout als broncontrole. In de huidige versie gebruikt de agent de gevonden ingrediëntenregel voor de expliciete totaalvraag. Ragas alleen ontdekte de oude rekenfout niet; controle tegen de receptbron was daarvoor nodig.

## 4. Lokale interface en metingen

**Rubric: 10%.**

Voor mijn werkpakket maakte ik met hulp van Codex de interface in [chef_ui.py](../chef_ui.py). Met Streamlit toont het scherm de vraag en het antwoord, de gekozen route, de gevonden receptfragmenten en de invoer en uitvoer van MCP. Beschikbare tokens en tijden staan erbij. Een ontbrekende meting heet **Niet gemeten**. Voorbeeldcijfers zijn als simulatie aangegeven.

De live demo is gecontroleerd met een zoekvraag, een schaalvraag, een omrekening en een vraag naar recepten zonder zuivel. De antwoorden waren **4 porties**, **735 ml water**, **0,25 kg** en drie receptsuggesties. De suggesties voor zonder zuivel zijn gebaseerd op veganistische labels in onze dataset.

| Live voorbeeld | Inputtokens | Outputtokens | Tijd tot eerste antwoordtoken |
| --- | ---: | ---: | ---: |
| Zoekvraag naar porties | 606 | 108 | 401 ms |
| Curry schalen naar zeven porties | 224 | 38 | Niet van toepassing: de tool geeft het antwoord |
| 250 gram omrekenen naar kilogram | 219 | 29 | Niet van toepassing: de tool geeft het antwoord |

In een eerdere live schermcontrole duurde de verwerking ongeveer 3,0 seconden voor de zoekvraag en 4,5 seconden voor de schaalvraag. Het zijn afzonderlijke metingen; de tijd kan per uitvoering verschillen.

De laatste controles omvatten twaalf schermtests, zeven tests met nagebootste Groq-antwoorden en zeven lokale integratietests. Daarnaast zijn vier vragen live via de interface gecontroleerd.

## 5. Proces en GenAI

**Rubric: 10%.**

### GenAI-verantwoording

Ik gebruikte Codex bij de implementatie en controle van de interface, testcode en documentatie. Codex hielp ook bij onderdelen van het groepswerk, zoals de zoekfunctie, agent en evaluatie. Ik gebruikte het daarnaast om dit rapport te redigeren. De cijfers komen uit de projecttests en opgeslagen meetresultaten. Mijn eigen code-review en demo-oefening moet ik nog afronden. We blijven als groep verantwoordelijk voor de code, resultaten en uitleg.

Voorbeelden van opdrachten aan Codex:

- “alles moet volgens de powerpoints zijn. Het is belangrijk simpele dingen te gebruiken want ik moet ze kunnen uitleggen.”
- “voor de mvp, bekijk ons project nu. Is dat goed? hoeveel gaan we halen dan? Bekijk het grondig”

## Conclusie

De MVP gebruikt de aanpak uit PowerPoint 1: tekst opdelen en zoeken (slides 29–45), agentroutes en tools via MCP (50–80), Ragas (84–89) en lokale modellen (93–98). De opdracht noemt Groq en Streamlit voor de live koppeling en interface. In de uitgevoerde tests vonden receptonderdelen vaker het volledige bronbewijs. De berekeningen via MCP waren correct. De fouten met ricotta en water tonen waarom we de bronfragmenten moeten controleren naast de automatische scores.

### Aanvullende veiligheidsregels

De veiligheidsregels in de code zijn een prototype en zijn niet meegenomen in de MVP-evaluatie.

De technische keuzes en lesverwijzingen staan in [PROJECTKEUZES.md](PROJECTKEUZES.md). Alleen PowerPoint 1 is gebruikt. De eerste Ollama-demo met vijf voorbeeldrecepten staat los van de agentmetingen op 36 recepten.
