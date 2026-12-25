# Juiste diagnoses van meerdere bestaande procedures behouden bij sequentieel testen

[English](README.md) · [Français](README.fr.md) · Nederlands · [Tiếng Việt](README.vi.md)

*Protecting multiple incumbent procedures in sequential testing under dependence uncertainty*

[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497)  
GEMTEX, ENSAIT, Université de Lille, France  
International Research Institute for Artificial Intelligence and Data Science (IAD), Dong A University, Da Nang, Vietnam

Manuscript © 2026 Kim Phuc Tran · [Bronvermelding](CITATION.cff) · [Onderzoeksmateriaal `76592d4`](https://github.com/kimphuctran/MIPST-KNOW/tree/76592d48f85d8db4aef7e0d556c365355505f3d5)

Een onderhoudsteam wil op verschillende locaties dezelfde diagnoseprocedure gebruiken. Hoeveel juiste diagnoses kunnen verloren gaan als druk en trillingen nooit samen zijn gemeten?

Het beslisprobleem heet Multi-Incumbent Protection in Sequential Testing (MIPST). KNOW is een verkorting van knowledge en verwijst naar wat bij de keuze van de strategie bekend is over de samenhang tussen testuitslagen. De software heet MIPST-KNOW.

[Interactief lab](https://kimphuctran.github.io/MIPST-KNOW/?lang=nl) · [Resultaten](https://kimphuctran.github.io/MIPST-KNOW/?lang=nl#results) · [Reproductiehandleiding](REPLICATION.md) · [Reproductiepakket](downloads/MIPST_COR_Replication.zip)

## Wat is bekend bij de keuze van de strategie?

Twee procedures stellen elk bij tien van de honderd pompen een verkeerde diagnose. Als de fouten samenvallen, blijft bij de overstap elke juiste diagnose behouden. Gaat het om verschillende pompen, dan gaan tien juiste diagnoses verloren. Uit de afzonderlijke foutpercentages valt dit verschil niet af te leiden.

Een onderhoudsdienst moet meerdere procedures vervangen door één strategie die op elk beslispad binnen het budget blijft. Zelfs als de verdeling van elk toegestaan testpaar bekend is, kan de overlap tussen de fouten onbekend blijven. Wat kost die ontbrekende kennis?

Voor elke bestaande procedure berekenen we het aandeel nieuwe fouten. We tellen de gevallen waarin die procedure het juiste antwoord gaf en de vervangende strategie een fout maakt, en delen die telling door het totale aantal gevallen. Het hoogste aandeel nieuwe fouten is het maximum van deze percentages. Voor het gezamenlijke aandeel nieuwe fouten tellen we een fout van de vervangende strategie één keer mee als minstens één bestaande procedure het juiste antwoord gaf. Het verlies inclusief kosten is de som van het classificatiefoutpercentage en de kosten van de ingewonnen informatie, uitgedrukt op dezelfde schaal.

Bij *m* bestaande procedures kan het minimaal haalbare maximale aandeel nieuwe fouten *m* keer zo groot zijn als de [strategie moet worden gekozen voordat de gezamenlijke verdeling bekend is](https://kimphuctran.github.io/MIPST-KNOW/?lang=nl#gap). Die grens wordt bereikt met drie klassen, exacte marginale kansen voor binaire tests en [disjuncte testverzamelingen](study/results/disjoint_rows.csv). Het deel van de tests dat binnen het budget past, kan daarbij naar nul gaan. In een [voorbeeld met twee aankopen](study/results/grouped_parity.csv) is de verhouding 7/6, ook al is elk toegestaan paar gemeten.

## Verken de experimenten

Op het [netwerk met 60 tests](https://kimphuctran.github.io/MIPST-KNOW/?lang=nl#scale) daalt het kleinst haalbare maximale aandeel nieuwe fouten van 8,73% naar 2,72% dankzij informatie over testparen. Voor het lineaire programma met zes voorwaarden en gepaarde gegevens daalt het aantal kolommen door [twee exacte reducties](study/results/price_blocks.csv) van 9.741 naar 4.685. De mediane totale rekentijd over vijf uitvoeringen daalt van 1,632 naar 0,355 seconde. In het geval met tien klassen vermindert de tweede reductie het aantal kolommen, maar stijgt het aantal coëfficiënten dat van nul verschilt.

Bij de [evaluatie](https://kimphuctran.github.io/MIPST-KNOW/?lang=nl#benchmark) stelt elk van drie referentieprocedures twee voorwaarden. Het aandeel nieuwe fouten mag hoogstens 5% bedragen en het verlies inclusief kosten mag niet toenemen. Elke strategie mag binnen één groep maximaal twee tests opvragen. De [twee planningsmethoden](study/results/paired_design.csv) gebruiken dezelfde zes voorwaarden. Over acht evaluatiesteekproeven bedraagt het gemiddelde van de maximale aandelen nieuwe fouten 8,07% bij robuuste planning en 9,54% bij planning met de empirische gezamenlijke verdeling. Aan alle zes voorwaarden is voldaan in respectievelijk drie en twee steekproeven. De gasbatches delen één strategie en de hydraulische rotaties hergebruiken waarnemingen.

Wie alleen het verlies inclusief kosten minimaliseert, komt gemiddeld uit op 20,34% voor het maximale aandeel nieuwe fouten. De robuuste strategie verliest in zeven steekproeven minder juiste diagnoses. Vijf van die verschillen blijven bestaan voor [alle oplossingen binnen 10⁻⁸ van hun planningsoptimum](study/TIES.md). De methode met ruwe meetgegevens heeft het laagste gemiddelde verlies inclusief kosten.

De [analyse van de overdraagbaarheid](study/results/coverage.csv) laat bij koelerinstelling 3 een omkering zien. Het hoogste aandeel nieuwe fouten bedraagt bij de gecombineerde strategie 19,39% van alle gevallen, tegenover 2,05% bij minimalisatie van het verlies. Een verandering in de klassenverhoudingen alleen verklaart deze omkering niet. Bij de [planningsgegevens van de gassensoren](study/results/gas_threshold.csv) stijgt de geschatte minimale tolerantie van 4,57% naar 5,76% als we zowel het verlies inclusief kosten als de juiste beslissingen beschermen. Voer `python reproduce.py --all` uit om beide analyses te herhalen.

Bij de [toegangsregels voor breigegevens](study/results/textile_check.csv) zijn de zes voorwaarden in juli haalbaar met exacte frequenties van testparen. Met simultane intervallen voor steekproefonzekerheid zijn de voorwaarden niet langer haalbaar. Bij een tolerantie van 5% geeft de strategie op basis van exacte paren in augustus een maximaal aandeel nieuwe fouten van 3,46%. Voor de deelverzameling van nieuwe partijen is dit 5,90%.

Het lab vergelijkt 12 strategieën. Het [reproductiepakket](downloads/MIPST_COR_Replication.zip) bevat de 28 tabellen van het onderzoek, waaronder de vergelijking van de twee planningsmethoden. Voor de website vult [een apart script](study/empirical_replay.py) de 11 oorspronkelijke strategieën aan met de [resultaten per referentieprocedure voor de strategie op basis van de empirische gezamenlijke verdeling](study/results/empirical_replay.csv).

Het lab werkt ook offline. Pak de bestanden van deze repository uit en open `index.html`. De browser leest de meegeleverde geaggregeerde gegevens en berekent de formules lokaal.

## Resultaten reproduceren

Voer de opdrachten uit in de hoofdmap van de repository met Python 3.12 en voor de browsercontroles met Node.js 24. Laat de asserties in Python ingeschakeld.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

De standaardcontroles werken offline met de meegeleverde resultaten. De [reproductiehandleiding](REPLICATION.md) koppelt de 28 CSV-bestanden aan de bijbehorende scripts.

| Opdracht | Berekeningen |
|---|---|
| `python reproduce.py --synthetic` | Herberekent de analytische voorbeelden, eindige spelen, vergelijkingen met lokale tabellen en de schaalbaarheidsanalyse. |
| `python reproduce.py --stress` | Controleer 24 kleine problemen met alle vier combinaties van de twee reducties. |
| `python reproduce.py --plots` | Maak beide figuren opnieuw vanuit de meegeleverde tabellen. |
| `python reproduce.py --all` | Bereken de tabellen van het onderzoek opnieuw, controleer de resultaten en maak de figuren. |
| `python build_web.py` | Vernieuw het lab met de huidige tabellen zonder de strategieën opnieuw te schatten. |

Een volledige uitvoering overschrijft eerder gegenereerde resultaten. Om bestaande UCI-archieven te hergebruiken, plaatst u de ongewijzigde bestanden onder de namen `gas.zip` en `hyd.zip` in `inputs/`. U kunt ook `--inputs /path/to/folder` opgeven naast `--all`. Ontbrekende archieven worden gedownload. Het [voorbereidingsscript](study/prepare.py) controleert beide SHA-256-controlesommen. De rekentijd verschilt per computer. Bij gelijke waarden kunnen optimalisatieprogramma’s verschillende strategieën kiezen.

## Methoden en diagnostiek

De [oplosser](study/pool.py) gebruikt de bladeren van een bestaande beslisboom als index voor lokale kansverdelingen. Als de tests op elk pad naar een blad samen in een zak van de boomdecompositie passen, kan die index vervallen bij de vergelijking van het verlies inclusief kosten. Voor de nieuwe fouten volstaat één bit dat aangeeft of de bestaande procedure gelijk had. De [implementatie](study/COMPACT.md) kiest daarvoor de kleinste representatie. Een dichte graaf kan nog steeds exponentieel veel geheugen vereisen.

- [Controles op kleine problemen](study/results/pool_checks.csv) vergelijken de lokale oplossing met een afzonderlijk lineair programma dat alle mogelijke uitkomsten voor de strategie meeneemt. De [schaalbaarheidsresultaten](study/results/pool_scale.csv) vermelden de boombreedte, dimensies, rekentijden en residuen na heroptimalisatie tegen de gevonden strategie.
- [Binaire voorbeelden](study/results/exact_binary.csv) onderscheiden grenzen die via een expliciete constructie zijn verkregen van analytische grenzen. Bij een positieve breedte van de intervallen voor de marginale kansen vallen die grenzen niet noodzakelijk samen.
- De [evaluatieresultaten](study/results/benchmark.csv) vermelden het hoogste aandeel nieuwe fouten (`H`), de drie afzonderlijke aandelen, het gezamenlijke aandeel nieuwe fouten, het foutpercentage, het verwachte aantal opgevraagde panelen en het verlies inclusief kosten (`J`). Een negatieve `gap` betekent dat de kandidaatstrategie een lager verlies heeft dan de beste bestaande procedure. Voor robuuste strategieën is `worst_fit` de optimale waarde over de verzameling mogelijke planningsverdelingen. Bij de gecombineerde doelstelling betekent een waarde van nul of lager dat aan alle eisen in het geschatte model kan worden voldaan.

De planningseisen gelden voor de gespecificeerde verzameling verdelingen. Ze geven geen garantie voor toekomstige gegevens. Zo bedraagt het hoogste aandeel nieuwe fouten van de gecombineerde strategie bij de gassensoren 3,45% in de planning en 5,92% op de apart gehouden batch 10.

## Gegevens

| Bron | Meetpanelen en evaluatie |
|---|---|
| [UCI Gas Sensor Array Drift](https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset) | 16 sensoren. We trainen de modellen op batches 1–6, schatten de planningsfrequenties op batch 7 en evalueren batches 8–10 afzonderlijk. |
| [UCI Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) | 14 sensorkanalen. We voorspellen interne pomplekkage. De koelerinstellingen 3, 20 en 100 worden afwisselend gebruikt voor training, planning en evaluatie. |
| [Digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) en [Wine](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html) uit scikit-learn | Respectievelijk 16 beelduitsneden en 13 chemische kenmerken. Een gestratificeerde verdeling wijst ongeveer 50%, 25% en 25% toe aan training, planning en evaluatie. |
| [Knitting-dataset](https://doi.org/10.17632/vs2vjzkw5h.1) · [TEX-KNOW](study/textile_data/README.md) | Vier panelen en 81 combinaties van uitkomsten. De planning gebruikt 3.868 waarnemingen uit juli. De 4.300 waarnemingen uit augustus omvatten 1.168 waarnemingen van nieuwe partijen. |

Zie de [benchmarkcode](study/benchmark.py) voor de precieze opdeling, de startwaarden voor de toevalsgenerator, de selectie van bestaande procedures en de definities van de referentiestrategieën. Deze repository bevat geaggregeerde resultaten. Voor de brongegevens blijven de oorspronkelijke gebruiksvoorwaarden gelden.

## Wetenschappelijke kennis ontdekken met HCLM

Ik wil wetenschappers helpen bepalen welke waarneming een werkhypothese kan weerleggen en wanneer er genoeg bewijs is om de werkwijze aan te passen. Met Human-Centered Learning Mechanics (HCLM) leggen mensen vast wat ze als vooruitgang beschouwen, wat ze willen beschermen en wanneer ze stoppen.

### Welke vragen blijven open na een voorspelling?

Een blackboxmodel kan uitkomsten rangschikken naar waarschijnlijkheid. De bijdrage van elk kenmerk kan die rangschikking helpen verklaren. Daarmee weten we nog niet of een extra meting de kosten waard is, welke eerdere beslissingen door de wijziging zouden veranderen of wie de wijziging mag goedkeuren.

### Hoe ik een wijzigingsvoorstel toets

Leg vóór de analyse vast welke verklaringen met elkaar concurreren, welke tests uitvoerbaar zijn en welk risico aanvaardbaar is. Vergelijk doorgaan met de volgende test met nu stoppen. Noteer welk bewijs de beslissing zou doen kantelen. Laat een beoordelaar vervolgens de wijziging goedkeuren, uitstellen of afwijzen. Ook als het voorspelmodel moeilijk te doorgronden is, kan de beslisregel controleerbaar zijn.

### Wat dit lab laat zien

Dit lab onderzoekt het planningsvraagstuk achter het onderzoeksprogramma. Een strategie kiest tests binnen een strikt budget en houdt daarbij rekening met de juiste beslissingen van meerdere bestaande procedures. In de hydraulische gegevens kan de strategie aan alle planningseisen voldoen en toch meer juiste beslissingen verliezen zodra de koeler anders wordt ingesteld. Dat pleit voor een onafhankelijke toets vóór invoering.

### Waar ik de aanpak verder wil toetsen

De grootste mogelijkheden zie ik waar verschillende tests om schaarse tijd of schaars materiaal concurreren. Bij voorspellend onderhoud kan een druk- of trillingsmeting helpen om pomplekkage te onderscheiden van een verandering in de bedrijfsomstandigheden. Bij milieumonitoring kan een gericht gekozen referentiemonster uitwijzen of een sensor afdrijft of de waterkwaliteit werkelijk verandert. Voor beide toepassingen zijn prospectieve proeven en metingen van de werkelijke kosten nodig.

[Artikel over HCLM](https://arxiv.org/abs/2605.22940) · [Interpreteerbare modellen en black boxes](https://arxiv.org/abs/1811.10154) · [Onderzoeksprogramma](https://sites.google.com/view/kim-phuc-tran)
