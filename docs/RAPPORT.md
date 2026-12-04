# Flavor Chef

*Projectrapport · NLP & Agentic AI*

**Metingen:** 27 november 2026 · **Redactie:** 4 december 2026

**Onderwerp:** recepten zoeken, hoeveelheden berekenen en antwoorden controleren

[Doel](#doel-en-aanpak) · [Recepten](#receptendataset-en-chunking) · [Agent](#agent-en-rekentool) · [Interface](#lokale-interface-en-demo) · [Resultaten](#afwerking-na-de-mvp-review) · [Foutanalyse](#wat-er-fout-ging) · [AI-verantwoording](#genai-disclosure)

---

## Doel en aanpak

Flavor Chef zoekt receptinformatie op, past hoeveelheden aan het aantal porties aan en rekent gram en kilogram om. De toepassing combineert een receptendataset, een taalmodel en een aparte rekentool. Het rapport beschrijft de gemaakte keuzes, de testresultaten en de fouten die tijdens de ontwikkeling zijn gevonden.

Het groepswerk is verdeeld over vier onderdelen: recepten en zoeken, agent en MCP, evaluatie en de lokale interface. **Werkpakket 4 omvat de interface en demo.** De technische uitvoering is afgerond met ondersteuning van Codex. De persoonlijke code-review en demo-oefening staan nog open.

## Receptendataset en chunking

De dataset bevat **36 recepten**: drie van Health Canada en 33 Nederlandse bewerkingen uit het Open Recipe Corpus. Per recept zijn ingrediënten, porties, bereiding, kooktijd, dieetlabels en herkomst opgenomen. De [datasetbeschrijving](../data/README.md#herkomst-van-de-agentrecepten) bevat de bronnen en licentie. De kooktijden zijn overgenomen uit de bronnen en niet in de keuken getest.

Voor het zoeken zijn twee manieren van tekst opdelen vergeleken:

| Methode | Indeling | Fragmenten |
| --- | --- | ---: |
| Tokenchunks | Maximaal 96 tokens, met 16 tokens overlap | 106 |
| Receptsecties | Eerst overzicht, ingrediënten, bereiding en vervangingen scheiden; daarna dezelfde tokenlimiet | 133 |

Beide gebruiken hetzelfde meertalige MiniLM-embeddingmodel en een lokale Qdrant-index. Het embeddingmodel zet vragen en tekst om in vectoren, zodat de zoeker passende fragmenten kan vinden. De agent ontvangt maximaal drie fragmenten.

**Receptsecties zijn de standaard.** Bij de uiteindelijke zoektest stond het volledige bewijs in de top drie voor 19 van de 23 vragen, tegenover 17 met tokenchunks. De eerste proef met 18 vragen gaf dezelfde richting: 14/18 tegenover 13/18. Vijf fragmenten meesturen leverde in die eerste proef met receptfilter geen extra gevonden antwoorden op. Daarom bleef drie de standaard.

## Agent en rekentool

LangGraph bewaart de vraag, route, bronnen en toolresultaten tijdens de verwerking. In Groq-modus stelt `openai/gpt-oss-20b` een route voor. De code controleert dat voorstel aan de hand van herkenbare recepten en expliciete rekenvragen. Daarna volgt zoeken, schalen, omrekenen of een gewoon antwoord.

De MCP-server biedt twee Python-tools: `scale_ingredients` en `convert_units`. MCP verbindt de agent met deze tools. De berekeningen gebruiken `Decimal`, zodat hoeveelheden volgens vaste rekenregels worden verwerkt.

Bij een zoekvraag formuleert Groq doorgaans het antwoord op basis van de gevonden tekst. Voor een expliciete vraag naar de totale hoeveelheid van één ingrediënt gebruikt de agent de bevestigde ingrediëntenregel rechtstreeks. Zo wordt een deelhoeveelheid uit de bereiding niet opnieuw opgeteld.

## Lokale interface en demo

De interface staat in [chef_ui.py](../chef_ui.py) en gebruikt Streamlit. Daarmee kunnen de bestaande Python-agent en zijn tussenresultaten in één lokaal scherm worden getoond.

Het scherm bevat het gesprek, de gekozen route, bronfragmenten, de exacte MCP-invoer en -uitvoer, tokengebruik en responstijden. Bij schalen staan de oude en nieuwe hoeveelheden naast elkaar. Afgeronde stappen verschijnen tijdens de aanvraag en blijven bij een fout beschikbaar. Een mislukte vraag kan opnieuw worden geprobeerd.

Er zijn drie modi: lokaal, Groq en een gesimuleerd voorbeeld. Ontbrekende tokengegevens krijgen het label **Niet gemeten**. Voorbeeldcijfers zijn als simulatie gemarkeerd. De geschiedenis blijft zichtbaar, maar elke vraag wordt zelfstandig verwerkt. Antwoordtekst verschijnt na de antwoordstap en niet token voor token.

### Voorbeelden uit de live controle

| Vraag | Verwerking | Resultaat |
| --- | --- | --- |
| Voor hoeveel porties is de kikkererwtencurry bedoeld? | Receptfragmenten ophalen en antwoord formuleren | 4 porties |
| Schaal de curry van 4 naar 7 porties. | Recept ophalen en ingrediënten naar MCP sturen | Water: **420 × 7 / 4 = 735 ml** |
| Hoeveel kilogram is 250 gram? | Eenheden herkennen en `convert_units` aanroepen | **0,25 kg** |
| Welke recepten bevatten geen zuivel? | Zoeken met een filter op veganistische labels | Drie verschillende receptsuggesties |

Het zuivelfilter is een beperkte selectie op basis van de opgenomen labels. Het geeft geen volledig overzicht van alle mogelijke zuivelvrije recepten.

Een eerdere live UI-controle na de MVP-wijzigingen legde deze modelgegevens vast:

| Meting | Zoekvraag | Schaalvraag | Omrekening |
| --- | ---: | ---: | ---: |
| Inputtokens | 606 | 224 | 219 |
| Outputtokens | 108 | 38 | 29 |
| TTFT van het antwoord | 401 ms | Niet van toepassing | Niet van toepassing |

TTFT is de tijd tot de eerste antwoordtoken, gerekend vanaf de modelaanroep die het antwoord maakt. Schalen en omrekenen gebruiken het model alleen voor de route; de tool levert de uitkomst. Tokenaantallen zijn opgeteld over de modelaanroepen. Meer context kost extra inputtokens, maar minder tokens garanderen geen kortere totale verwerkingstijd: ook zoeken, toolaanroepen en API-wachttijd spelen mee.

## Afwerking na de MVP-review

### Meetopzet

De vaste evaluatieset bevat 20 vragen: twaalf beantwoordbare bronvragen, één vraag naar ontbrekende informatie, vijf schaalvragen, één omrekening en één begroeting. Beide chunkmethodes gebruiken dezelfde recepten, vragen, embeddings en maximaal drie bronfragmenten. De [referenties](../data/evaluation.json) maken de antwoorden en berekeningen controleerbaar.

De lokale test controleert routes, bronnen en tools zonder taalmodel. De live test gebruikt Groq voor de agent. De gegenereerde antwoorden zijn met Codex naast de referenties gelegd. De aparte zoektest met 23 vragen doorzoekt alle recepten zonder receptfilter; die score meet een andere stap dan de agenttest.

### Resultaten van de agent

| Meting | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Juiste route, lokaal en live | 20/20 | 20/20 |
| Juiste gecontroleerde MCP-uitkomst, lokaal en live | 6/6 | 6/6 |
| Volledig bronbewijs in de top drie | 11/12 | 12/12 |
| Bronantwoorden met de juiste kernfeiten bij inhoudelijke controle | 11/12 | 12/12 |
| Zoektest zonder receptfilter | 17/23 | 19/23 |

Bij tokenchunks ontbreekt het ricottafragment in de top drie. De agent meldt daar dat de hoeveelheid niet uit de gevonden informatie volgt. Bij de yoghurtcakevraag vinden beide methodes het juiste recept en melden ze terecht dat de bakvormmaat ontbreekt.

### Volledige Ragas-beoordeling met Ollama

Omdat de Groq-beoordelaars hun tokenlimiet bereikten, zijn de bewaarde Groq-antwoorden en bronfragmenten lokaal beoordeeld met Ragas 0.4.4 en `qwen3.5:4b-q4_K_M` via Ollama. Beide methodes kregen dezelfde twaalf bronvragen, referenties en beoordelaar. **Alle twaalf vragen zijn per metriek beoordeeld.**

| Metriek | Wat wordt beoordeeld? | Tokenchunks | Receptsecties |
| --- | --- | ---: | ---: |
| Context Precision | Relevantie en volgorde van de fragmenten | 0,7222 | 0,8055 |
| Context Recall | Dekking van de benodigde informatie | 0,9167 | 1,0000 |
| Faithfulness | Ondersteuning van het antwoord door de fragmenten | 0,8542 | 0,8750 |

Receptsecties scoren in deze run hoger op alle drie de metrieken. Deze uitkomst geldt voor de twaalf bronvragen en deze beoordelaar. Scores uit eerdere runs met andere beoordelaars kunnen niet rechtstreeks als verbetering of achteruitgang worden gelezen.

### Technische controles

De laatste afwerking doorstond twaalf schermtests, zeven tests met gesimuleerde Groq-responsen en zeven lokale integratietests. Daarbij zijn ook alle 36 recepten via de echte MCP-server herschaald. Vier live schermcontroles bevestigden de voorbeelden hierboven. Gesimuleerde storingen controleerden onder meer ongeldige sleutels, gebruikslimieten en ontbrekende meetgegevens.

De uitkomsten staan lokaal in `reports/mvp-afwerking-*.json`, met de volledige Ragas-beoordeling in `reports/mvp-afwerking-ragas-ollama.json`. De [meetprocedure](VOORTGANG.md#live-benchmark-met-groq-en-ragas) beschrijft hoe de controles worden herhaald.

## Wat er fout ging

De foutanalyse begon steeds bij de opgehaalde bronnen. Daarmee kon een zoekfout worden onderscheiden van een fout in de route of het antwoord.

| Geval | Vastgestelde oorzaak | Aanpassing en resultaat |
| --- | --- | --- |
| Ricotta en oventemperatuur | Het model koos schalen of chat in plaats van zoeken | Routecontrole toegevoegd; receptsecties leveren 475 g ricotta en 120 °C |
| Vervanging voor bloemkool | Het juiste fragment viel buiten de top drie | Bij een expliciete vervangingsvraag krijgt het vervangingsfragment een plaats in de selectie |
| Totale hoeveelheid water | Het model telde 420 ml en de deelhoeveelheid van 375 ml op tot 795 ml | De agent gebruikt nu de opgehaalde ingrediëntenregel: 420 ml |
| Recepten zonder zuivel | Vrij zoeken gaf recepten met zuivel terug | Filter op bestaande veganistische labels toegevoegd |
| “250 gram naar kilogram” | Uitgeschreven eenheden werden niet als omrekening herkend | Eenheden worden vóór de MCP-aanroep omgezet naar `g` en `kg` |

De waterfout laat een beperking van de automatische beoordeling zien. De juiste bron was opgehaald, maar het antwoord was fout. Ragas gaf het antwoord van 795 ml in de eerdere nulmeting toch Faithfulness 1,0. Vergelijking met de ingrediëntenlijst bracht de dubbeltelling aan het licht. De interface bevat daarom een **Broncontrole**; het oude antwoord blijft als foutvoorbeeld vastgelegd.

## Conclusie

De lokale toepassing verbindt recepten zoeken, Groq en MCP in één interface. Receptsecties geven op de gebruikte testvragen de beste resultaten en blijven de standaard. De gecontroleerde berekeningen zijn correct. De resterende zoekmisser met tokenchunks en de waterfout tonen waarom broncontrole nodig blijft naast een modelscore.

De technische oplevering is afgerond. De teamleden moeten hun eigen code nog nalopen en de demo en mondelinge uitleg zelfstandig oefenen.

## Gebruikt en waarom

De [projectkeuzes](PROJECTKEUZES.md) bevatten de verdere onderbouwing en lesverwijzingen. De opdrachtbron is *NLP & LLM Challenge: Agentic Culinary Assistant / Flavor Chef*, pagina's 1–3. Alleen PowerPoint 1 is gebruikt. De eerste Ollama-demo met vijf voorbeeldrecepten is een apart onderdeel en telt niet mee in bovenstaande agentmetingen.

## GenAI Disclosure

Codex is gebruikt voor code, data, tests, foutanalyse en schrijfondersteuning. Voor werkpakket 4 ging het om de Streamlit-interface, het tonen van agentgegevens, de testcode en de demo. Binnen het groepswerk hielp Codex ook met de zoekfunctie, agent, evaluatie en latere correcties.

Bij de tekst hielp Codex met het ordenen en herschrijven van dit rapport, de handleiding en de oefenvragen. Meetwaarden zijn overgenomen uit uitgevoerde controles. De voorbeeldmodus bevat duidelijk gemarkeerde simulaties.

De scope bleef beperkt tot de MVP en PowerPoint 1. Berekeningen gebeuren in code. De testset behoudt 20 vragen; modelbeoordelingen vermelden hun beoordelaar en dekking. Het waterantwoord is met de receptbron gecontroleerd, ondanks de hoge automatische score. De teamleden blijven verantwoordelijk voor code, cijfers en uitleg. De persoonlijke eindcontrole en demo-oefening zijn nog niet als afgerond vastgelegd.

<details>
<summary>Gebruikte prompts en aanleiding</summary>

**Representatieve prompts uit het project.**

1. “alles moet volgens de powerpoints zijn. Het is belangrijk simpele dingen te gebruiken want ik moet ze kunnen uitleggen.” Dit fragment stuurde het ontwerp naar de vrijgegeven lesstof en korte, verdedigbare stappen.
2. “Belangrijk, maak een markdown document met wat er gebeurd is en wat in totaal volgens de opdracht nog moet gebeuren. We gaan voor die 85 procent mvp zoda we alles goed kunnen uitleggen. Ook is het belangrijk een overzichtelijk rapport te maken. Dat moet duidelijk zijn en niet te ingewikkeld. Ook niet met heel veel tekst gwn duidelijk” Dit stuurde de scope en vorm van het rapport.
3. “voor de mvp, bekijk ons project nu. Is dat goed? hoeveel gaan we halen dan? Bekijk het grondig” Dit leidde tot een audit van de actuele versie en gerichte vragen buiten de vaste testset.
4. “doe alles nu” Dit verwees naar drie voorgestelde vervolgstappen uit die audit, namelijk Ragas afwerken, de gevonden regressies aanpakken en de verdediging voorbereiden.

</details>

---

## Bijlage — eerdere metingen

De onderstaande metingen horen bij eerdere versies. De actuele resultaten staan hierboven.

<details>
<summary>Nulmetingen op drie en 36 recepten</summary>

## Evaluatie met 36 recepten

De nulmeting van PR #7 gebruikte 20 vragen: twaalf zoekvragen met een bekend antwoord, één vraag naar ontbrekende informatie, zes schaalvragen en één begroeting. Beide chunkmethodes gebruiken dezelfde recepten, vragen, hetzelfde embeddingmodel en maximaal drie fragmenten. De referenties staan in [data/evaluation.json](../data/evaluation.json).

### Lokale meting

Deze meting gebruikt geen taalmodel voor de route of het antwoord. Ze controleert de lokale routes, bronnen en berekeningen.

| Meting | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Juiste route | 20/20 | 20/20 |
| Juiste gecontroleerde MCP-uitkomst | 6/6 | 6/6 |
| Volledig bewijs op plek 1 | 6/12 | 9/12 |
| Volledig bewijs in de top 3 | 10/12 | 11/12 |

### Live meting met Groq en Ragas

De agent gebruikte `openai/gpt-oss-20b`. Ragas gebruikte `qwen/qwen3.8-27b` als beoordelaar, nadat de eerste poging met GPT-OSS 120B tegen de dagelijkse tokenlimiet liep. Beide chunkmethodes zijn met dezelfde Qwen-beoordelaar getest.

| Meting | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Juiste route | 18/20 | 18/20 |
| Juiste gecontroleerde MCP-uitkomst | 6/6 | 6/6 |
| Volledig bewijs op plek 1 | 6/12 | 8/12 |
| Volledig bewijs in de top 3 | 9/12 | 9/12 |
| Context Precision | 0,6833 | 0,8000 |
| Context Recall | 0,9000 | 0,8000 |
| Faithfulness | 1,0000 | 0,9000 |

Context Precision beoordeelt of relevante fragmenten hoog staan. Context Recall kijkt of de benodigde informatie is opgehaald. Faithfulness kijkt of het antwoord door de opgehaalde tekst wordt ondersteund. Ragas kon bij beide methodes dezelfde tien van de twaalf zoekvragen scoren. Twee vragen kregen door een verkeerde route geen broncontext.

Bij vergelijking met de referenties waren acht van de twaalf zoekantwoorden volledig juist, bij beide methodes. Bij de yoghurtcakevraag gaf de agent terecht aan dat de bakvormmaat niet in de opgehaalde informatie stond. De schaalvraag over Quiche Lorraine leverde onder andere 200 g deeg en twee eieren op voor vier porties.

De uitvoer staat lokaal in `reports/evaluation-expanded.json` en `reports/ragas-expanded.json`, met datasetversies en instellingen. De commando's om de meting te herhalen staan in [VOORTGANG.md](VOORTGANG.md#live-benchmark-met-groq-en-ragas).

### Wat er fout ging

Bij een fout is eerst gecontroleerd of de juiste receptinformatie was opgehaald.

- **Verkeerde route:** de ricottavraag ging naar schalen. De vraag naar de oventemperatuur ging naar chat en kreeg 90 °C als antwoord, terwijl het recept 120 °C vermeldt.
- **Gemist fragment:** de vervanging voor bloemkool stond wel in de index, maar buiten de top 3. De agent kreeg die informatie dus niet mee.
- **Verkeerd antwoord met de juiste bron:** bij de watervraag waren de juiste 420 ml opgehaald. Het model telde daar de 375 ml uit een bereidingsstap opnieuw bij en antwoordde 795 ml. Die 375 ml maken al deel uit van het totaal. Ragas gaf dit antwoord bij beide methodes toch Faithfulness 1,0.

De watervraag is als **Broncontrole** in de interface opgenomen. De vastgelegde 795 ml dient als foutvoorbeeld; de juiste referentie is 420 ml. De gewone zoekdemo gebruikt de portievraag.

Op deze testset geven receptsecties vaker het bewijs op de eerste plek. In de live top 3 is er geen verschil. De rekentool geeft alle zes gecontroleerde uitkomsten juist terug.

De [MVP-nameting](#live-nameting-op-de-mvp) toont wat de routecontrole, selectie van vervangingsfragmenten en antwoordregel voor ingrediënttotalen hebben veranderd.

### Eerste proef met drie recepten

Vóór de uitbreiding is getest met drie recepten en 18 vragen. Lokaal waren beide methodes correct voor 18/18 routes en 6/6 schaaluitkomsten. De [bewaarde baseline](../reports/baseline.json) hoort bij die versie.

De live proef gebruikte GPT-OSS 20B voor de agent en GPT-OSS 120B voor Ragas. Beide methodes haalden 16/18 routes en 6/6 schaaluitkomsten. Ragas scoorde negen van de elf zoekvragen:

| Metriek | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Context Precision | 0,7593 | 0,7778 |
| Context Recall | 0,8889 | 0,7778 |
| Faithfulness | 0,8889 | 1,0000 |

De uitvoer stond in `reports/ragas.json`, met tokengegevens en tijden voor 58 agentaanroepen en TTFT voor 22 antwoordaanroepen. Deze eerdere proef heeft een andere dataset, vraagset en beoordelaar dan de meting met 36 recepten. De cijfers zijn daarom geen rechtstreekse voor-en-na-vergelijking.

</details>

<details>
<summary>Eerste MVP-nameting en gedeeltelijke Groq-beoordeling</summary>

## MVP-oplevering

**Uitgangspunt.** PR #6 leverde de live interface op. PR #7 leverde de live nulmeting op de uitgebreide dataset. De huidige testset bewaart negentien van de twintig vragen van PR #7, inclusief alle twaalf bronvragen, de vraag naar de bakvormmaat en de Quiche Lorraine-schaalvraag. De losse schaalvraag over 200 g maakte plaats voor **250 g → 0,25 kg**. De omgekeerde conversie en een expliciet onbekende recepttitel zitten in de integratietests. [Gebruikt en waarom](PROJECTKEUZES.md#27-november-2026--keuzes-voor-de-mvp-oplevering)

**Gerichte live vergelijking.** Op de versie vóór de fixes koos Groq bij receptsecties twee maal de goede route. Het antwoord op de watervraag was **795 ml** ondanks het opgehaalde ingrediëntentotaal. Met de wijzigingen geeft dezelfde methode de juiste receptenroute en levert ze **475 g ricotta** en **120 °C**. De curryvervanging staat voortaan als derde fragment in beide strategieën. Het antwoord noemt wortel, aubergine, pompoen en broccoli. Bij de watervraag kwam de ingrediëntregel met **420 ml water** op plek 1 bij secties en plek 2 bij tokens. De agent gebruikt die regel rechtstreeks als totaal. Voor ricotta mist de tokenmethode nog het fragment en meldt het model dat de hoeveelheid ontbreekt. De sectiemethode haalt het bewijs op plek 3 op.

**Lokale benchmark.** Beide methodes haalden 20/20 routes en 6/6 MCP-uitkomsten. In de top 3 kwam volledig bronbewijs bij 11/12 vragen met tokenchunks en bij 12/12 met receptsecties. De afzonderlijke zoekvergelijking zonder receptfilter mat 19 unieke vragen. Die haalde 14/19 met tokenchunks en 15/19 met receptsecties. Vergelijk de aantallen per methode binnen elke test, aangezien de vraagsets verschillen.

### Live nameting op de MVP

| Meting | Op tokenlengte | Per receptsectie |
| --- | ---: | ---: |
| Verwachte route | 20/20 | 20/20 |
| Gecontroleerde MCP-uitkomsten | 6/6 | 6/6 |
| Volledig bronbewijs in top 3 | 11/12 | 12/12 |
| Handmatig juiste antwoorden op beantwoordbare bronvragen | 11/12 | 12/12 |
| Inputtokens voor 33 agentaanroepen | 9619 | 9100 |
| Outputtokens voor 33 agentaanroepen | 1445 | 1350 |
| Mediane antwoord-TTFT over 13 antwoordaanroepen | 368 ms | 264 ms |

De live nulmeting uit PR #7 haalde voor beide methodes 18/20 routes en 9/12 met volledig bronbewijs in de top 3. De 19 gedeelde vragen, waaronder alle twaalf bronvragen, blijven vergelijkbaar. Bij yoghurtcake vonden beide strategieën het juiste recept en meldden ze terecht dat de afmetingen van de bakvorm ontbreken. De enige inhoudelijke misser bij de beantwoordbare vragen is de hoeveelheid ricotta in de tokenmethode. De agent onthoudt zich daar van een hoeveelheid omdat het relevante fragment ontbreekt.

| Ragas met Qwen | Op tokenlengte | Per receptsectie |
| --- | ---: | ---: |
| Context Precision | 0,6167 (10/12) | Geen score (0/12) |
| Context Recall | 0,9000 (10/12) | Geen score (0/12) |
| Faithfulness | 1,0000 (10/12) | Geen score (0/12) |

De live agentrun leverde voor beide strategieën alle antwoorden en tussenresultaten op. De Qwen-beoordelaar bereikte zijn dagelijkse Groq-tokenlimiet na de eerste tien tokenvragen. Een poging met alleen ontbrekende beoordelingen werd ook na de door Groq opgegeven wachttijd begrensd. De gedeeltelijke resultaten en foutlog zijn bewaard. Voor een vergelijking met volledige dekking gebruiken we de [lokale Ragas-beoordeling na de MVP-review](#volledige-ragas-beoordeling-met-ollama).

**Reproduceerbaarheid.** De [meetcommando’s](VOORTGANG.md#live-benchmark-met-groq-en-ragas) bouwen beide Qdrant-indexen en gebruiken top 3. De beoordelaar voor vergelijking met PR #7 is `qwen/qwen3.8-27b`, met `openai/gpt-oss-20b` voor de agent. Een tussentijdse poging met de oude GPT-OSS 120B-beoordelaar liep tegen de gebruikslimiet aan. De JSON-rapporten zijn lokaal. Ze bevatten corpus- en testsethashes, bronfragmenten, gekozen route, tool- en antwoorduitvoer en de beschikbare metingen.

**Demoketen.** Streamlits live controle testte het antwoord **4 porties**, de schaaluitkomst **735 ml** en `convert_units` met **0,25 kg**. De zoekvraag gebruikte 606 inputtokens en 108 outputtokens, met een antwoord-TTFT van 401 ms. De schaalvraag gebruikte 224 inputtokens en 38 outputtokens. De conversie gebruikte 219 inputtokens en 29 outputtokens. Bij die twee vragen komen de routetokens van Groq en de berekening van MCP. De conversie is ook via de browser uitgevoerd. Gebruik het vroegere antwoord van **795 ml** voor de diagnose tijdens de verdediging.

**Regressie.** Twaalf schermtests, zeven Groq-protocoltests en zes integratietests met de echte lokale zoekfunctie en MCP-server slaagden. De gecombineerde lokale vraag “Zoek de curry en schaal die naar 7 porties” toont de route, drie fragmenten en `scale_ingredients` met **735 ml**.

</details>
