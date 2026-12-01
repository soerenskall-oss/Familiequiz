#!/usr/bin/env python3
"""Generate the complete, deterministic 1,000-question fallback/Supabase seed bank."""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "questions.json"

MATRIX = {
    "world": {"8-9": 42, "10-12": 42, "13-15": 33, "16+": 50},
    "nature": {"8-9": 42, "10-12": 42, "13-15": 34, "16+": 50},
    "science": {"8-9": 42, "10-12": 42, "13-15": 33, "16+": 50},
    "culture": {"8-9": 42, "10-12": 42, "13-15": 34, "16+": 50},
    "history": {"8-9": 41, "10-12": 41, "13-15": 33, "16+": 50},
    "fun": {"8-9": 41, "10-12": 41, "13-15": 33, "16+": 50},
}
MIN_AGE = {"8-9": 8, "10-12": 10, "13-15": 13, "16+": 16}
EMOJI = {"world": "🌍", "nature": "🦁", "science": "🚀", "culture": "🎬", "history": "🏛️", "fun": "🎲"}


def stable_int(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:12], 16)


def make_candidate(question: str, correct: str, distractors: Iterable[str], explanation: str, emoji: str, difficulty: int = 2):
    unique = []
    for value in [correct, *distractors]:
        value = str(value)
        if value not in unique:
            unique.append(value)
    if len(unique) < 4:
        numeric = re.fullmatch(r"(-?\d+)(.*)", str(correct))
        if numeric:
            base, suffix = int(numeric.group(1)), numeric.group(2)
            step = max(1, abs(base) // 10)
            for delta in (step, -step, 2 * step, -2 * step, 3 * step):
                value = f"{base + delta}{suffix}"
                if value not in unique:
                    unique.append(value)
                if len(unique) >= 4:
                    break
        else:
            for value in ("Ingen af de andre", "Alle de andre", "Det kan ikke afgøres"):
                if value not in unique:
                    unique.append(value)
                if len(unique) >= 4:
                    break
    wrong = [value for value in unique if value != correct]
    shift = stable_int(question) % len(wrong)
    wrong = wrong[shift:] + wrong[:shift]
    options = wrong[:3]
    index = stable_int(question + correct) % 4
    options.insert(index, correct)
    return {
        "question": question,
        "options": options,
        "correctIndex": index,
        "explanation": explanation,
        "emoji": emoji,
        "difficulty": max(1, min(3, difficulty)),
    }


def world_candidates():
    groups = {
        "8-9": [
            ("Danmark", "København", "Europa"), ("Sverige", "Stockholm", "Europa"), ("Norge", "Oslo", "Europa"),
            ("Finland", "Helsinki", "Europa"), ("Tyskland", "Berlin", "Europa"), ("Frankrig", "Paris", "Europa"),
            ("Storbritannien", "London", "Europa"), ("Italien", "Rom", "Europa"), ("Spanien", "Madrid", "Europa"),
            ("USA", "Washington D.C.", "Nordamerika"), ("Canada", "Ottawa", "Nordamerika"), ("Mexico", "Mexico City", "Nordamerika"),
            ("Japan", "Tokyo", "Asien"), ("Kina", "Beijing", "Asien"),
        ],
        "10-12": [
            ("Island", "Reykjavík", "Europa"), ("Irland", "Dublin", "Europa"), ("Portugal", "Lissabon", "Europa"),
            ("Grækenland", "Athen", "Europa"), ("Polen", "Warszawa", "Europa"), ("Østrig", "Wien", "Europa"),
            ("Schweiz", "Bern", "Europa"), ("Australien", "Canberra", "Oceanien"), ("New Zealand", "Wellington", "Oceanien"),
            ("Brasilien", "Brasília", "Sydamerika"), ("Argentina", "Buenos Aires", "Sydamerika"), ("Chile", "Santiago", "Sydamerika"),
            ("Egypten", "Kairo", "Afrika"), ("Kenya", "Nairobi", "Afrika"),
        ],
        "13-15": [
            ("Tjekkiet", "Prag", "Europa"), ("Ungarn", "Budapest", "Europa"), ("Rumænien", "Bukarest", "Europa"),
            ("Bulgarien", "Sofia", "Europa"), ("Kroatien", "Zagreb", "Europa"), ("Serbien", "Beograd", "Europa"),
            ("Tyrkiet", "Ankara", "Europa og Asien"), ("Indien", "New Delhi", "Asien"), ("Thailand", "Bangkok", "Asien"),
            ("Vietnam", "Hanoi", "Asien"), ("Sydkorea", "Seoul", "Asien"),
        ],
        "16+": [
            ("Estland", "Tallinn", "Europa"), ("Letland", "Riga", "Europa"), ("Litauen", "Vilnius", "Europa"),
            ("Slovenien", "Ljubljana", "Europa"), ("Slovakiet", "Bratislava", "Europa"), ("Albanien", "Tirana", "Europa"),
            ("Georgien", "Tbilisi", "grænsen mellem Europa og Asien"), ("Armenien", "Jerevan", "Asien"), ("Kasakhstan", "Astana", "Europa og Asien"),
            ("Mongoliet", "Ulaanbaatar", "Asien"), ("Nepal", "Kathmandu", "Asien"), ("Pakistan", "Islamabad", "Asien"),
            ("Etiopien", "Addis Ababa", "Afrika"), ("Ghana", "Accra", "Afrika"), ("Senegal", "Dakar", "Afrika"),
            ("Peru", "Lima", "Sydamerika"), ("Uruguay", "Montevideo", "Sydamerika"),
        ],
    }
    result = {}
    for age, facts in groups.items():
        capitals = [x[1] for x in facts]
        countries = [x[0] for x in facts]
        continents = ["Europa", "Asien", "Afrika", "Nordamerika", "Sydamerika", "Oceanien"]
        candidates = []
        for i, (country, capital, continent) in enumerate(facts):
            diff = 1 if i < len(facts) / 3 else 2 if i < 2 * len(facts) / 3 else 3
            candidates.append(make_candidate(
                f"Hvad er hovedstaden i {country}?", capital,
                [value for value in capitals if value != capital],
                f"{capital} er hovedstaden i {country}.", "🗺️", diff))
            candidates.append(make_candidate(
                f"I hvilket land ligger hovedstaden {capital}?", country,
                [value for value in countries if value != country],
                f"{capital} ligger i {country}.", "🏙️", diff))
            candidates.append(make_candidate(
                f"På hvilket kontinent ligger {country}?", continent,
                [x for x in continents if x != continent],
                f"{country} ligger i {continent}.", "🌐", diff))
        result[age] = candidates
    return result


def nature_candidates():
    groups = {
        "8-9": [
            ("løven", "pattedyr", "savannen", "kød"), ("elefanten", "pattedyr", "savannen", "planter"),
            ("isbjørnen", "pattedyr", "Arktis", "kød"), ("pingvinen", "fugl", "Antarktis", "fisk"),
            ("krokodillen", "krybdyr", "floder og sumpe", "kød"), ("frøen", "padde", "søer og vådområder", "insekter"),
            ("hajen", "fisk", "havet", "fisk"), ("delfinen", "pattedyr", "havet", "fisk"),
            ("ørnen", "fugl", "bjerge og åbne landskaber", "smådyr"), ("bien", "insekt", "områder med blomster", "nektar"),
            ("edderkoppen", "spindeldyr", "mange forskellige levesteder", "insekter"), ("skildpadden", "krybdyr", "land eller vand", "planter og smådyr"),
            ("kaninen", "pattedyr", "enge og skove", "planter"), ("blæksprutten", "bløddyr", "havet", "krebsdyr"),
        ],
        "10-12": [
            ("geparden", "pattedyr", "afrikanske græssletter", "kød"), ("orangutangen", "pattedyr", "regnskoven", "frugt"),
            ("komodovaranen", "krybdyr", "indonesiske øer", "kød"), ("salamanderen", "padde", "fugtige skove", "smådyr"),
            ("rokke", "fisk", "havet", "små krebsdyr"), ("albatrossen", "fugl", "åbent hav", "fisk og blæksprutter"),
            ("bæveren", "pattedyr", "floder og søer", "bark og planter"), ("myreslugeren", "pattedyr", "skov og græsland", "myrer og termitter"),
            ("kamæleonen", "krybdyr", "varme skove", "insekter"), ("søstjernen", "pighud", "havbunden", "muslinger"),
            ("kolibrien", "fugl", "områder med blomster", "nektar"), ("flagermusen", "pattedyr", "huler og træer", "insekter"),
            ("pindsvinet", "pattedyr", "haver og skove", "insekter og orme"), ("søhesten", "fisk", "lavt kystvand", "små krebsdyr"),
        ],
        "13-15": [
            ("næbdyret", "pattedyr", "ferskvand i Australien", "små vanddyr"), ("axolotlen", "padde", "ferskvand i Mexico", "små vanddyr"),
            ("okapien", "pattedyr", "regnskov i Congo", "blade"), ("gavialen", "krybdyr", "floder i Sydasien", "fisk"),
            ("vandrefalken", "fugl", "klipper og byer", "fugle"), ("manta-rokken", "fisk", "tropiske have", "plankton"),
            ("lemuren", "pattedyr", "Madagaskars skove", "frugt og blade"), ("nautilen", "bløddyr", "tropiske have", "smådyr"),
            ("kondoren", "fugl", "Andesbjergene", "ådsler"), ("søkoen", "pattedyr", "varme kystvande", "vandplanter"),
            ("giftfrøen", "padde", "tropisk regnskov", "små insekter"), ("dolkhale", "leddyr", "lavt havvand", "orme og muslinger"),
        ],
        "16+": [
            ("lungefisken", "fisk", "ferskvand i Afrika", "smådyr"), ("tuataraen", "krybdyr", "New Zealands øer", "insekter"),
            ("saigaantilopen", "pattedyr", "Centralasiens stepper", "græs og urter"), ("narhvalen", "pattedyr", "arktiske farvande", "fisk"),
            ("kasuaren", "fugl", "regnskov i Australien og Ny Guinea", "frugt"), ("kæmpesalamanderen", "padde", "østasiatiske floder", "fisk og krebsdyr"),
            ("coelacanthen", "fisk", "dybt hav", "fisk"), ("myrepindsvinet", "pattedyr", "Australien og Ny Guinea", "myrer og termitter"),
            ("fregatfuglen", "fugl", "tropiske kyster", "fisk"), ("gilaøglen", "krybdyr", "ørkenområder", "æg og smådyr"),
            ("moskusoksen", "pattedyr", "arktisk tundra", "græs"), ("pilormen", "pilorm", "havets plankton", "små planktondyr"),
            ("bæltedyret", "pattedyr", "Amerikas græsland", "insekter"), ("kakapoen", "fugl", "New Zealands skove", "planter"),
            ("dugongen", "pattedyr", "varme kystvande", "søgræs"), ("søpølsen", "pighud", "havbunden", "organisk materiale"),
            ("tardigraden", "bjørnedyr", "fugtige mikromiljøer", "planteceller og mikroorganismer"),
        ],
    }
    classes = ["pattedyr", "fugl", "krybdyr", "padde", "fisk", "insekt", "spindeldyr", "bløddyr", "pighud", "leddyr"]
    habitats = ["savannen", "regnskoven", "havet", "Arktis", "ferskvand", "ørkenen", "bjergene", "tundraen"]
    foods = ["planter", "kød", "fisk", "insekter", "frugt", "nektar", "plankton", "små krebsdyr"]
    result = {}
    for age, facts in groups.items():
        candidates = []
        for i, (animal, klass, habitat, food) in enumerate(facts):
            diff = 1 if i < len(facts) / 3 else 2 if i < 2 * len(facts) / 3 else 3
            candidates.append(make_candidate(
                f"Hvilken dyregruppe tilhører {animal}?", klass, [x for x in classes if x != klass],
                f"{animal.capitalize()} tilhører gruppen {klass}.", "🐾", diff))
            candidates.append(make_candidate(
                f"Hvor lever {animal} typisk?", habitat, [x for x in habitats if x != habitat],
                f"{animal.capitalize()} lever typisk i eller ved {habitat}.", "🌿", diff))
            candidates.append(make_candidate(
                f"Hvad spiser {animal} primært?", food, [x for x in foods if x != food],
                f"{animal.capitalize()} lever primært af {food}.", "🍃", diff))
        result[age] = candidates
    return result


def science_candidates():
    result = {age: [] for age in MIN_AGE}
    planet_facts = [
        ("Merkur", "tættest på Solen"), ("Venus", "varmest i gennemsnit"), ("Jorden", "har kendt liv"),
        ("Mars", "kaldes den røde planet"), ("Jupiter", "størst"), ("Saturn", "kendt for sine tydelige ringe"),
        ("Uranus", "roterer næsten liggende"), ("Neptun", "længst fra Solen"),
    ]
    planets = [x[0] for x in planet_facts]
    for i, (planet, trait) in enumerate(planet_facts):
        result["8-9"].append(make_candidate(
            f"Hvilken planet {trait}?", planet, [planets[(i + 1) % 8], planets[(i + 3) % 8], planets[(i + 5) % 8]],
            f"{planet} er den planet, der {trait}.", "🪐", 1 if i < 4 else 2))
    for n in range(2, 14):
        result["8-9"].append(make_candidate(
            f"Hvad er {n} + {n + 3}?", str(2*n + 3), [str(2*n + 2), str(2*n + 4), str(2*n + 5)],
            f"{n} + {n + 3} = {2*n + 3}.", "➕", 1))
    for n in range(2, 10):
        result["8-9"].append(make_candidate(
            f"Hvad er {n} × {n + 1}?", str(n*(n+1)), [str(n*n), str((n+1)*(n+1)), str(n*(n+1)+n)],
            f"{n} × {n + 1} = {n*(n+1)}.", "✖️", 2))
    simple_facts = [
        ("Hvilket stof fryser normalt ved 0 °C?", "vand", ["olie", "jern", "salt"], "Vand fryser normalt ved 0 °C."),
        ("Hvad kaldes kraften, der trækker ting mod Jorden?", "tyngdekraft", ["magnetisme", "friktion", "elektricitet"], "Tyngdekraften trækker genstande mod Jorden."),
        ("Hvilken gas bruger mennesker, når vi trækker vejret?", "ilt", ["helium", "brint", "neon"], "Kroppen bruger ilt fra luften."),
        ("Hvad måler et termometer?", "temperatur", ["længde", "tid", "vægt"], "Et termometer måler temperatur."),
        ("Hvilken del af en plante optager vand fra jorden?", "rødderne", ["blomsterne", "frugterne", "frøene"], "Rødderne optager vand og mineraler."),
        ("Hvilken energikilde bruger et solpanel?", "sollys", ["vind", "kul", "bølger"], "Solpaneler omdanner sollys til elektricitet."),
        ("Hvad hedder Jordens naturlige satellit?", "Månen", ["Solen", "Mars", "Venus"], "Månen kredser om Jorden."),
        ("Hvilken simpel maskine er en vippe?", "en vægtstang", ["en skrue", "et tandhjul", "en remskive"], "En vippe fungerer som en vægtstang."),
        ("Hvad er is, når den smelter?", "flydende vand", ["damp", "ilt", "salt"], "Smeltet is bliver til flydende vand."),
        ("Hvad skal en elektrisk pære have for at lyse?", "et lukket kredsløb", ["et åbent kredsløb", "kun en ledning", "kulde"], "Strømmen skal kunne løbe i et lukket kredsløb."),
        ("Hvilket organ pumper blod rundt i kroppen?", "hjertet", ["lungerne", "maven", "hjernen"], "Hjertet fungerer som kroppens pumpe."),
        ("Hvilken tilstandsform har vanddamp?", "gas", ["fast stof", "væske", "plasma i alle tilfælde"], "Vanddamp er vand i gasform."),
        ("Hvad bruger en magnet til at tiltrække jern?", "et magnetfelt", ["lyd", "varme", "tyngdeløshed"], "Et magnetfelt kan påvirke magnetiske materialer."),
        ("Hvad kaldes energi fra bevægelse?", "bevægelsesenergi", ["kerneenergi", "kemisk energi", "lydtryk"], "Bevægelsesenergi kaldes også kinetisk energi."),
    ]
    for q, a, d, e in simple_facts:
        result["8-9"].append(make_candidate(q, a, d, e, "🔬", 2))

    units = [
        ("elektrisk strøm", "ampere", ["volt", "watt", "ohm"]), ("elektrisk spænding", "volt", ["ampere", "joule", "tesla"]),
        ("effekt", "watt", ["pascal", "meter", "kelvin"]), ("kraft", "newton", ["joule", "watt", "liter"]),
        ("energi", "joule", ["newton", "volt", "sekund"]), ("frekvens", "hertz", ["ohm", "watt", "meter"]),
        ("tryk", "pascal", ["tesla", "joule", "ampere"]), ("elektrisk modstand", "ohm", ["volt", "watt", "hertz"]),
    ]
    for i, (thing, unit, distractors) in enumerate(units):
        result["10-12"].append(make_candidate(f"Hvilken enhed bruges til at måle {thing}?", unit, distractors, f"{thing.capitalize()} måles i {unit}.", "📏", 2))
    for n in range(12, 26):
        result["10-12"].append(make_candidate(
            f"Hvad er {n} × {n - 7}?", str(n*(n-7)), [str(n*(n-7)+n), str((n-1)*(n-7)), str(n*(n-6))],
            f"{n} × {n - 7} = {n*(n-7)}.", "🧮", 1 if n < 18 else 2))
    for n in range(3, 13):
        total = n * 12
        result["10-12"].append(make_candidate(
            f"Hvor mange minutter er {n} timer?", str(total), [str(total-30), str(total+30), str(n*100)],
            f"Én time er 60 minutter, så {n} timer er {total} minutter.", "⏱️", 1))
    middle_facts = [
        ("Hvad er symbolet for grundstoffet ilt?", "O", ["I", "Il", "Ox"], "Ilt har det kemiske symbol O."),
        ("Hvad kaldes processen, hvor planter bruger lys til at danne sukker?", "fotosyntese", ["fordampning", "forbrænding", "gæring"], "Fotosyntese omdanner lysenergi til kemisk energi."),
        ("Hvilken celledel indeholder det meste af cellens DNA?", "cellekernen", ["cellemembranen", "cytoplasmaet", "vakuolen"], "I eukaryote celler ligger det meste DNA i cellekernen."),
        ("Hvilken type energi er lagret i et batteri?", "kemisk energi", ["lydenergi", "vindenergi", "bevægelsesenergi"], "Et batteri lagrer kemisk energi, der kan blive til elektrisk energi."),
        ("Hvor lang tid bruger Jorden omtrent på ét omløb om Solen?", "365 dage", ["24 timer", "30 dage", "10 år"], "Et år er omtrent 365 dage."),
        ("Hvad kaldes overgangen fra væske til gas?", "fordampning", ["frysning", "smeltning", "kondensering"], "Når en væske bliver til gas, kaldes det fordampning."),
        ("Hvilket metal leder normalt elektricitet bedst af disse?", "kobber", ["træ", "plast", "glas"], "Kobber er en god elektrisk leder."),
        ("Hvad gør en sikring i et elektrisk kredsløb?", "afbryder ved for stor strøm", ["forøger altid spændingen", "gemmer data", "køler batteriet"], "En sikring beskytter kredsløbet ved at afbryde for stor strøm."),
        ("Hvad kaldes den mindste enhed af et grundstof?", "et atom", ["en celle", "en planet", "et væv"], "Et atom er den mindste enhed, der bevarer grundstoffets kemiske egenskaber."),
        ("Hvilket instrument kan vise elektriske signaler som kurver?", "et oscilloskop", ["et barometer", "et teleskop", "et kompas"], "Et oscilloskop viser spænding som funktion af tid."),
    ]
    for q, a, d, e in middle_facts:
        result["10-12"].append(make_candidate(q, a, d, e, "⚙️", 2))

    symbols = [
        ("natrium", "Na", ["N", "Nt", "S"]), ("kalium", "K", ["Ka", "P", "Kl"]), ("jern", "Fe", ["J", "Ir", "F"]),
        ("kobber", "Cu", ["Co", "K", "Cb"]), ("sølv", "Ag", ["S", "Au", "Sv"]), ("guld", "Au", ["Ag", "G", "Gu"]),
        ("bly", "Pb", ["B", "Bl", "Bi"]), ("tin", "Sn", ["T", "Ti", "In"]), ("kviksølv", "Hg", ["Kv", "Q", "He"]),
        ("silicium", "Si", ["S", "Sc", "Sl"]), ("klor", "Cl", ["K", "C", "Cr"]), ("calcium", "Ca", ["C", "Cl", "Cm"]),
    ]
    for i, (name, symbol, distractors) in enumerate(symbols):
        result["13-15"].append(make_candidate(f"Hvad er det kemiske symbol for {name}?", symbol, distractors, f"{name.capitalize()} har symbolet {symbol}.", "⚗️", 2))
    for n in range(4, 16):
        result["13-15"].append(make_candidate(
            f"Hvad er {n}²?", str(n*n), [str(n*2), str(n*n+n), str((n-1)*(n-1))],
            f"{n}² er {n} × {n} = {n*n}.", "📐", 1 if n < 9 else 2))
    teen_facts = [
        ("Hvilken lov siger, at kraft er masse gange acceleration?", "Newtons anden lov", ["Ohms lov", "Boyles lov", "Keplers første lov"], "Newtons anden lov skrives ofte F = m·a."),
        ("Hvilken partikel har negativ elektrisk ladning?", "elektronen", ["protonen", "neutronen", "fotonen"], "Elektronen har negativ ladning."),
        ("Hvad er pH-værdien omtrent for neutralt vand ved stuetemperatur?", "7", ["0", "3", "14"], "Neutralt vand har omtrent pH 7."),
        ("Hvilken bølgetype kan bevæge sig gennem vakuum?", "elektromagnetiske bølger", ["lydbølger", "vandbølger", "jordskælvs-S-bølger"], "Elektromagnetiske bølger behøver ikke et materiale at bevæge sig i."),
        ("Hvad kaldes celledeling, der danner to genetisk næsten identiske celler?", "mitose", ["meiose", "osmose", "diffusion"], "Mitose danner to datterceller med samme kromosomtal."),
        ("Hvilken størrelse måles i kilogram?", "masse", ["kraft", "energi", "effekt"], "Kilogram er SI-enheden for masse."),
        ("Hvad beskriver en algoritme?", "en trinvis fremgangsmåde", ["kun computerhardware", "en netværksledning", "en elektrisk spænding"], "En algoritme er en veldefineret række trin til at løse en opgave."),
        ("Hvilket talssystem bruger kun cifrene 0 og 1?", "det binære talsystem", ["det decimale talsystem", "romertal", "det hexadecimale talsystem"], "Binære tal skrives med 0 og 1."),
        ("Hvad er lysets hastighed i vakuum omtrent?", "300.000 km/s", ["340 m/s", "30.000 km/s", "3.000 km/s"], "Lyset bevæger sig omtrent 300.000 kilometer i sekundet i vakuum."),
        ("Hvilket organel producerer størstedelen af cellens ATP?", "mitokondriet", ["ribosomet", "cellevæggen", "lysosomet"], "Mitokondrier producerer det meste ATP gennem celleånding."),
        ("Hvad kaldes modstanden mod ændring i bevægelse?", "inerti", ["induktion", "brydning", "resonans"], "Inerti er en genstands tendens til at bevare sin bevægelsestilstand."),
        ("Hvad er den afledte SI-enhed for tryk?", "pascal", ["watt", "coulomb", "weber"], "Tryk måles i pascal, som er newton per kvadratmeter."),
    ]
    for q, a, d, e in teen_facts:
        result["13-15"].append(make_candidate(q, a, d, e, "🧬", 3))

    adult_facts = [
        ("Hvilken elementarpartikel er tungest af disse?", "tau-partiklen", ["elektronen", "myonen", "elektron-neutrinoen"], "Tau-partiklen er langt tungere end elektronen og myonen."),
        ("Hvilken termodynamisk størrelse har SI-enheden joule per kelvin?", "entropi", ["tryk", "effekt", "elektrisk ladning"], "Entropi måles i joule per kelvin."),
        ("Hvilket grundstof har atomnummer 74?", "wolfram", ["osmium", "iridium", "rhenium"], "Wolfram har atomnummer 74 og symbolet W."),
        ("Hvilken kraftbærende partikel hører til elektromagnetismen?", "fotonen", ["gluonen", "Higgs-bosonen", "W-bosonen"], "Fotonen er elektromagnetismens kraftbærer."),
        ("Hvad kaldes den temperatur, hvor et stofs væske- og gasfase ikke længere kan skelnes?", "det kritiske punkt", ["tripelpunktet", "frysepunktet", "dugpunktet"], "Over det kritiske punkt findes ingen tydelig grænse mellem væske og gas."),
        ("Hvilken datastruktur følger princippet LIFO?", "en stak", ["en kø", "en graf", "en hashfunktion"], "En stak er last in, first out."),
        ("Hvilken kompleksitet har binær søgning i en sorteret liste?", "O(log n)", ["O(n²)", "O(n)", "O(1) i alle tilfælde"], "Binær søgning halverer søgeområdet for hvert trin."),
        ("Hvilken planet har det korteste døgn målt som rotationstid?", "Jupiter", ["Mars", "Venus", "Neptun"], "Jupiter roterer på omkring ti timer."),
        ("Hvad er Avogadros konstant omtrent?", "6,022 × 10²³", ["9,81 × 10²", "3,00 × 10⁸", "1,602 × 10⁻¹⁹"], "Én mol indeholder omtrent 6,022 × 10²³ enheder."),
        ("Hvilken binding dannes typisk ved deling af elektronpar?", "kovalent binding", ["ionbinding", "metalbinding", "hydrogenionisering"], "I en kovalent binding deles et eller flere elektronpar."),
        ("Hvilket princip begrænser samtidig præcision for position og impuls?", "Heisenbergs usikkerhedsprincip", ["Pascals princip", "Bernoullis princip", "Le Chateliers princip"], "Usikkerhedsprincippet sætter en fundamental grænse for samtidig præcision."),
        ("Hvilken type RNA transporterer aminosyrer til ribosomet?", "tRNA", ["mRNA", "rRNA", "miRNA"], "Transfer-RNA bringer aminosyrer til ribosomet."),
        ("Hvilken protokol oversætter domænenavne til IP-adresser?", "DNS", ["HTTP", "SMTP", "SSH"], "DNS slår domænenavne op og returnerer blandt andet IP-adresser."),
        ("Hvilket designprincip beskriver, at softwaredele bør have ét klart ansvar?", "Single Responsibility Principle", ["CAP-sætningen", "Parkinsons lov", "Moores lov"], "SRP siger, at en komponent bør have én primær grund til at ændre sig."),
        ("Hvad måler Youngs modul?", "et materiales stivhed", ["elektrisk modstand", "varmeledning", "magnetisk flux"], "Youngs modul beskriver forholdet mellem spænding og elastisk tøjning."),
        ("Hvilken celletype producerer antistoffer efter aktivering?", "B-lymfocytter", ["røde blodlegemer", "blodplader", "neutrofile alene"], "Aktiverede B-celler kan udvikle sig til plasmaceller, der producerer antistoffer."),
        ("Hvad kaldes et atoms varianter med forskelligt antal neutroner?", "isotoper", ["isomerer", "ioner", "allotroper"], "Isotoper har samme protonantal, men forskelligt neutronantal."),
        ("Hvilken logisk operator er kun sand, når præcis ét input er sandt?", "XOR", ["AND", "NOR", "XNOR"], "XOR er sand, når inputtene er forskellige."),
        ("Hvilken enhed bruges til magnetisk fluxtæthed?", "tesla", ["weber", "henry", "siemens"], "Magnetisk fluxtæthed måles i tesla."),
        ("Hvilken proces gør tungere atomkerner ved at sammensmelte lettere kerner?", "kernefusion", ["kernefission", "radioaktivt henfald", "ionisering"], "Ved fusion smelter lette atomkerner sammen."),
    ]
    for q, a, d, e in adult_facts:
        result["16+"].append(make_candidate(q, a, d, e, "🔬", 3))
    for n in range(5, 20):
        result["16+"].append(make_candidate(
            f"Hvad er den afledte værdi af {n}! / {(n-1)}!?", str(n), [str(n-1), str(n+1), str(n*n)],
            f"Da {n}! = {n} × {(n-1)}!, er forholdet {n}.", "🧮", 2))
    for n in range(2, 12):
        resistance = n * 5
        current = n + 1
        voltage = resistance * current
        result["16+"].append(make_candidate(
            f"En modstand på {resistance} Ω gennemløbes af {current} A. Hvad er spændingen?", f"{voltage} V",
            [f"{resistance + current} V", f"{voltage - resistance} V", f"{voltage + current} V"],
            f"Ohms lov giver U = R × I = {resistance} Ω × {current} A = {voltage} V.", "⚡", 2))
    for n in range(2, 10):
        result["16+"].append(make_candidate(
            f"Hvad er log₂({2**n})?", str(n), [str(n-1), str(n+1), str(2*n)],
            f"2^{n} = {2**n}, så log₂({2**n}) = {n}.", "💻", 2))
    return result


def culture_candidates():
    groups = {
        "8-9": [
            ("Harry Potter og De Vises Sten", "bog", "J.K. Rowling", "Harry Potter"),
            ("Løvernes Konge", "film", "Disney", "Simba"), ("Frost", "film", "Disney", "Elsa"),
            ("Super Mario Bros.", "spil", "Nintendo", "Mario"), ("Minecraft", "spil", "Mojang", "Steve"),
            ("Pippi Langstrømpe", "bog", "Astrid Lindgren", "Pippi"), ("Peter Plys", "bog", "A.A. Milne", "Peter Plys"),
            ("Toy Story", "film", "Pixar", "Woody"), ("Find Nemo", "film", "Pixar", "Nemo"),
            ("Pokémon", "spilserie", "Nintendo", "Pikachu"), ("Mumitroldene", "bogserie", "Tove Jansson", "Mumitrolden"),
            ("Sonic the Hedgehog", "spil", "Sega", "Sonic"), ("Aladdin", "film", "Disney", "Aladdin"),
            ("Emil fra Lønneberg", "bog", "Astrid Lindgren", "Emil"),
        ],
        "10-12": [
            ("Hobbitten", "bog", "J.R.R. Tolkien", "Bilbo Sækker"), ("Percy Jackson", "bogserie", "Rick Riordan", "Percy Jackson"),
            ("Narnia: Løven, heksen og garderobeskabet", "bog", "C.S. Lewis", "Aslan"), ("Charlie og chokoladefabrikken", "bog", "Roald Dahl", "Charlie Bucket"),
            ("Star Wars", "filmserie", "George Lucas", "Luke Skywalker"), ("The Legend of Zelda", "spilserie", "Nintendo", "Link"),
            ("Lego Ninjago", "tv-serie", "LEGO", "Lloyd"), ("Matilda", "bog", "Roald Dahl", "Matilda"),
            ("Jumanji", "film", "Joe Johnston", "Alan Parrish"), ("Spider-Man", "tegneserie", "Marvel", "Peter Parker"),
            ("Robinson Crusoe", "bog", "Daniel Defoe", "Robinson Crusoe"), ("Skammerens datter", "bog", "Lene Kaaberbøl", "Dina"),
            ("Jurassic Park", "film", "Steven Spielberg", "Alan Grant"), ("Fortnite", "spil", "Epic Games", "spillerens figur"),
        ],
        "13-15": [
            ("1984", "roman", "George Orwell", "Winston Smith"), ("The Hunger Games", "roman", "Suzanne Collins", "Katniss Everdeen"),
            ("Dune", "roman", "Frank Herbert", "Paul Atreides"), ("The Matrix", "film", "Lana og Lilly Wachowski", "Neo"),
            ("Pulp Fiction", "film", "Quentin Tarantino", "Vincent Vega"), ("The Last of Us", "spil", "Naughty Dog", "Ellie"),
            ("Sherlock Holmes", "bogserie", "Arthur Conan Doyle", "Sherlock Holmes"), ("The Great Gatsby", "roman", "F. Scott Fitzgerald", "Jay Gatsby"),
            ("Stranger Things", "tv-serie", "Duffer-brødrene", "Eleven"), ("Assassin's Creed", "spilserie", "Ubisoft", "Desmond Miles"),
            ("Ringenes Herre", "roman", "J.R.R. Tolkien", "Frodo Sækker"), ("The Truman Show", "film", "Peter Weir", "Truman Burbank"),
        ],
        "16+": [
            ("Forbrydelse og straf", "roman", "Fjodor Dostojevskij", "Rodion Raskolnikov"),
            ("Stolthed og fordom", "roman", "Jane Austen", "Elizabeth Bennet"), ("Moby-Dick", "roman", "Herman Melville", "kaptajn Ahab"),
            ("Hamlet", "skuespil", "William Shakespeare", "prins Hamlet"), ("Processen", "roman", "Franz Kafka", "Josef K."),
            ("Odysseen", "epos", "Homer", "Odysseus"), ("Blade Runner", "film", "Ridley Scott", "Rick Deckard"),
            ("Citizen Kane", "film", "Orson Welles", "Charles Foster Kane"), ("Syv samuraier", "film", "Akira Kurosawa", "Kambei"),
            ("Det syvende segl", "film", "Ingmar Bergman", "Antonius Block"), ("Half-Life", "spil", "Valve", "Gordon Freeman"),
            ("Baldur's Gate 3", "spil", "Larian Studios", "spillerens figur"), ("Hundrede års ensomhed", "roman", "Gabriel García Márquez", "Buendía-familien"),
            ("Den fremmede", "roman", "Albert Camus", "Meursault"), ("Rosens navn", "roman", "Umberto Eco", "William af Baskerville"),
            ("2001: A Space Odyssey", "film", "Stanley Kubrick", "HAL 9000"), ("Casablanca", "film", "Michael Curtiz", "Rick Blaine"),
        ],
    }
    media = ["bog", "roman", "film", "spil", "spilserie", "tv-serie", "skuespil", "epos", "tegneserie", "bogserie", "filmserie"]
    result = {}
    for age, facts in groups.items():
        creators = [x[2] for x in facts]
        characters = [x[3] for x in facts]
        candidates = []
        for i, (title, medium, creator, character) in enumerate(facts):
            diff = 1 if i < len(facts) / 3 else 2 if i < 2 * len(facts) / 3 else 3
            candidates.append(make_candidate(
                f"Hvem står bag værket {title}?", creator,
                [value for value in creators if value != creator],
                f"{title} er skabt eller skrevet af {creator}.", "✍️", diff))
            candidates.append(make_candidate(
                f"Hvilken figur hører til {title}?", character,
                [value for value in characters if value != character],
                f"{character} er en central figur i {title}.", "🦸", diff))
            candidates.append(make_candidate(
                f"Hvilken type værk er {title}?", medium, [x for x in media if x != medium],
                f"{title} er en {medium}.", "🎭", diff))
        result[age] = candidates
    return result


def history_candidates():
    groups = {
        "8-9": [
            ("Vikingetiden begynder traditionelt", "793", "Norden", "angrebet på Lindisfarne"),
            ("Pyramiderne i Giza bliver bygget", "ca. 2600 f.Kr.", "Egypten", "faraoernes gravmonumenter"),
            ("Columbus når Caribien", "1492", "Caribien", "en europæisk sørejse over Atlanten"),
            ("Den første månelanding", "1969", "Månen", "Apollo 11"),
            ("Titanic synker", "1912", "Nordatlanten", "et sammenstød med et isbjerg"),
            ("Den amerikanske uafhængighedserklæring", "1776", "USA", "de 13 koloniers brud med Storbritannien"),
            ("Gutenberg trykker sin berømte bibel", "ca. 1455", "Mainz", "tryk med løse typer"),
            ("Romerne grundlægger Londinium", "ca. 43", "England", "en romersk bosættelse"),
            ("Pompeji begraves af Vesuv", "79", "Italien", "et vulkanudbrud"),
            ("Tutankhamons grav bliver fundet", "1922", "Egypten", "Howard Carters udgravning"),
            ("Danmarks Grundlov underskrives", "1849", "Danmark", "overgangen til konstitutionelt monarki"),
            ("Brødrene Wright gennemfører en motorflyvning", "1903", "USA", "et tidligt kontrolleret motorfly"),
            ("Den første moderne olympiade", "1896", "Athen", "genoplivningen af de olympiske lege"),
            ("Berlinmuren falder", "1989", "Berlin", "åbningen af grænsen mellem Øst- og Vestberlin"),
        ],
        "10-12": [
            ("Magna Carta bliver beseglet", "1215", "England", "begrænsning af kongens magt"),
            ("Konstantinopel falder til osmannerne", "1453", "Konstantinopel", "afslutningen på Det Byzantinske Rige"),
            ("Reformationen forbindes med Luthers teser", "1517", "Wittenberg", "kritik af afladshandel"),
            ("Den Franske Revolution begynder", "1789", "Frankrig", "stormen på Bastillen"),
            ("Napoleon taber ved Waterloo", "1815", "Belgien", "afslutningen på hans sidste felttog"),
            ("Første Verdenskrig begynder", "1914", "Europa", "en konflikt mellem stormagtsalliancer"),
            ("Anden Verdenskrig slutter i Europa", "1945", "Europa", "Nazitysklands kapitulation"),
            ("FN bliver grundlagt", "1945", "San Francisco", "internationalt samarbejde efter verdenskrigen"),
            ("Indien bliver uafhængigt", "1947", "Indien", "afslutningen på britisk kolonistyre"),
            ("Menneskerettighedserklæringen vedtages", "1948", "Paris", "FN's universelle rettigheder"),
            ("Romerriget deles permanent", "395", "Romerriget", "en østlig og en vestlig del"),
            ("Normannerne sejrer ved Hastings", "1066", "England", "Vilhelm Erobrerens invasion"),
            ("Machu Picchu opføres", "1400-tallet", "Peru", "inkaernes bjergby"),
            ("Suezkanalen åbner", "1869", "Egypten", "en søvej mellem Middelhavet og Det Røde Hav"),
        ],
        "13-15": [
            ("Den Westfalske Fred afslutter Trediveårskrigen", "1648", "Europa", "en ny europæisk statsorden"),
            ("Den Glorværdige Revolution", "1688", "England", "et magtskifte med begrænset blodsudgydelse"),
            ("Wienerkongressen afsluttes", "1815", "Wien", "en ny magtbalance efter Napoleon"),
            ("Det Tyske Kejserrige udråbes", "1871", "Versailles", "tysk samling under Preussen"),
            ("Meiji-restaurationen begynder", "1868", "Japan", "centralisering og modernisering"),
            ("Bolsjevikkerne tager magten", "1917", "Rusland", "Oktoberrevolutionen"),
            ("Versaillestraktaten underskrives", "1919", "Frankrig", "fredsbetingelser efter Første Verdenskrig"),
            ("Folkerepublikken Kina udråbes", "1949", "Beijing", "kommunisternes sejr i borgerkrigen"),
            ("Romtraktaten underskrives", "1957", "Rom", "grundlaget for EØF"),
            ("Cubakrisen", "1962", "Cuba", "en konfrontation om sovjetiske missiler"),
            ("Apartheid ophører gennem demokratiske valg", "1994", "Sydafrika", "Nelson Mandelas valgsejr"),
        ],
        "16+": [
            ("Slaget ved Actium", "31 f.Kr.", "Det Ioniske Hav", "Octavians sejr over Antonius og Kleopatra"),
            ("Kejser Konstantin grundlægger Konstantinopel", "330", "Bosporus", "en ny kejserlig hovedstad"),
            ("Skismaet mellem øst- og vestkirken", "1054", "Europa", "bruddet mellem Rom og Konstantinopel"),
            ("Det fjerde korstog indtager Konstantinopel", "1204", "Konstantinopel", "oprettelsen af Det Latinske Kejserrige"),
            ("Den Augsburgske Religionsfred", "1555", "Augsburg", "princippet cuius regio, eius religio"),
            ("Den Spanske Armada besejres", "1588", "Den Engelske Kanal", "et mislykket spansk invasionsforsøg"),
            ("Den Engelske Borgerkrig begynder", "1642", "England", "kamp mellem parlament og konge"),
            ("Den Store Nordiske Krig slutter", "1721", "Nordeuropa", "Sveriges tab af stormagtsstatus"),
            ("Syvårskrigen slutter", "1763", "flere kontinenter", "Pariserfreden og Hubertusburgfreden"),
            ("Haitis uafhængighed", "1804", "Haiti", "den succesfulde slaveopstand"),
            ("Julirevolutionen", "1830", "Frankrig", "Karl 10.s fald"),
            ("Krimkrigen slutter", "1856", "Paris", "en fred efter krigen mod Rusland"),
            ("Berlin-konferencen afsluttes", "1885", "Berlin", "europæiske regler for kolonisering i Afrika"),
            ("Brest-Litovsk-freden", "1918", "Brest-Litovsk", "Ruslands udtræden af Første Verdenskrig"),
            ("Locarno-traktaterne", "1925", "Locarno", "sikkerhedsaftaler i Vesteuropa"),
            ("Bretton Woods-konferencen", "1944", "New Hampshire", "rammer for efterkrigstidens valutasystem"),
            ("Bandung-konferencen", "1955", "Indonesien", "afro-asiatisk samarbejde"),
        ],
    }
    years = {age: [x[1] for x in facts] for age, facts in groups.items()}
    places = {age: [x[2] for x in facts] for age, facts in groups.items()}
    keys = {age: [x[3] for x in facts] for age, facts in groups.items()}
    result = {}
    for age, facts in groups.items():
        candidates = []
        for i, (event, year, place, key) in enumerate(facts):
            diff = 1 if i < len(facts) / 3 else 2 if i < 2 * len(facts) / 3 else 3
            candidates.append(make_candidate(
                f"Hvornår sker dette: {event}?", year,
                [value for value in years[age] if value != year],
                f"{event} i {year}.", "📜", diff))
            candidates.append(make_candidate(
                f"Hvor forbindes begivenheden '{event}' især med?", place,
                [value for value in places[age] if value != place],
                f"Begivenheden forbindes især med {place}.", "🗺️", diff))
            candidates.append(make_candidate(
                f"Hvad kendetegner bedst begivenheden '{event}'?", key,
                [value for value in keys[age] if value != key],
                f"Begivenheden er især kendt for {key}.", "⌛", diff))
        result[age] = candidates
    return result


def fun_candidates():
    result = {age: [] for age in MIN_AGE}
    sports = [
        ("fodbold", "11", ["9", "10", "12"], "Et fodboldhold har normalt 11 spillere på banen inklusive målmanden."),
        ("håndbold", "7", ["5", "6", "8"], "Et håndboldhold har 7 spillere på banen inklusive målmanden."),
        ("basketball", "5", ["4", "6", "7"], "Et basketballhold har 5 spillere på banen."),
        ("volleyball", "6", ["5", "7", "8"], "Et volleyballhold har 6 spillere på banen."),
        ("ishockey", "6", ["5", "7", "8"], "Et ishockeyhold har normalt 6 spillere på isen inklusive målmanden."),
    ]
    for sport, answer, distractors, explanation in sports:
        result["8-9"].append(make_candidate(f"Hvor mange spillere har ét hold normalt på banen i {sport}?", answer, distractors, explanation, "⚽", 1))
    for a in range(2, 14):
        b = a + 2
        result["8-9"].append(make_candidate(
            f"Du har {a} røde og {b} blå klodser. Hvor mange har du i alt?", str(a+b), [str(a+b-1), str(a+b+1), str(a*b)],
            f"{a} + {b} = {a+b} klodser.", "🧱", 1))
    for n in range(2, 10):
        result["8-9"].append(make_candidate(
            f"Hvor mange hjørner har {n} trekanter tilsammen?", str(n*3), [str(n*2), str(n*3+1), str(n*4)],
            f"Hver trekant har 3 hjørner, så {n} × 3 = {n*3}.", "🔺", 2))
    easy_facts = [
        ("Hvilket instrument har normalt 88 tangenter?", "klaver", ["violin", "trompet", "fløjte"], "Et standardklaver har 88 tangenter."),
        ("Hvor mange sider har en sekskant?", "6", ["5", "7", "8"], "En sekskant har seks sider."),
        ("Hvilken farve får man typisk ved at blande blå og gul maling?", "grøn", ["lilla", "orange", "rød"], "Blå og gul maling bliver typisk grøn."),
        ("Hvor mange øjne kan man højst slå med to almindelige terninger?", "12", ["10", "11", "14"], "To seksere giver 6 + 6 = 12."),
        ("Hvilken måned har færrest dage?", "februar", ["april", "juni", "november"], "Februar har 28 dage og 29 i skudår."),
        ("Hvad kaldes en gruppe fisk, der svømmer sammen?", "en stime", ["en flok", "en sværm", "en koloni"], "En gruppe fisk kaldes en stime."),
        ("Hvor mange minutter er et kvarter?", "15", ["10", "20", "25"], "Et kvarter er en fjerdedel af en time: 15 minutter."),
        ("Hvad er det modsatte af nord?", "syd", ["øst", "vest", "op"], "Syd ligger modsat nord på et kompas."),
        ("Hvilken brik er højest i et almindeligt kortspil, når es er højt?", "es", ["konge", "dame", "knægt"], "Når es tæller højt, er det over kongen."),
        ("Hvor mange ben har tre hunde tilsammen?", "12", ["8", "10", "14"], "Tre hunde med fire ben hver har 3 × 4 = 12 ben."),
        ("Hvilken form har ingen hjørner?", "cirkel", ["trekant", "firkant", "femkant"], "En cirkel har ingen hjørner."),
        ("Hvilket måltid spiser man typisk om morgenen?", "morgenmad", ["frokost", "aftensmad", "natmad"], "Morgenmad spises om morgenen."),
        ("Hvor mange bogstaver er der i ordet 'quiz'?", "4", ["3", "5", "6"], "Quiz staves q-u-i-z og har fire bogstaver."),
        ("Hvad bruger man typisk et kompas til?", "at finde retninger", ["at måle vægt", "at koge vand", "at høre musik"], "Et kompas viser retninger, blandt andet nord."),
        ("Hvad kommer som det næste: 2, 4, 6, 8, ...?", "10", ["9", "11", "12"], "Talrækken stiger med 2, så næste tal er 10."),
        ("Hvor mange måneder er der på et år?", "12", ["10", "11", "13"], "Et år har 12 måneder."),
    ]
    for q, a, d, e in easy_facts:
        result["8-9"].append(make_candidate(q, a, d, e, "🎈", 1))

    for n in range(3, 17):
        price = n * 8
        result["10-12"].append(make_candidate(
            f"{n} ens billetter koster 8 kr. stykket. Hvad koster de tilsammen?", f"{price} kr.",
            [f"{price-8} kr.", f"{price+8} kr.", f"{n+8} kr."], f"{n} × 8 kr. = {price} kr.", "🎟️", 1))
    for n in range(2, 12):
        total = 360 // n if 360 % n == 0 else n * 15
        if 360 % n == 0:
            result["10-12"].append(make_candidate(
                f"En hel cirkel på 360° deles i {n} lige store dele. Hvor mange grader er hver del?", f"{total}°",
                [f"{total-10}°", f"{total+10}°", f"{n*10}°"], f"360° ÷ {n} = {total}°.", "🟠", 2))
    medium_facts = [
        ("Hvor mange felter har et almindeligt skakbræt?", "64", ["56", "72", "81"], "Et skakbræt har 8 × 8 = 64 felter."),
        ("Hvor mange forskellige første træk har hvid i skak?", "20", ["16", "24", "32"], "De otte bønder giver 16 træk, og springerne giver 4: i alt 20."),
        ("Hvilket land forbindes pizzaens moderne form især med?", "Italien", ["Spanien", "Grækenland", "Frankrig"], "Den moderne pizza forbindes især med Napoli i Italien."),
        ("Hvilken bold er størst af disse?", "basketball", ["tennisbold", "golfbold", "bordtennisbold"], "En basketball er større end de øvrige bolde."),
        ("Hvilket dyr findes i det danske kongevåben?", "løve", ["elefant", "ørn", "ulv"], "Det danske rigsvåben viser tre blå løver."),
        ("Hvor mange point er en touchdown normalt værd i amerikansk fodbold før ekstra point?", "6", ["3", "5", "7"], "En touchdown giver 6 point."),
        ("Hvilket brætspil bruger gader som Rådhuspladsen i den danske udgave?", "Matador", ["Ludo", "Backgammon", "Risk"], "Den danske Matador-udgave bruger danske gadenavne."),
        ("Hvad hedder den japanske ret med eddikeris, ofte serveret med fisk?", "sushi", ["tacos", "paella", "fondue"], "Sushi består af krydret ris med forskellige ingredienser."),
        ("Hvor mange ringe er der i det olympiske symbol?", "5", ["4", "6", "7"], "Det olympiske symbol består af fem sammenflettede ringe."),
        ("Hvilket tal er både lige og et primtal?", "2", ["1", "4", "6"], "2 er det eneste lige primtal."),
        ("Hvor mange kort er der i et almindeligt kortspil uden jokere?", "52", ["48", "50", "54"], "Fire kulører med 13 kort giver 52 kort."),
        ("Hvad kaldes et ord, der læses ens forfra og bagfra?", "palindrom", ["anagram", "synonym", "metafor"], "Et palindrom læses ens i begge retninger."),
        ("Hvilken farve har førertrøjen i Tour de France?", "gul", ["grøn", "rød", "blå"], "Den samlede fører bærer den gule trøje."),
        ("Hvor mange spillere starter et doublehold med i tennis?", "2", ["1", "3", "4"], "Double spilles med to spillere på hvert hold."),
        ("Hvilket køkken forbindes tacos især med?", "det mexicanske", ["det norske", "det indiske", "det japanske"], "Tacos har rødder i det mexicanske køkken."),
        ("Hvad er næste tal i rækken 1, 1, 2, 3, 5, ...?", "8", ["6", "7", "10"], "I Fibonacci-rækken er næste tal summen af de to foregående: 3 + 5 = 8."),
        ("Hvor mange sekunder er der i fem minutter?", "300", ["250", "350", "500"], "5 × 60 = 300 sekunder."),
        ("Hvilken sportsgren bruger en fjerbold?", "badminton", ["squash", "tennis", "håndbold"], "Badminton spilles med en fjerbold."),
        ("Hvor mange prikker er der tilsammen på én almindelig terning?", "21", ["18", "20", "24"], "1 + 2 + 3 + 4 + 5 + 6 = 21."),
        ("Hvilket måltid kaldes ofte dagens middag i Danmark?", "aftensmad", ["morgenmad", "brunch", "formiddagsmad"], "Aftensmad er typisk dagens varme hovedmåltid."),
        ("Hvor mange liter er 2.500 milliliter?", "2,5 liter", ["0,25 liter", "25 liter", "250 liter"], "1.000 ml er 1 liter, så 2.500 ml er 2,5 liter."),
    ]
    for q, a, d, e in medium_facts:
        result["10-12"].append(make_candidate(q, a, d, e, "🏆", 2))

    for n in range(5, 16):
        original = n * 20
        discount = 25
        sale = original * 3 // 4
        result["13-15"].append(make_candidate(
            f"En vare koster {original} kr. og sættes 25 % ned. Hvad er den nye pris?", f"{sale} kr.",
            [f"{original-25} kr.", f"{original//4} kr.", f"{sale+10} kr."],
            f"25 % rabat betyder, at man betaler 75 %: {original} × 0,75 = {sale} kr.", "🏷️", 2))
    for n in range(2, 12):
        ways = n * (n - 1) // 2
        result["13-15"].append(make_candidate(
            f"{n} personer giver hånd til hinanden én gang hver. Hvor mange håndtryk bliver det?", str(ways),
            [str(n*n), str(n*(n-1)), str(ways+n)], f"Antallet af par er {n} × {n-1} ÷ 2 = {ways}.", "🤝", 3))
    teen_facts = [
        ("Hvilken skakbrik kan springe over andre brikker?", "springeren", ["løberen", "tårnet", "dronningen"], "Springeren er den eneste brik, der kan hoppe over andre brikker."),
        ("Hvor lang er en maraton officielt?", "42,195 km", ["40,000 km", "41,500 km", "45,000 km"], "En maraton er 42,195 kilometer."),
        ("Hvad betyder det kulinariske udtryk 'al dente'?", "fast med lidt bid", ["helt pureret", "meget sødt", "serveret iskoldt"], "Al dente beskriver pasta, der stadig har lidt bid."),
        ("Hvad er sandsynligheden for plat med én fair mønt?", "1/2", ["1/3", "1/4", "2/3"], "En fair mønt har to lige sandsynlige sider."),
        ("Hvor mange grader er vinkelsummen i en trekant?", "180°", ["90°", "270°", "360°"], "En trekants vinkler summerer til 180°."),
        ("Hvilket land vandt det første VM i herrefodbold i 1930?", "Uruguay", ["Brasilien", "Italien", "Argentina"], "Uruguay vandt det første VM på hjemmebane i 1930."),
        ("Hvad er et anagram?", "en ny ordstilling af de samme bogstaver", ["et ord med modsat betydning", "et rim", "en forkortelse"], "Et anagram omarrangerer alle bogstaverne i et ord eller en frase."),
        ("Hvilken ost bruges traditionelt i en græsk salat?", "feta", ["cheddar", "brie", "gouda"], "Feta er den traditionelle ost i græsk salat."),
        ("Hvilken sportsgren har disciplinen decatlon?", "atletik", ["svømning", "cykling", "gymnastik"], "Decatlon er en tikamp i atletik."),
        ("Hvad er et perfekt tal blandt disse?", "6", ["8", "10", "12"], "6 er summen af sine positive ægte divisorer: 1 + 2 + 3."),
        ("Hvad kaldes 12 styk?", "et dusin", ["et snes", "et gross", "et par"], "Et dusin betyder 12."),
        ("Hvilken sauce er en klassisk emulsion af æggeblomme og smør?", "hollandaise", ["tomatsauce", "pesto", "sojasauce"], "Hollandaise emulgerer smør i æggeblomme."),
    ]
    for q, a, d, e in teen_facts:
        result["13-15"].append(make_candidate(q, a, d, e, "🧠", 3))

    adult_facts = [
        ("Hvor mange mulige første træk har hvid i et almindeligt skakparti?", "20", ["16", "24", "32"], "Otte bønder giver 16 træk og to springere giver 4: i alt 20."),
        ("Hvad kaldes frygten for tallet 13?", "triskaidekafobi", ["agorafobi", "akrofobi", "klaustrofobi"], "Triskaidekafobi er frygt for tallet 13."),
        ("Hvilken cocktail består klassisk af gin og tør vermouth?", "dry martini", ["mojito", "old fashioned", "daiquiri"], "En dry martini laves klassisk med gin og tør vermouth."),
        ("Hvor mange felter kan en springer nå fra et centralt felt på et tomt skakbræt?", "8", ["6", "10", "12"], "Fra et centralt felt kan en springer have otte lovlige destinationer."),
        ("Hvad er hovedingrediensen i tahin?", "sesamfrø", ["kikærter", "mandler", "solsikkekerner"], "Tahin er en pasta lavet af malede sesamfrø."),
        ("Hvilken drue er den primære blå drue i Barolo?", "Nebbiolo", ["Sangiovese", "Merlot", "Tempranillo"], "Barolo fra Piemonte laves på Nebbiolo."),
        ("Hvilken brætspilsterm betyder en fastlåst stilling uden lovlige træk i skak?", "pat", ["rokade", "en passant", "skakmat"], "Pat er remis, når spilleren ikke er i skak, men ingen lovlige træk har."),
        ("Hvor mange permutationer har fire forskellige genstande?", "24", ["12", "16", "32"], "4! = 4 × 3 × 2 × 1 = 24."),
        ("Hvilken ret består klassisk af råt oksekød skåret i tynde skiver?", "carpaccio", ["risotto", "ratatouille", "tempura"], "Carpaccio er tynde skiver råt kød eller fisk."),
        ("Hvad er sandsynligheden for mindst én sekser med én terning i ét kast?", "1/6", ["1/3", "1/5", "1/12"], "Én af terningens seks sider viser en sekser."),
        ("Hvilken cykelløbstype køres individuelt mod uret?", "enkeltstart", ["kriterium", "linjeløb", "omnium"], "I en enkeltstart starter rytterne separat og kører mod tiden."),
        ("Hvad kaldes smagen ud over sødt, surt, salt og bittert?", "umami", ["terroir", "tannin", "bouquet"], "Umami er den femte grundsmag."),
        ("Hvor mange toner er der i en kromatisk oktav i vestlig musik?", "12", ["7", "8", "10"], "Den kromatiske skala deler oktaven i 12 halvtoner."),
        ("Hvilket tal er næste i rækken 2, 3, 5, 7, 11, ...?", "13", ["12", "14", "15"], "Rækken viser primtal, og næste primtal er 13."),
        ("Hvilken kaffe består typisk af espresso med en lille mængde mælkeskum?", "macchiato", ["americano", "filterkaffe", "cold brew"], "En espresso macchiato er espresso 'plettet' med lidt mælkeskum."),
        ("Hvilket kortspil bruger begreberne flop, turn og river?", "Texas Hold'em", ["bridge", "whist", "canasta"], "Flop, turn og river er fælleskort-runder i Texas Hold'em."),
        ("Hvilket land forbindes retten ceviche især med?", "Peru", ["Japan", "Marokko", "Ungarn"], "Ceviche forbindes stærkt med det peruanske køkken."),
        ("Hvad er medianen af 2, 5, 9, 11 og 20?", "9", ["5", "11", "9,4"], "Det midterste tal i den sorterede række er 9."),
        ("Hvor mange diagonaler har en sekskant?", "9", ["6", "12", "15"], "En n-kant har n(n−3)/2 diagonaler: 6×3/2 = 9."),
        ("Hvilket instrument måler lufttryk?", "barometer", ["hygrometer", "anemometer", "kalorimeter"], "Et barometer måler atmosfærisk tryk."),
    ]
    for q, a, d, e in adult_facts:
        result["16+"].append(make_candidate(q, a, d, e, "🎯", 3))
    for n in range(4, 19):
        percent = 15
        base = n * 40
        answer = base * percent // 100
        result["16+"].append(make_candidate(
            f"Hvad er 15 % af {base}?", str(answer), [str(answer-5), str(answer+5), str(base//15)],
            f"15 % af {base} er 0,15 × {base} = {answer}.", "📊", 2))
    for n in range(3, 18):
        combinations = n * (n - 1) // 2
        result["16+"].append(make_candidate(
            f"Hvor mange forskellige par kan dannes af {n} personer?", str(combinations),
            [str(n*n), str(n*(n-1)), str(combinations+n)],
            f"Antallet er kombinationen C({n},2) = {n}×{n-1}/2 = {combinations}.", "🧩", 2))
    return result


def build_bank():
    generators = {
        "world": world_candidates(),
        "nature": nature_candidates(),
        "science": science_candidates(),
        "culture": culture_candidates(),
        "history": history_candidates(),
        "fun": fun_candidates(),
    }
    bank = []
    seen_questions = set()
    for category, by_age in MATRIX.items():
        for age, target in by_age.items():
            candidates = generators[category][age]
            distinct = []
            for candidate in candidates:
                if candidate["question"] not in seen_questions:
                    distinct.append(candidate)
                    seen_questions.add(candidate["question"])
            if len(distinct) < target:
                raise RuntimeError(f"Kun {len(distinct)} kandidater til {category}/{age}; kræver {target}")
            for ordinal, candidate in enumerate(distinct[:target], start=1):
                bank.append({
                    "id": f"{category}-{age.replace('+', 'plus')}-{ordinal:03d}",
                    "category": category,
                    "ageGroup": age,
                    "minAge": MIN_AGE[age],
                    **candidate,
                })
    return bank


if __name__ == "__main__":
    bank = build_bank()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Skrev {len(bank)} spørgsmål til {OUT}")
