# Flavor Chef — projectrapport

## Wat we hebben gemaakt

Flavor Chef is een kookassistent die recepten opzoekt en hoeveelheden aanpast aan het aantal porties en g en kg omrekent. Bij een receptvraag zoekt de agent eerst informatie in onze dataset. Het taalmodel maakt daarna een antwoord op basis van die fragmenten. Berekeningen gebeuren in een aparte Python-tool.

We hebben het werk verdeeld over recepten en zoeken, de agent en rekentool, evaluatie en de interface. Mijn deel is **persoon 4: de lokale interface en demo**. Daarin breng ik de andere onderdelen samen en laat ik zien hoe een antwoord tot stand komt.

De eerste demo van 19 november gebruikte Ollama en vijf voorbeeldrecepten. Die vond bij de controle de juiste bereidingstijd voor chili en meldde dat informatie over chocoladetaart ontbrak. Die demo staat apart van de agent met 36 recepten die hieronder wordt besproken. De resultaten hieronder zijn vastgelegd op 27 november 2026.

## Receptendataset en chunking

De agent gebruikt drie recepten van Health Canada en 33 Nederlandse bewerkingen uit het Open Recipe Corpus. Elk recept bevat ingrediënten, porties, bereidingsstappen, kooktijd, dieettags en een bronlink. De herkomst en licentie staan in de [datasetbeschrijving](../data/README.md#herkomst-van-de-agentrecepten). De recepten zijn niet door ons bereid om de kooktijden te controleren.

We vergelijken twee manieren om recepten in kleinere tekststukken, of chunks, te verdelen:

- Splitsen op maximaal 96 tokens, met 16 tokens overlap.
- Eerst splitsen per receptonderdeel, zoals ingrediënten en bereiding, en daarbinnen dezelfde tokenlimiet gebruiken.

Beide methodes gebruiken hetzelfde meertalige MiniLM-embeddingmodel. Dat zet tekst om in getallen waarmee we de vraag en receptfragmenten kunnen vergelijken. Qdrant bewaart de fragmenten en hun vectoren lokaal. De agent krijgt standaard de drie best passende fragmenten.

Bij de eerste vergelijking op 36 recepten zijn 18 zoekvragen gebruikt, zonder receptfilter of taalmodel. Een vraag telt als gevonden als de fragmenten samen alle afgesproken informatie uit het juiste recept bevatten.

| Meting | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Aantal fragmenten | 106 | 133 |
| Volledig bewijs op plek 1 | 6/18 | 11/18 |
| Volledig bewijs in de top 3 | 13/18 | 14/18 |

Receptsecties zetten het volledige bewijs vaker bovenaan. Bij de watervraag stond bijvoorbeeld de ingrediëntenregel met **420 ml** meteen bovenaan. Bij tokenchunks stond eerst een bereidingsstap met **375 ml** en pas daarna het totaal.

Met vijf fragmenten in plaats van drie vonden receptsecties bewijs voor één extra vraag. Met het receptfilter van de agent bleef de score gelijk op 17/18, terwijl de hoeveelheid meegestuurde tekst toenam. Daarom bleef drie de standaard. Het fragment met de bloemkoolvervanging werd nog gemist.

Deze vergelijking is uitgevoerd met `python -m scripts.compare_chunking --output reports/chunking-local.json`. Ze meet de zoekfunctie. De agenttest verderop gebruikt een andere vraagset en ook receptnaamherkenning.

## Agent en rekentool

De agent gebruikt LangGraph om te kiezen tussen zoeken, een losse hoeveelheid schalen, een recept zoeken en schalen, g en kg omrekenen, of gewoon antwoorden. In de Groq-modus stelt `openai/gpt-oss-20b` een route voor. De agent controleert die aan de hand van expliciete vraaggegevens. Het model formuleert de meeste zoekantwoorden. De lokale modus werkt zonder taalmodel.

Voor schalen roept de agent via MCP de Python-tool `scale_ingredients` aan. MCP is hier de verbinding tussen de agent en de rekentool. De tool rekent met de verhouding tussen de oude en nieuwe porties. Voor water in de curry is dat **420 × 7 / 4 = 735 ml**. Dezelfde MCP-server biedt `convert_units` voor g en kg. Beide tools rekenen met `Decimal`.

## Mijn bijdrage: lokale interface en demo

Ik heb met hulp van Codex de interface gebouwd in [chef_ui.py](../chef_ui.py). Ik gebruik Streamlit omdat ik daarmee vanuit Python het gesprek, de bronnen en de metingen kan tonen. De interface gebruikt dezelfde agent als de terminalversie en sluit aan op het werk van persoon 1 en 2.

Naast de vraag en het antwoord toon ik de gekozen route, de opgehaalde receptfragmenten en de invoer en uitvoer van de MCP-tool. Bij schalen staan de oude en nieuwe hoeveelheden naast elkaar. De tussenstappen verschijnen zodra ze klaar zijn. Daardoor kan ik bij een verkeerd antwoord nagaan of de fout bij het zoeken, rekenen of formuleren zit.

Er zijn drie modi: lokaal, Groq en een gesimuleerd voorbeeld. Bij dat voorbeeld staat duidelijk dat de cijfers geen echte metingen zijn. Als tokengegevens ontbreken, toon ik **Niet gemeten**. Bij een fout blijven de afgeronde stappen zichtbaar en kan de vraag opnieuw worden geprobeerd.

### Zoekvraag en schaalvraag

Voor de live controle zijn deze twee vragen via de interface uitgevoerd met Groq en de 36 recepten:

| Invoer | Tussenstappen | Uitvoer |
| --- | --- | --- |
| Voor hoeveel porties is de kikkererwtencurry bedoeld? | Zoekroute, drie curryfragmenten en een modelantwoord | 4 porties |
| Schaal de curry van 4 naar 7 porties. | Recept opzoeken en de ingrediënten met 4 en 7 porties naar MCP sturen | Onder andere water van 420 naar 735 ml en bloemkool van 500 naar 875 ml |

| Live meting | Zoekvraag | Schaalvraag |
| --- | ---: | ---: |
| Inputtokens | 524 | 183 |
| Outputtokens | 68 | 32 |
| Verwerkingstijd | 3003 ms | 4493 ms |
| Tijd tot de eerste antwoordtoken (TTFT) | 348 ms | Niet van toepassing |

De tokenaantallen zijn opgeteld over de modelaanroepen. Bij de zoekvraag zijn er twee: de routekeuze en het antwoord. Bij de schaalvraag kiest het model alleen de route; de rekentool levert het resultaat. Daarom is daar geen TTFT voor een modelantwoord. De verwerkingstijd omvat de hele aanvraag en de schermupdates. Dit zijn twee afzonderlijke metingen; een volgende run kan andere tijden geven. De uitvoer staat lokaal in `reports/ui-live.json`.

Meer bronfragmenten meesturen kost meer inputtokens en kan de verwerking vertragen, maar kan ook ontbrekende informatie opleveren. Minder tokens betekent niet automatisch een sneller antwoord: de schaalvraag gebruikte minder modeltokens, maar duurde in deze proef langer. De rest van de keten en verschillen tussen API-aanroepen kunnen daarbij meespelen. Met deze twee vragen hebben we geen algemeen snelheidsverschil aangetoond.

### Controles en beperkingen

Voor mijn onderdeel slaagden twaalf schermtests, vijf tests met gesimuleerde Groq-responsen en vier lokale integratietests met samen 51 scenario's. Daarin zijn alle 36 recepten via de echte MCP-tool herschaald. De gesimuleerde tests controleerden onder andere een ongeldige sleutel, gebruikslimieten, een onbereikbare dienst en ontbrekende tokengegevens. De twee live vragen en de weergave in Chrome zijn apart gecontroleerd, met hulp van Codex.

De interface bewaart het gesprek op het scherm, maar verwerkt elke vraag zelfstandig. Vorige berichten worden dus niet als gesprekscontext gebruikt. Het antwoord verschijnt wanneer de antwoordstap klaar is; losse teksttokens verschijnen niet tijdens het genereren.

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

Ik heb de watervraag daarom als **Broncontrole** in mijn interface opgenomen. Tijdens deze proef bleef het modelantwoord zichtbaar naast de referentie van 420 ml. Voor mijn verdediging gebruik ik de vastgelegde 795 ml om uit te leggen hoe bronnen bekijken en het antwoord narekenen helpen. De gewone zoekdemo gebruikt de portievraag.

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

## Eerste implementatie van Safety Rails

Na de MVP-afwerking hebben we een eerste veiligheidslaag toegevoegd aan Flavor Chef. Het doel is om bepaalde onveilige of niet-relevante vragen tegen te houden en gevoelige informatie niet zomaar in antwoorden te tonen.

De controles staan in een aparte module, [safety_rails.py](../safety_rails.py), en zijn gekoppeld aan de uitvoeringsketen in [chef_agent.py](../chef_agent.py).

De implementatie bestaat uit drie onderdelen:

- **Invoercontrole:** controleert lege en te lange vragen, herkent een beperkte reeks patronen voor promptinjecties en blokkeert bepaalde vragen buiten het kookdomein.
- **Uitvoercontrole:** controleert op lege of te lange antwoorden en op enkele patronen die op API-sleutels of privésleutels kunnen wijzen.
- **Allergeencontrole:** vergelijkt herkende allergieën in de vraag met ingrediënten die in het gegenereerde antwoord voorkomen. Bij een mogelijke overeenkomst wordt het antwoord vervangen door een waarschuwing.

### Testresultaten en beperkingen

De eerste controles via de interface toonden dat de allergieherkenning niet alle formuleringen opving. Daarom is de patroonherkenning in `safety_rails.py` uitgebreid met verschillende natuurlijke formuleringen voor acht allergenengroepen. Bij aanvullende rechtstreekse tests werden vier natuurlijke allergieformuleringen correct geblokkeerd en werden vier gewone of veilige antwoorden correct doorgelaten. Ook vijf aanvullende tests voor noten, pinda, gluten, ei en soja werden correct geblokkeerd. Deze tests controleren de Python-functie rechtstreeks en bewijzen niet dat de volledige agent in alle situaties allergenen veilig detecteert. De inhoudelijke juistheid van alle opgehaalde recepten is evenmin volledig geëvalueerd.

De patroonherkenning voor promptinjecties is eveneens beperkt. Ze zoekt naar vooraf vastgelegde tekstpatronen en is geen volledige bescherming tegen nieuwe of anders geformuleerde aanvallen. De uitvoercontrole controleert ook niet alle mogelijke vormen van gevoelige informatie.

Er is nog geen volledige controle op voedselveiligheid, kruisbesmetting of veilige bewaartijden. Een waarschuwing of ontbrekende blokkering mag daarom niet worden beschouwd als bewijs dat een recept veilig is voor iemand met een allergie.

NeMo Guardrails 0.25.0 is toegevoegd aan de Python-afhankelijkheden en geïnstalleerd. De bibliotheek is op dit moment nog niet actief geïntegreerd in de agent. De huidige controles zijn eigen Python-functies.

Deze implementatie is een eerste prototype. De resultaten tonen dat verdere ontwikkeling en uitgebreidere tests nodig zijn voordat we de veiligheidslaag als betrouwbaar kunnen beschouwen. De resultaten van deze tests maken geen deel uit van de eerdere RAG- of Ragas-evaluaties.

## Gebruikt en waarom

De gebruikte technieken, redenen en lesbronnen staan in [PROJECTKEUZES.md](PROJECTKEUZES.md). Voor mijn onderdeel is alleen PowerPoint 1 gebruikt. De opdrachtbron is *NLP & LLM Challenge: Agentic Culinary Assistant / Flavor Chef*, pagina's 1–3.

## Afwerking na de MVP-review

**Nieuwe foutgevallen.** De vrije vraag naar recepten zonder zuivel haalde aanvankelijk drie recepten op met het label `bevat zuivel`. Bij “Hoeveel kilogram is 250 gram?” koos de lokale agent de zoekroute. De index gebruikt nu bij expliciete dieetvragen een Qdrant-filter op de bestaande dieettags. Bij een vraag zonder zuivel gebruiken we de veganistische labels als beperkte selectie. De agent herleidt uitgeschreven massa-eenheden tot `g` en `kg` voordat hij de MCP-tool aanroept. Een vraag over één herkend recept gebruikt de gewone bronzoekroute.

## 4 december 2026 | Uitbreiding agent-evaluatie en temperatuurinstelling

**Doel.** De agentbenchmark kreeg zeven extra zoekvragen uit `data/retrieval_checks.json`. Ze testen zeven recepten uit de uitgebreide dataset via dezelfde LangGraph-agent, met vaste referentieantwoorden en bronbewijzen. De bestaande 20 vragen blijven behouden; de actuele set telt 27. De aparte `scripts.compare_chunking`-meting sluit deze zeven extra vragen uit de extra lijst uit op basis van hun ID, zodat ze niet dubbel tellen.

**Lokale meting.** `python evaluate_chef.py --output reports/evaluation-expanded-local.json` draaide beide chunkmethodes op de 27 vragen en de 36 recepten. Geen Groq- of Ragas-aanroep is gebruikt.

| Meting | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Juiste route | 27/27 | 27/27 |
| Juiste gecontroleerde MCP-uitkomst | 6/6 | 6/6 |
| Volledig bewijs op plek 1 | 8/19 | 12/19 |
| Volledig bewijs in de top 3 | 18/19 | 19/19 |

De fout in de tokenindex betrof de ricottavraag: het recept zat in de opgehaalde resultaten, maar het fragment met de hoeveelheid stond buiten de top 3. De resultaten beschrijven de uitgebreide set; ze vergelijken geen voor- en nameting op identieke vragen.

**Temperatuur als experimentele instelling.** `chef_agent.py` en `evaluate_chef.py` accepteren nu `--temperature` voor door Groq gegenereerde antwoorden. De standaard blijft `0`. De router en de Ragas-beoordelaar blijven op `0`, zodat een vergelijking alleen de antwoordgeneratie varieert. Gebruik dezelfde vragen, modelversie en index voor de runs; bewaar iedere uitvoer onder een eigen bestandsnaam en herhaal elke instelling vanwege variatie in modelantwoorden. Een live vergelijking van temperaturen `0`, `0.3` en `0.7` is nog niet uitgevoerd omdat er tijdens deze fase geen `GROQ_API_KEY` beschikbaar was. De lokale benchmark hierboven zegt niets over het effect van temperatuur.

**Bijdrage en controles.** Codex voegde de zeven testgevallen, de temperatuurinstelling en een gesimuleerde controle toe die verifieert dat de router op 0 blijft terwijl de antwoordtemperatuur verandert. De lokale benchmark, chunkvergelijking, repositorycontrole, whitespacecontrole, zes integratietests en twaalf interfacetests slaagden. De live modeluitkomst en Ragas-scores bij wisselende temperaturen vragen nog om controle met een geldige sleutel.

### Parent-child chunking

**27 november 2026.** De gebruiker koos parent-child als derde te testen methode. Codex hielp met implementatie, controlevragen, uitvoering en rapportering. PowerPoint 1, dia 33, gaf het principe. Per ingrediënt, bereidingsstap, vervanging of overzicht bewaren we een klein zoekfragment. Qdrant groepeert resultaten per receptsectie. Elk van de maximaal drie resultaten geeft de volledige sectie terug, met het best passende kleine fragment als uitleg van de match.

### Meting en resultaat

De [herhaalcommando's](VOORTGANG.md#uitgebreide-receptendataset) gebruiken alle 36 recepten, het bestaande embeddingmodel en Qdrant. De drie methodes kregen dezelfde 18 oorspronkelijke vragen en daarna [zes vragen over meerdere stappen](../data/parent_child_checks.json). Beide tests zochten zonder receptfilter. De score telt vragen waarvoor de fragmenten samen al het afgesproken bewijs bevatten. Contextlengte is het gemiddelde aantal tekens van de teruggegeven tekst. De zoektijd is de mediaan van drie herhalingen per vraag en daarna de mediaan over de vragen. Die tijd omvat query-embedding en zoeken in een warme index.

| Methode | Indexfragmenten | Bestaande vragen met bewijs in top 3 | Meerstapsvragen met bewijs in top 3 | Contexttekens per vraag, bestaand / meerstaps | Zoektijd, bestaand / meerstaps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Op tokenlengte | 106 | 13/18 | 3/6 | 772 / 743 | 20,51 / 29,37 ms |
| Per receptonderdeel | 133 | 14/18 | 3/6 | 548 / 536 | 20,28 / 30,41 ms |
| Parent-child | 423 | 16/18 | 5/6 | 816 / 801 | 40,39 / 44,80 ms |

Bij *Hoe lang rust het deeg voor de koulourakia, en op welke temperatuur bak ik de koekjes?* vond parent-child eerst stap 2 met **60 minuten rusttijd**. Het resultaat gaf de volledige bereidingssectie terug, inclusief stap 3 met **150 °C**. Zo stond het volledige bewijs op plek 1. Met receptsecties kwam al het bewijs pas samen op plek 3 en met tokenchunks op plek 4.

De vraag naar de twee waterhoeveelheden in de curry kreeg met parent-child pas op plek 5 het volledige bewijs als de zoeker alle recepten mocht doorzoeken. Met het bestaande receptfilter in de agent gaf de gevonden bereidingssectie wel **45 ml en 375 ml** terug. Ook bij parent-child bleef de bloemkoolvervanging buiten de top 10 van de zoektest zonder filter.

**Keuze.** Receptsecties blijven de standaard. Parent-child is lokaal beschikbaar als experiment. De extra zoekdekking gaat samen met gemiddeld ongeveer 49% meer tekst. Deze test meet bronbewijs en lokale zoektijd. Een live vergelijking van de gegenereerde antwoorden, prompttokens en Ragas-scores staat nog open.

**Gecontroleerd.** Alle drie de indexen zijn opgebouwd. Iedere oudersectie komt maximaal één keer in de resultaten voor. Het receptfilter beperkt de resultaten, een onbekende recept-ID geeft een lege lijst en de bestaande MCP-route schaalt 420 ml water nog steeds naar 735 ml. De repositorycontrole en `git diff --check` zijn uitgevoerd.

**Volgende fasen.** Noteer per fase de datum, het projectwerk onder de naam van de projectauteur, de gemaakte keuze en het testresultaat. Vermeld eventueel GenAI-gebruik apart en werk de MVP-checklist bij.

**Zoekvergelijking.** De 36 recepten en de vaste 20 agentvragen zijn behouden. De zoekvergelijking zonder receptfilter kreeg vier vragen over andere recepten. Receptsecties vonden volledig bewijs in de top drie bij 19/23 vragen. Bij tokenchunks was dat 17/23. Op de vier nieuwe vragen was het 4/4 met secties en 3/4 met tokens. Voor de melk in de wentelteefjes leverden tokenchunks binnen de opgehaalde tien fragmenten geen volledig bewijs. Het resultaat zegt iets over deze vraagset en over de keuze van chunking bij gelijkblijvende embeddings.

**Lokale en live controle.** Beide methodes haalden lokaal en live 20/20 verwachte routes en 6/6 verwachte MCP-uitkomsten. Volledig bewijs in de top drie bleef 11/12 met tokens en 12/12 met secties. De verse Groq-antwoorden zijn met Codex naast de referenties gelegd. Bij secties kwamen de gevraagde kernfeiten bij alle twaalf vragen overeen. Bij tokenchunks bleef de ricottahoeveelheid buiten de top drie en het model meldde dat de gevonden informatie ontoereikend was. Op de watervraag gebruikten beide methodes de bronregel met 420 ml. Alle twaalf schermtests, zeven gesimuleerde Groq-protocoltests en zeven lokale integratietests slaagden. De vier echte Groq-schermcontroles gaven 4 porties, 735 ml water, 0,25 kg en drie verschillende veganistische receptsuggesties. De ruwe uitkomsten staan lokaal in `reports/mvp-afwerking-*.json`.

### Volledige Ragas-beoordeling met Ollama

We legden de 20 live agentantwoorden per methode vast met `openai/gpt-oss-20b` op Groq. De beoordelaars op Groq bereikten hun tokenlimiet. Daarom beoordeelden we de bewaarde antwoorden en bronfragmenten lokaal met Ragas 0.4.4 en `qwen3.5:4b-q4_K_M` via Ollama. Voor beide chunkmethodes gebruikten we dezelfde twaalf bronvragen, dezelfde referenties en dezelfde beoordelaar. De [meetprocedure](VOORTGANG.md#live-benchmark-met-groq-en-ragas) hervatte de laatste vraag en bewaarde alle eerdere scores.

| Ragas-metriek | Tokenchunks | Receptsecties |
| --- | ---: | ---: |
| Context Precision | 0,7222 (12/12) | 0,8055 (12/12) |
| Context Recall | 0,9167 (12/12) | 1,0000 (12/12) |
| Faithfulness | 0,8542 (12/12) | 0,8750 (12/12) |

Receptsecties scoren in deze run hoger op alle drie de metrieken. De verschillen horen bij deze twaalf bronvragen en deze lokale beoordelaar. De eerdere Groq-run gebruikte een ander beoordelaarsmodel en had gedeeltelijke dekking. De bron- en antwoordcontrole blijft belangrijk naast de modelscore. Bij de marmitakovraag komt **75 ml olijfolie** bijvoorbeeld rechtstreeks uit de ingrediëntenlijst. Het volledige lokale meetbestand is `reports/mvp-afwerking-ragas-ollama.json`.

## GenAI Disclosure

De opleiding vraagt in *GenAI Policy*, pp. 1–2, om het functionele gebruik en de schrijfondersteuning afzonderlijk te vermelden, echte prompts op te nemen en de controles en eigen keuzes toe te lichten. Deze verantwoording gaat over Flavor Chef. De teamleden dragen samen de verantwoordelijkheid voor de ingediende code, cijfers en uitleg.

**Code en data.** Ik heb Codex gebruikt bij de implementatie van de Streamlit-interface, de weergave van agentstate en de tests en demo voor werkpakket 4. Binnen het groepswerk heeft Codex ook voorstellen en code geleverd voor de eerste RAG-demo, dataverwerking, delen van de agent, evaluatiehulpen en foutanalyse. Bij deze afwerking hielp Codex met het dieetfilter, de eenheidsherkenning, het hervatten van Ragas en de nieuwe regressiegevallen. De concrete keuzes en bijdragen zijn per werkpakket beschreven in [de projectoverdracht](PROJECTKEUZES.md). Ieder teamlid licht bij de eindcontrole ook zijn eigen rechtstreeks geschreven en nagekeken onderdelen toe.

**Tekst.** Ik heb Codex gebruikt om de voortgangstekst en testresultaten te structureren, het projectrapport en de handleiding te herschrijven en de [oefenvragen](VERDEDIGING.md) op te stellen. De cijfers in de technische secties zijn uit uitgevoerde tests en bewaarde meetbestanden overgenomen. De voorbeeldmodus is als simulatie gemarkeerd.

**Representatieve prompts uit het project.**

1. “alles moet volgens de powerpoints zijn. Het is belangrijk simpele dingen te gebruiken want ik moet ze kunnen uitleggen.” Dit fragment stuurde het ontwerp naar de vrijgegeven lesstof en korte, verdedigbare stappen.
2. “Belangrijk, maak een markdown document met wat er gebeurd is en wat in totaal volgens de opdracht nog moet gebeuren. We gaan voor die 85 procent mvp zoda we alles goed kunnen uitleggen. Ook is het belangrijk een overzichtelijk rapport te maken. Dat moet duidelijk zijn en niet te ingewikkeld. Ook niet met heel veel tekst gwn duidelijk” Dit stuurde de scope en vorm van het rapport.
3. “voor de mvp, bekijk ons project nu. Is dat goed? hoeveel gaan we halen dan? Bekijk het grondig” Dit leidde tot een audit van de actuele versie en gerichte vragen buiten de vaste testset.
4. “doe alles nu” Dit verwees naar drie voorgestelde vervolgstappen uit die audit, namelijk Ragas afwerken, de gevonden regressies aanpakken en de verdediging voorbereiden.

**Kritische controle en scope.** We behouden de scope van de MVP en gebruiken PowerPoint 1 als lesbasis. De bestaande agent blijft deterministisch rekenen via MCP. De eerdere Ragas-beoordeling gaf het antwoord van 795 ml een hoge Faithfulness-score. De vergelijking met 420 ml in de ingrediëntenlijst maakte de fout zichtbaar. We controleerden ook dat de vaste testset 20 vragen behoudt en dat resultaten met verschillende beoordelaars hun dekking en herkomst tonen. Ik doe voor de verdediging de persoonlijke code-review en oefen de demo nog zelf. Tijdens die controle houdt ieder teamlid bij welke wijzigingen het zelfstandig kan uitleggen en verifiëren.
