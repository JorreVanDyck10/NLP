# Flavor Chef | Projectoverdracht en projectkeuzes

[Documentatiewegwijzer](README.md) · [Projectrapport en resultaten](RAPPORT.md)

Gebruik dit document om een werkpakket over te nemen of de keuzes voor het eindrapport terug te vinden. Begin met de stand van je werkpakket en volg de link naar de code, controlevragen of handleiding.

## Stand per werkpakket

Bijgewerkt op **27 november 2026**. `main` bevat de agent, MCP-server, 36 recepten en de lokale interface. De afwerking bouwt daarop voort met dieetselectie, uitgeschreven eenheden en een hervatbare beoordeling. De aparte Ollama-demo gebruikt vijf eigen voorbeeldrecepten.

| Werkpakket | Gedaan en gecontroleerd | Hier kun je verder |
| --- | --- | --- |
| **1. Recepten en zoeken** | De dataset telt 36 recepten. De zoekindex ondersteunt een filter op dieetlabels en de aanvullende zoekset telt elf vragen. Parent-child vond volledig bewijs in de top 3 bij 16/18 bestaande en 5/6 meerstapsvragen. | Receptsecties blijven de standaard vanwege de kortere context en lagere zoektijd; parent-child blijft experimenteel tot live antwoordgeneratie en Ragas zijn vergeleken. [Zoekcode](../recipe_search.py) · [Zoekvergelijking](RAPPORT.md#parent-child-chunking) |
| **2. Agent, Groq en MCP** | LangGraph controleert het routevoorstel. De agent stuurt ook bij uitgeschreven hoeveelheden `g` en `kg` naar de MCP-server. | Oefen de uitleg van routevoorstel, bronregel en MCP-aanroep. [Agentcode](../chef_agent.py) · [MCP-server](../scale_server.py) |
| **3. Evaluatie en foutanalyse** | De vaste set telt 20 vragen. De live agentrun haalde 20/20 routes per methode. Ragas scoorde alle twaalf bronvragen per strategie met dezelfde lokale Ollama-beoordelaar. | Licht tijdens de verdediging de dekking toe en toon een geval waar handmatige broncontrole nodig is. [Nulmeting](RAPPORT.md#evaluatie-met-36-recepten) · [Volledige nameting](RAPPORT.md#volledige-ragas-beoordeling-met-ollama) |
| **4. Lokale interface en demo** | De vier live controles tonen zoeken, herschalen, uitgeschreven massa-eenheden en een vraag naar recepten zonder zuivel. Broncontrole toont de waterregel voor de diagnose. | Persoon 4 oefent de demo en doet de eigen code-review. [Draaiboek](VERDEDIGING.md) · [Live controle](../scripts/test_ui_live.py) |

## Overnemen en bijhouden

**Mijn bijdrage is werkpakket 4, de lokale interface en demo.** Dit onderdeel is technisch afgerond met hulp van Codex. Mijn [deel van het rapport](RAPPORT.md#mijn-bijdrage-lokale-interface-en-demo) beschrijft de keuzes en controles. Mijn eigen code-review en demo-oefening blijven open.

Het rapport bevat mijn bijdrage in de ik-vorm en het gezamenlijke werk in de wij-vorm. De opdracht-pdf beschrijft de MVP en de rubric op pagina's 1–3. Het aparte document *GenAI Policy* bepaalt welke onderdelen in de [GenAI-verantwoording](RAPPORT.md#genai-disclosure) thuishoren.

1. Haal `main` op, lees de installatie voor jouw onderdeel en maak je taakbranch volgens de onderhoudsafspraken. [Startpunt](../README.md) · [Onderhoudsafspraken](../CONTRIBUTING.md)
2. Gebruik de controle uit je werkpakket om je wijziging te verifiëren. Gebruik bij het vergelijken dezelfde vragen en noteer het corpus en de instellingen. De gedeelde meetresultaten staan in het rapport. [Projectrapport](RAPPORT.md)
3. Werk dit document bij in dezelfde wijziging als de stand, een keuze of een volgende stap verandert. Noteer bij een nieuwe keuze wat we gebruiken en waarom, met een verwijzing naar de code, bron of les. Bewaar meetdetails bij de betrokken fase in het rapport en wijzig de checklist als een opleverpunt van status verandert. [MVP-checklist](MVP-CHECKLIST.md)

## 19 november 2026 | Eerste RAG-demo

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| PowerPoint 1 en de opdracht-pdf | De PowerPoint bepaalt de lesopbouw voor chunking, embeddings, RAG, tools en evaluatie. De pdf bepaalt de criteria voor de MVP. |
| Vijf eigen voorbeeldrecepten | Met een kleine set is tijdens de demo makkelijk te tonen welk fragment een antwoord ondersteunt. De chili dient als controlevraag met een bekende bereidingstijd. [Demorecepten](../data/demo_recipes.json) |
| Ollama met `qwen3-embedding:0.6b` en `qwen3.5:4b-q4_K_M` | Het embeddingmodel zet vraag en receptfragmenten om in vectoren. Het chatmodel formuleert een antwoord. Beide draaien voor deze demo op de eigen pc. [Demohandleiding](OLLAMA-DEMO.md) |
| LlamaIndex en drie receptsecties | De demo splitst elk recept in overzicht, ingrediënten en bereiding. LlamaIndex bewaart de vectorindex en geeft de drie best passende fragmenten terug. Zo kan de gebruiker zien waarop het antwoord steunt. [Democode](../flavor_chef.py) |

## 27 november 2026 | Agent en evaluatie op drie proefrecepten

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| Drie proefrecepten van Health Canada | De oorspronkelijke recepten maken hoeveelheden, bereidingstijden en vervangingen controleerbaar. De dataset bewaart bronlinks en gebruikt vaste velden voor porties en ingrediënten. [Receptendata](../data/recipes.json) |
| LlamaIndex, FastEmbed en Qdrant | LlamaIndex splitst recepten op tokenlengte of per sectie. FastEmbed gebruikt `paraphrase-multilingual-MiniLM-L12-v2` voor de Nederlandstalige vragen en recepten. Qdrant bewaart beide lokale indexen. Hetzelfde model en top 3 houden de vergelijking tussen de chunkmethodes gelijk. [Zoekcode](../recipe_search.py) |
| Python, vastgelegde afhankelijkheden en LangGraph | De requirements leggen de belangrijkste pakketversies vast om dezelfde omgeving opnieuw op te bouwen. LangGraph maakt de routes voor zoeken, rechtstreeks schalen, een recept zoeken en schalen, en gewone conversatie expliciet. De route en tussenstappen zijn daardoor apart te controleren. Lesbasis voor de agentroutes is PowerPoint 1, slide 69. [Afhankelijkheden](../requirements.txt) · [Agentcode](../chef_agent.py) |
| MCP via stdio en `Decimal` | De agent roept lokaal `scale_ingredients` aan. De tool berekent de hoeveelheden uit de opgegeven porties en behoudt de eenheden. `Decimal` houdt bijvoorbeeld `2,5 g` van vier naar zes porties controleerbaar als `3,75 g`. Lesbasis voor de tool is PowerPoint 1, slides 72–73. [Toolcode](../scale_server.py) |
| Groq met `openai/gpt-oss-20b` | Voor de live routekeuze en de formulering van antwoorden. Met streaming meten we de tijd tot de eerste zichtbare tekst. We gebruiken lage redeneerinspanning en maximaal 1024 uitvoertokens voor GPT-OSS. In de eerste live proef liep de oorspronkelijke limiet van 512 tokens vol voordat er zichtbare antwoordtekst kwam. [Agentcode](../chef_agent.py) · [Groq-documentatie](https://console.groq.com/docs/reasoning) |
| 18 referentievragen en een lokale benchmark | Dezelfde 11 zoekvragen, 6 schaalvragen en 1 begroeting draaien voor beide chunkmethodes. De benchmark bewaart route, bronfragmenten, tooluitkomst en antwoord. Dat maakt het mogelijk om de eerste foutstap te vinden. [Evaluatievragen](../data/evaluation.json) · [Benchmarkcode](../evaluate_chef.py) |
| Ragas 0.4.4 met `openai/gpt-oss-120b` als beoordelaar | Beide chunkmethodes krijgen dezelfde beoordelaar. Context Precision bekijkt de volgorde van relevante fragmenten. Context Recall controleert hoeveel van de referentie door de fragmenten wordt gedekt. Faithfulness controleert of de uitspraken in het antwoord door de fragmenten worden ondersteund. Bij elke metriek vermelden we hoeveel van de 11 zoekvragen een score kregen. Bij tijdelijke Groq-limieten wacht de benchmark tussen enkele nieuwe pogingen volgens `Retry-After`. [Afhankelijkheden](../requirements-eval.txt) · [Benchmarkcode](../evaluate_chef.py) · [Groq-limieten](https://console.groq.com/docs/rate-limits) |
| Codex | Ondersteunt implementatie, controles en documentatie. Het projectrapport vermeldt deze hulp per fase. Raoul gebruikt de repo, resultaten en lesbronnen om de keuzes zelf te kunnen uitleggen. [GenAI-vermelding](RAPPORT.md) |

## 27 november 2026 | Uitgebreide dataset en lokale interface

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| JSON met 36 agentrecepten | De 33 aanvullingen verbreden het aanbod over acht categorieën. De bronvermelding maakt de herkomst controleerbaar. De integratiecheck valideert de data als MCP-invoer en controleert het herschalen van alle 36 recepten. [Bronvermeldingen](../data/README.md#herkomst-van-de-agentrecepten) · [Integratiecheck](../scripts/test_integration.py) |
| Cosinusovereenkomst in Qdrant en zoekvergelijking | De zoeker rangschikt fragmenten op gelijkenis tussen de vectoren. We vergelijken drie en vijf fragmenten om te meten hoeveel extra bewijs en broncontext de agent krijgt. De score geeft de overeenkomst van vectoren weer. [Zoekcode](../recipe_search.py) · [Zoekvergelijking](RAPPORT.md#receptendataset-en-chunking) |
| Parent-child chunking als experiment | Op basis van PowerPoint 1, dia 33, indexeren we kleine onderdelen zoals een ingrediënt of bereidingsstap. Qdrant groepeert gevonden kinderen per sectie. De volledige sectie geeft bij meerstapsvragen vaak bruikbare extra context. Omdat de methode gemiddeld ongeveer 49% meer tekst teruggeeft en de antwoordkwaliteit nog live moet worden gecontroleerd, behouden we receptsecties als standaard. [Zoekcode](../recipe_search.py) · [Metingen en beperkingen](RAPPORT.md#parent-child-chunking) |
| Pydantic | Beschrijft en valideert de invoer en uitvoer van de MCP-tool, zodat gegevens zoals porties en eenheden een vaste vorm hebben. De integratiecheck controleert dat ongeldige portievragen geen rekentool uitvoeren. [Toolcode](../scale_server.py) |
| Streamlit | Toont het gesprek, de trace, bronfragmenten, de MCP-tool en beschikbare metingen vanuit Python. De interface gebruikt dezelfde agent als de CLI. Metingen verschijnen na afloop en iedere vraag wordt zelfstandig verwerkt. PowerPoint 1, slides 82–83, is de lesbasis voor het zichtbaar maken van tussenstappen. [Interface-uitleg](LOKALE-INTERFACE.md) |
| AppTest en `unittest` | Controleren interfacegedrag en de lokale keten herhaalbaar, met onder meer moduswissels, ontbrekende metingen, bronvragen en ongeldige invoer. De schermtests draaien in CI. De modelafhankelijke integratietests draaien lokaal. [Schermtests](../scripts/test_chef_ui.py) · [Integratiecheck](../scripts/test_integration.py) |
| Git en GitHub Actions | Versiebeheer bewaart de bijdragen per werkpakket. GitHub Actions controleert de repository, links, Python, JSON, whitespace en de schermtests. [Workflow](../.github/workflows/repository-check.yml) |
| 20 agentvragen op de uitgebreide dataset | We behouden 17 vragen uit de vorige run als vergelijking. Een nieuwe ingrediëntvraag, een gecombineerde zoek- en schaalvraag en een vraag over ontbrekende receptinformatie vergroten de dekking binnen de opdrachtgrens. Bij ontbrekende informatie controleren we de gekozen bron en lezen we het antwoord handmatig. [Evaluatievragen](../data/evaluation.json) · [Methode en resultaten](RAPPORT.md#evaluatie-met-36-recepten) |
| Qwen 3.8 27B als Ragas-beoordelaar | GPT-OSS 120B bereikte tijdens de eerste poging de dagelijkse tokenlimiet. Beide chunkmethodes zijn voor de uitgebreide evaluatie uitgevoerd met Qwen als dezelfde beoordelaar. GPT-OSS 20B bleef het antwoordmodel. [Model bij Groq](https://console.groq.com/docs/model/qwen/qwen3.8-27b) · [Uitgebreide evaluatie](RAPPORT.md#evaluatie-met-36-recepten) |

## 27 november 2026 | Oplevering lokale interface (persoon 4)

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| LangGraph `astream` met volledige state na iedere stap | De interface toont de voortgang en bronfragmenten zodra een graph-stap klaar is. De bestaande routes en reducers blijven het werk uitvoeren. De callback is optioneel; CLI en benchmark gebruiken hun bestaande uitvoerpad. [Agentcode](../chef_agent.py) |
| Exacte `tool_input` in de agentstate | De UI hoeft de invoer niet meer achteraf uit de receptendata af te leiden. Een tabel zet de ontvangen hoeveelheden vóór en na schalen naast elkaar; de ruwe gegevens blijven uitklapbaar. [Interface](../chef_ui.py) |
| Gemaskeerd sessieveld of `GROQ_API_KEY` | Een gebruiker kan de volledige demo starten met een sleutel in de eigen browsersessie. De sleutel komt niet in berichten, meetuitvoer of Git. Een omgevingssleutel blijft alleen in het serverproces beschikbaar. [Gebruik en opruimen](LOKALE-INTERFACE.md) |
| Afzonderlijke velden voor verwerkingstijd, tokens en TTFT | Verwerkingstijd omvat de agent en schermupdates. Tokens zijn de som van afgeronde modelaanroepen. TTFT hoort bij de gestreamde antwoordaanroep, dus niet bij een alleen door de tool geformuleerd eindantwoord. Ontbrekende metingen worden expliciet getoond. |
| Portievraag als gewone zoekdemo en watervraag als broncontrole | De gewone zoekdemo laat een gecontroleerd antwoord (4 porties) zien. De watervraag laat zien dat juiste fragmenten toch tot een onjuist antwoord kunnen leiden: 795 ml door het dubbel tellen van 420 en 375. De UI toont de referentie en bewaart het echte antwoord, zodat de fout verdedigbaar kan worden geanalyseerd. |
| AppTest met gesimuleerd Groq-protocol én echte live modelaanroepen | Gesimuleerde 401/429/503-responsen, time-out en ontbrekende usage maken de foutweergave herhaalbaar zonder een echte storing uit te lokken. Een afzonderlijke live controle bewijst dat de echte interface de providergegevens ontvangt. Beide soorten bewijs blijven in het rapport apart benoemd. [Protocoltests](../scripts/test_ui_groq.py) · [Live controle](../scripts/test_ui_live.py) |

## 27 november 2026 | Keuzes voor de MVP-oplevering

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| Groq `openai/gpt-oss-20b` met een LangGraph-routecontrole | Het model stelt een route voor. Bij herkenbare recepten en expliciete toolinvoer heeft de code voldoende informatie om een voorstel te corrigeren. De trace toont beide routes als ze verschillen. PowerPoint 1, dia’s 68, 71–72. [Agentcode](../chef_agent.py) |
| Eén plaats voor een vervangingsfragment in Qdrant | Bij een expliciete vervangingsvraag over één bekend recept controleren beide strategieën hun top 3. Zo kan de bronregel over bloemkool mee als die buiten de eerste drie valt. De overige plaatsen volgen gelijkenis. PowerPoint 1, dia’s 79 en 83. [Zoekcode](../recipe_search.py) |
| Rechtstreeks antwoord op een opgehaalde ingrediëntregel | Voor een expliciete totaalvraag met één herkenbaar ingrediënt leest de agent de hoeveelheid uit de bevestigde bronregel. Zo wordt een deelhoeveelheid uit de bereiding niet opnieuw opgeteld. Bij andere zoekvragen formuleert Groq het antwoord. PowerPoint 1, dia’s 40, 72 en 79. [Agentcode](../chef_agent.py) |
| `convert_units` in dezelfde FastMCP-server | De server valideert g en kg en rekent met `Decimal`. Dezelfde state bewaart de toolnaam, argumenten en uitkomst voor de trace en het scherm. PowerPoint 1, dia’s 67–68 en 72. [MCP-server](../scale_server.py) |
| Ragas 0.4.4 met `qwen/qwen3.8-27b` en handmatige controle | PR #7 en de MVP-meting gebruiken dezelfde twaalf beantwoordbare zoekvragen en dezelfde beoordelaar. Daarom kunnen we de dekking en de gemeten scores naast elkaar zetten. Een ontbrekende score blijft zichtbaar. Lees het antwoord zelf om reken- en bronfouten te herkennen. PowerPoint 1, dia’s 79 en 82–83. [Meetresultaten](RAPPORT.md#mvp-oplevering) |

## 27 november 2026 | Afwerking na de MVP-review

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| Dieettags als Qdrant-metadata op het eerste overzichtsfragment | Een vraag naar recepten zonder zuivel kiest voorbeelden met het bestaande veganistische label. De code filtert vóór de rangschikking en geeft maximaal één fragment per recept terug. De indextekst en de bronlabels blijven dezelfde. Voor één specifiek recept volgt de agent de gewone zoekroute. Lesbasis is PowerPoint 1, dia’s 37–45 over het ophalen van context. [Zoekcode](../recipe_search.py) · [Agentcode](../chef_agent.py) |
| Normalisatie van `gram` en `kilogram` en varianten | Eenduidige g ↔ kg-vragen belanden ook met uitgeschreven eenheden bij de bestaande MCP-tool. Het toolschema blijft `g` of `kg`. Lesbasis is PowerPoint 1, dia’s 67–72 over routekeuze en toolargumenten. [Agentcode](../chef_agent.py) · [Integratiecheck](../scripts/test_integration.py) |
| Vaste live agentuitvoer en afzonderlijke Ragas-beoordeling | We bewaren antwoorden en fragmenten vóór de beoordeling. `--score-report` bewaart de ingevulde metrieken per vraag en kan met dezelfde beoordelaar hervatten. Daarmee herhalen we bij quotumproblemen alleen het ontbrekende oordeel. Lesbasis is PowerPoint 1, dia’s 79 en 82–83. [Benchmarkcode](../evaluate_chef.py) · [Meetcommando’s](VOORTGANG.md#live-benchmark-met-groq-en-ragas) |
| Lokale Ollama-beoordelaar voor dezelfde twee live runs | Beide Groq-beoordelaars botsten op hun daglimiet. Ragas kan de bevroren Groq-agentuitvoer ook lokaal scoren met `qwen3.5:4b-q4_K_M`. Binnen die run gebruiken beide chunkmethodes dezelfde beoordelaar. Resultaten krijgen een apart bestand met de provider en het model. [Meetcommando’s](VOORTGANG.md#live-benchmark-met-groq-en-ragas) |

## 4 december 2026 | Eerste implementatie van Safety Rails

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| Afzonderlijke module `safety_rails.py` | Bundelt de eerste veiligheidscontroles buiten de agentlogica. Zo blijven de controles afzonderlijk testbaar en onderhoudbaar. |
| Inputvalidatie | Controleert op lege invoer, te lange vragen, een beperkte reeks promptinjectiepatronen en bepaalde vragen buiten het kookdomein. De patroonherkenning is voorlopig beperkt en herkent niet alle formuleringen. |
| Outputcontrole | Controleert op lege of te lange antwoorden en op enkele herkenbare patronen voor API-sleutels en privésleutels. Dit is geen volledige controle op gevoelige informatie. |
| Eerste allergeencontrole | Vergelijkt herkende allergieën in de vraag met een beperkte lijst ingrediënten in het antwoord. De herkenning is uitgebreid voor acht allergenengroepen en rechtstreeks getest met verschillende formuleringen. De controle blijft gebaseerd op tekstpatronen en biedt geen garantie dat een recept veilig is voor iemand met een allergie. |
| NeMo Guardrails 0.25.0 | De bibliotheek is aan de afhankelijkheden toegevoegd en geïnstalleerd. Ze is momenteel nog niet geïntegreerd in de uitvoeringsketen van de agent. De actieve controles zijn eigen Python-functies in `safety_rails.py`. |
| Integratie in `chef_agent.py` | De invoercontrole gebeurt vóór de agent wordt aangeroepen. Na de agentuitvoering volgen de output- en allergeencontroles. Geblokkeerde gevallen worden in de trace vermeld. |
| Verdere validatie | De eerste UI-tests brachten beperkingen aan het licht bij promptinjecties en allergeendetectie. Verdere tests en verbeteringen zijn nodig voordat de veiligheidscontroles als betrouwbaar kunnen worden beschouwd. |

De huidige implementatie is een eerste veiligheidslaag en geen volledige beveiligingsoplossing. Vooral de detectie van promptinjecties, allergenen en voedselveiligheidsrisico's vraagt verdere uitwerking. De installatie van NeMo Guardrails betekent op zichzelf niet dat de bibliotheek al actief controles uitvoert.

## 4 december 2026 | Evaluatievragen en antwoordtemperatuur

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| 27 agentvragen op de uitgebreide dataset | De oorspronkelijke 20 vragen blijven behouden; zeven zoekvragen uit de uitgebreide receptset voegen vaste bronbewijzen en antwoordfeiten toe. Zo zijn lokale retrieval en latere Groq-antwoorden op dezelfde gevallen te vergelijken. [Evaluatievragen](../data/evaluation.json) · [Methode en resultaten](RAPPORT.md#evaluatie-uitbreiding-en-temperatuurinstelling) |
| Zeven zoekvragen uit `retrieval_checks.json` in de agentbenchmark | Zo testen we ook nieuwe recepten via de volledige LangGraph-agent en niet alleen via de losse chunkvergelijking. De vaste referenties en bronbewijzen laten zien of een fout bij routering, retrieval of antwoord zit. [Evaluatievragen](../data/evaluation.json) · [Benchmark](../evaluate_chef.py) |
| Instelbare antwoordtemperatuur, standaard `0` | `--temperature` geldt alleen voor gegenereerde Groq-antwoorden. Routering en Ragas-beoordeling blijven op `0`, zodat een temperatuurvergelijking de antwoordgeneratie varieert. De lesbasis is het evaluatiewerkpakket; er is geen afzonderlijke lesdia voor deze API-instelling. De live vergelijking op dezelfde vragen staat nog open omdat hier geen Groq-sleutel beschikbaar was. [Agent](../chef_agent.py) · [Uitvoeren](VOORTGANG.md#live-benchmark-met-groq-en-ragas) |

## 10 december 2026 | Verbetering van Safety Rails en allergeenherkenning

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| Uitgebreide allergeencontrole in `safety_rails.py` | De bestaande controle voor acht bekende allergenengroepen blijft behouden. Daarnaast is een fallback toegevoegd voor onbekende allergenen die expliciet in de vraag worden genoemd. |
| Herkenning van onbekende allergenen | Wanneer geen bekend allergeen wordt herkend, probeert de fallback een specifiek allergeen uit formuleringen zoals 'ik ben allergisch voor aardbeien' te halen. Zo kan de controle ook ingrediënten herkennen die niet in de vaste lijst staan. |
| Controle op aanwezigheid in het antwoord | Wanneer het herkende onbekende allergeen ook in het receptantwoord voorkomt, wordt het antwoord geblokkeerd. Wanneer het ingrediënt niet voorkomt, blijft het antwoord toegestaan. |
| Functionele tests | De fallback is getest met enkele gevallen, als voorbeeld: pinda-allergie met pinda in het recept, aardbeienallergie met aardbeien in het recept en aardbeienallergie zonder aardbeien in het recept. Alle drie de tests gaven het verwachte resultaat. |
| Beperkingen | De fallback gebruikt tekstpatronen en eenvoudige tekstvergelijking. Synoniemen, alternatieve formuleringen, samengestelde ingrediënten en verborgen allergenen kunnen gemist worden. De controle garandeert geen allergeenvrij recept. |

De uitbreiding maakt de allergeencontrole flexibeler, maar blijft afhankelijk van expliciete formuleringen en de tekst die in het recept beschikbaar is. Ze vervangt geen controle van volledige ingrediëntenlijsten en productetiketten.

## 10 december 2026 | Stateful agentcontext en Streamlit-harness

| Wat gebruiken we? | Waarvoor en waarom? |
| --- | --- |
| Streamlit session state | Bewaart de ID van het laatst gevonden recept tijdens de actieve gebruikerssessie. Daardoor hoeft de gebruiker bij een vervolg vraag niet telkens de volledige receptnaam te herhalen. |
| `context_recipe_id` in `ChefState` | Breidt de LangGraph-state uit met de receptcontext. De ID wordt vanuit Streamlit via `run()` en `invoke_agent()` aan de agent doorgegeven. |
| Contextuele verwijzingsherkenning | De router herkent verwijzingen zoals 'dit', 'deze', 'dat', 'erin' en 'daarin'. Wanneer er geen nieuw recept expliciet wordt gevonden, kan de vorige recept-ID worden gebruikt. |
| Aangepaste routecontrole | Een vervolg vraag die aan een eerder recept gekoppeld is, wordt als receptzoekvraag verwerkt, ook wanneer Groq aanvankelijk de route `chat` kiest. Schaalvragen blijven via de bestaande schaalroute lopen. |
| Automatisch bijwerken van de context | Wanneer de agent een nieuw recept vindt, wordt de recept-ID bijgewerkt. Bij een vraag zonder nieuw gevonden recept blijft de vorige context behouden. |
| Context wissen | De knop om het gesprek te wissen verwijdert ook de opgeslagen receptcontext. Zo wordt een oud recept niet onbedoeld meegenomen naar een nieuw gesprek. |

De stateful functionaliteit zorgt ervoor dat de agent binnen één Streamlit-sessie beter rekening houdt met eerdere receptvragen. De implementatie bewaart momenteel alleen de actieve receptcontext en geen volledige conversatiegeschiedenis of persistente LangGraph-checkpoints. De herkenning van verwijzingen is gebaseerd op een beperkte verzameling tekstpatronen en moet nog met opeenvolgende gebruikersvragen worden gevalideerd.