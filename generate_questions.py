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
                f"I hvilket af disse levesteder findes {animal} i naturen?", habitat, [x for x in habitats if x != habitat],
                f"{animal.capitalize()} findes i eller ved {habitat}.", "🌿", diff))
            candidates.append(make_candidate(
                f"Hvilken føde indgår i {animal}s naturlige kost?", food, [x for x in foods if x != food],
                f"{animal.capitalize()} lever blandt andet af {food}.", "🍃", diff))
        result[age] = candidates
    return result


def science_candidates():
    result = {age: [] for age in MIN_AGE}

    def add_facts(age, facts, emoji, difficulty):
        for q, a, distractors, explanation in facts:
            result[age].append(make_candidate(q, a, distractors, explanation, emoji, difficulty))

    planet_facts = [
        ("Merkur", "ligger tættest på Solen"), ("Venus", "er varmest i gennemsnit"), ("Jorden", "har kendt liv"),
        ("Mars", "kaldes den røde planet"), ("Jupiter", "er størst"), ("Saturn", "er kendt for sine tydelige ringe"),
        ("Uranus", "roterer næsten liggende"), ("Neptun", "ligger længst fra Solen"),
    ]
    planets = [item[0] for item in planet_facts]
    for i, (planet, trait) in enumerate(planet_facts):
        result["8-9"].append(make_candidate(
            f"Hvilken planet {trait}?", planet,
            [planets[(i + 1) % 8], planets[(i + 3) % 8], planets[(i + 5) % 8]],
            f"{planet} er den planet, der {trait}.", "🪐", 1 if i < 4 else 2))

    easy_facts = [
        ("Hvilket stof fryser normalt ved 0 °C?", "vand", ["olie", "jern", "salt"], "Vand fryser normalt ved 0 °C."),
        ("Hvad kaldes kraften, der trækker ting mod Jorden?", "tyngdekraft", ["magnetisme", "friktion", "elektricitet"], "Tyngdekraften trækker genstande mod Jorden."),
        ("Hvilken gas bruger mennesker, når vi trækker vejret?", "ilt", ["helium", "brint", "neon"], "Kroppen bruger ilt fra luften."),
        ("Hvad måler et termometer?", "temperatur", ["længde", "tid", "vægt"], "Et termometer måler temperatur."),
        ("Hvilken del af en plante optager vand fra jorden?", "rødderne", ["blomsterne", "frugterne", "frøene"], "Rødderne optager vand og mineraler."),
        ("Hvilken energikilde bruger et solpanel?", "sollys", ["vind", "kul", "bølger"], "Solpaneler omdanner sollys til elektricitet."),
        ("Hvad hedder Jordens naturlige satellit?", "Månen", ["Solen", "Mars", "Venus"], "Månen kredser om Jorden."),
        ("Hvilken simpel maskine er en vippe?", "en vægtstang", ["en skrue", "et tandhjul", "en remskive"], "En vippe fungerer som en vægtstang."),
        ("Hvad bliver is til, når den smelter?", "flydende vand", ["damp", "ilt", "salt"], "Smeltet is bliver til flydende vand."),
        ("Hvad skal en elektrisk pære have for at lyse?", "et lukket kredsløb", ["et åbent kredsløb", "kun en ledning", "kulde"], "Strømmen skal kunne løbe i et lukket kredsløb."),
        ("Hvilket organ pumper blod rundt i kroppen?", "hjertet", ["lungerne", "maven", "hjernen"], "Hjertet fungerer som kroppens pumpe."),
        ("Hvilken tilstandsform har vanddamp?", "gas", ["fast stof", "væske", "plasma i alle tilfælde"], "Vanddamp er vand i gasform."),
        ("Hvad bruger en magnet til at påvirke jern?", "et magnetfelt", ["lyd", "varme", "tyngdeløshed"], "Et magnetfelt kan påvirke magnetiske materialer."),
        ("Hvad kaldes energi fra bevægelse?", "bevægelsesenergi", ["kerneenergi", "kemisk energi", "lydtryk"], "Bevægelsesenergi kaldes også kinetisk energi."),
        ("Hvad skal vibrere, før vi kan høre en lyd?", "en lydkilde", ["en skygge", "et magnetfelt", "en farve"], "Lyd opstår, når en lydkilde vibrerer."),
        ("Hvilken linse bruges i et almindeligt forstørrelsesglas?", "en samlelinse", ["et spejl", "et prisme", "en flad glasplade"], "Et forstørrelsesglas bruger en samlelinse."),
        ("Hvad består skyer hovedsageligt af?", "små vanddråber eller iskrystaller", ["røg", "sand", "ren ilt"], "Skyer består af bittesmå vanddråber eller iskrystaller."),
        ("Hvad deler hvidt lys i regnbuens farver?", "vanddråber", ["jord", "metal", "træ"], "Vanddråber bryder og spreder sollyset i forskellige farver."),
        ("Hvilken stjerne er centrum i vores solsystem?", "Solen", ["Polaris", "Sirius", "Betelgeuse"], "Planeterne i vores solsystem kredser om Solen."),
        ("Hvad drejer Jorden rundt om på ét døgn?", "sin egen akse", ["Månen", "Mars", "Polaris"], "Jordens rotation om sin egen akse skaber dag og nat."),
        ("Hvilken retning peger den farvede ende af en kompasnål normalt mod?", "nord", ["syd", "øst", "vest"], "En kompasnål retter sig efter Jordens magnetfelt."),
        ("Hvilket materiale leder normalt elektricitet bedst?", "metal", ["gummi", "tørt træ", "plast"], "Mange metaller leder elektrisk strøm godt."),
        ("Hvad er et ekko?", "lyd der bliver kastet tilbage", ["lys der bøjes", "varme fra Solen", "en magnetisk kraft"], "Et ekko er reflekteret lyd."),
        ("Hvilket instrument bruges til at se meget fjerne objekter på himlen?", "et teleskop", ["et mikroskop", "et termometer", "et stetoskop"], "Et teleskop samler lys fra fjerne objekter."),
        ("Hvilket instrument bruges til at se meget små ting?", "et mikroskop", ["et teleskop", "et barometer", "et kompas"], "Et mikroskop forstørrer meget små ting."),
        ("Hvad er en vigtig opgave for skelettet?", "at støtte og beskytte kroppen", ["at fordøje maden", "at lave lyd", "at rense luften"], "Skelettet støtter kroppen og beskytter organer."),
        ("Hvilke organer optager ilt fra luften?", "lungerne", ["nyrerne", "knoglerne", "mavesækken"], "Lungerne udveksler ilt og kuldioxid."),
        ("Hvilket organ styrer blandt andet tanker og bevægelser?", "hjernen", ["leveren", "huden", "tarmen"], "Hjernen styrer nervesystemet."),
        ("Hvad beskytter den synlige del af en tand?", "emalje", ["brusk", "bark", "fjer"], "Emaljen er tandens hårde yderlag."),
        ("Hvad flyttes fra blomst til blomst ved bestøvning?", "pollen", ["jord", "salt", "bark"], "Bestøvning flytter pollen mellem blomster."),
        ("Hvad kommer først frem ved spiringen af mange frø?", "en lille rod", ["en blomst", "en frugt", "bark"], "Den første rod hjælper spiren med at optage vand."),
        ("Hvornår opstår en skygge?", "når lys bliver blokeret", ["når lyd bliver høj", "når luft bliver kold", "når metal ruster"], "En uigennemsigtig genstand kan blokere lys og danne en skygge."),
        ("Hvilket organ dækker hele kroppens yderside?", "huden", ["hjertet", "mavesækken", "lungen"], "Huden er kroppens største organ og danner en beskyttende overflade."),
        ("Hvilken dyregruppe tilhører flagermus?", "pattedyr", ["fugle", "insekter", "krybdyr"], "Flagermus er pattedyr, selv om de kan flyve."),
    ]
    add_facts("8-9", easy_facts, "🔬", 1)

    units = [
        ("elektrisk strøm", "ampere", ["volt", "watt", "ohm"]), ("elektrisk spænding", "volt", ["ampere", "joule", "tesla"]),
        ("effekt", "watt", ["pascal", "meter", "kelvin"]), ("kraft", "newton", ["joule", "watt", "liter"]),
        ("energi", "joule", ["newton", "volt", "sekund"]), ("frekvens", "hertz", ["ohm", "watt", "meter"]),
        ("tryk", "pascal", ["tesla", "joule", "ampere"]), ("elektrisk modstand", "ohm", ["volt", "watt", "hertz"]),
    ]
    for thing, unit, distractors in units:
        result["10-12"].append(make_candidate(f"Hvilken enhed bruges til at måle {thing}?", unit, distractors, f"{thing.capitalize()} måles i {unit}.", "📏", 2))

    middle_facts = [
        ("Hvad er symbolet for grundstoffet ilt?", "O", ["I", "Il", "Ox"], "Ilt har det kemiske symbol O."),
        ("Hvad kaldes processen, hvor planter bruger lys til at danne sukker?", "fotosyntese", ["fordampning", "forbrænding", "gæring"], "Fotosyntese omdanner lysenergi til kemisk energi."),
        ("Hvilken celledel indeholder det meste af cellens DNA?", "cellekernen", ["cellemembranen", "cytoplasmaet", "vakuolen"], "I eukaryote celler ligger det meste DNA i cellekernen."),
        ("Hvilken type energi er lagret i et batteri?", "kemisk energi", ["lydenergi", "vindenergi", "bevægelsesenergi"], "Et batteri lagrer kemisk energi, der kan blive til elektrisk energi."),
        ("Hvor lang tid bruger Jorden omtrent på ét omløb om Solen?", "365 dage", ["24 timer", "30 dage", "10 år"], "Et år er omtrent 365 dage."),
        ("Hvad kaldes overgangen fra væske til gas?", "fordampning", ["frysning", "smeltning", "kondensering"], "Når en væske bliver til gas, kaldes det fordampning."),
        ("Hvilket af disse materialer leder elektricitet godt?", "kobber", ["træ", "plast", "glas"], "Kobber er en god elektrisk leder."),
        ("Hvad gør en sikring i et elektrisk kredsløb?", "afbryder ved for stor strøm", ["forøger altid spændingen", "gemmer data", "køler batteriet"], "En sikring beskytter kredsløbet ved at afbryde for stor strøm."),
        ("Hvad kaldes den mindste enhed af et grundstof?", "et atom", ["en celle", "en planet", "et væv"], "Et atom er den mindste enhed, der bevarer grundstoffets kemiske egenskaber."),
        ("Hvilket instrument kan vise elektriske signaler som kurver?", "et oscilloskop", ["et barometer", "et teleskop", "et kompas"], "Et oscilloskop viser spænding som funktion af tid."),
        ("Hvad kaldes et dyrs tilpasning til omgivelserne over mange generationer?", "evolution", ["fordampning", "magnetisme", "erosion"], "Evolution ændrer arters egenskaber gennem generationer."),
        ("Hvilken blodtype kaldes ofte universel donor for røde blodlegemer?", "O negativ", ["A positiv", "B positiv", "AB positiv"], "O negativt blod kan i nødsituationer bruges til mange modtagere."),
        ("Hvilket lag i atmosfæren indeholder ozonlaget?", "stratosfæren", ["troposfæren", "termosfæren", "exosfæren"], "Ozonlaget ligger hovedsageligt i stratosfæren."),
        ("Hvad registrerer en seismograf?", "jordrystelser", ["luftfugtighed", "lysfarve", "havets saltindhold"], "En seismograf registrerer bevægelser i jorden."),
        ("Hvad er lava, før den når Jordens overflade?", "magma", ["granit", "damp", "humus"], "Smeltet sten under overfladen kaldes magma."),
        ("Hvilken partikel findes i atomkernen og har positiv ladning?", "protonen", ["elektronen", "fotonen", "neutrinoen"], "Protonen har positiv ladning og findes i atomkernen."),
        ("Hvad kaldes et stof med pH under 7?", "en syre", ["en base", "et metal", "en ædelgas"], "En vandig opløsning med pH under 7 er sur."),
        ("Hvilken gas udånder mennesker mere af, end de indånder?", "kuldioxid", ["ilt", "argon", "helium"], "Celleåndingen danner kuldioxid, som udåndes."),
        ("Hvad kaldes vandets bevægelse gennem en halvgennemtrængelig membran?", "osmose", ["forbrænding", "refleksion", "magnetisering"], "Osmose er nettobevægelse af vand gennem en membran."),
        ("Hvilken planet har den store røde plet?", "Jupiter", ["Mars", "Venus", "Merkur"], "Den store røde plet er en langvarig storm på Jupiter."),
        ("Hvad er en exoplanet?", "en planet uden for vores solsystem", ["en måne omkring Jorden", "en komet uden hale", "en stjerne uden lys"], "Exoplaneter kredser om andre stjerner end Solen."),
        ("Hvilket materiale bruges i mange computerchips?", "silicium", ["papir", "kalk", "uld"], "Silicium er et vigtigt halvledermateriale."),
        ("Hvad gør et operativsystem?", "styrer computerens hardware og programmer", ["producerer strøm", "forstørrer lys", "måler temperatur"], "Operativsystemet fordeler ressourcer og lader programmer køre."),
        ("Hvad er en browser?", "et program til at åbne websider", ["en type batteri", "et måleinstrument", "en mekanisk motor"], "En browser henter og viser indhold fra nettet."),
        ("Hvad beskytter en adgangskode primært?", "adgang til en konto", ["skærmens lysstyrke", "computerens vægt", "netkablets længde"], "En stærk adgangskode hjælper med at begrænse adgang til en konto."),
        ("Hvad er en sensor?", "en enhed der registrerer noget i omgivelserne", ["en beholder til strøm", "et hjul i en motor", "en type skruetrækker"], "Sensorer kan registrere for eksempel lys, temperatur eller bevægelse."),
        ("Hvad kaldes lys, der bøjes, når det går fra luft til vand?", "brydning", ["fordampning", "friktion", "radioaktivitet"], "Lys ændrer retning ved brydning mellem materialer."),
        ("Hvad sker der med vanddamp ved kondensering?", "den bliver til væske", ["den bliver til plasma", "den bliver til salt", "den forsvinder"], "Ved kondensering bliver en gas til væske."),
        ("Hvad er et fossil?", "bevaret spor eller rest af tidligere liv", ["en nyfødt stjerne", "smeltet metal", "kun en krystal"], "Fossiler kan være rester eller aftryk af organismer."),
        ("Hvilken del af øret sættes først i svingninger af lyd?", "trommehinden", ["iris", "smagsløgene", "knæskallen"], "Lydbølger får trommehinden til at vibrere."),
        ("Hvad kaldes Jordens yderste faste lag?", "skorpen", ["kernen", "atmosfæren", "magnetosfæren"], "Jordskorpen er planetens yderste faste lag."),
        ("Hvilken vedvarende energikilde bruger en vindmølle?", "vindens bevægelse", ["kul", "uran", "naturgas"], "Vindmøller omdanner vindens bevægelsesenergi til elektricitet."),
        ("Hvad gør en katalysator i en kemisk reaktion?", "ændrer reaktionshastigheden uden selv at blive opbrugt", ["øger altid massen", "skaber et nyt grundstof", "stopper al bevægelse"], "En katalysator påvirker reaktionsvejen uden selv at blive forbrugt."),
        ("Hvilket organ filtrerer blodet og danner urin?", "nyrerne", ["lungerne", "bugspytkirtlen", "miltens yderside"], "Nyrerne filtrerer blodet og regulerer væske og salte."),
    ]
    add_facts("10-12", middle_facts, "⚙️", 2)

    symbols = [
        ("natrium", "Na", ["N", "Nt", "S"]), ("kalium", "K", ["Ka", "P", "Kl"]), ("jern", "Fe", ["J", "Ir", "F"]),
        ("kobber", "Cu", ["Co", "K", "Cb"]), ("sølv", "Ag", ["S", "Au", "Sv"]), ("guld", "Au", ["Ag", "G", "Gu"]),
        ("bly", "Pb", ["B", "Bl", "Bi"]), ("tin", "Sn", ["T", "Ti", "In"]), ("kviksølv", "Hg", ["Kv", "Q", "He"]),
        ("silicium", "Si", ["S", "Sc", "Sl"]), ("klor", "Cl", ["K", "C", "Cr"]), ("calcium", "Ca", ["C", "Cl", "Cm"]),
    ]
    for name, symbol, distractors in symbols:
        result["13-15"].append(make_candidate(f"Hvad er det kemiske symbol for {name}?", symbol, distractors, f"{name.capitalize()} har symbolet {symbol}.", "⚗️", 2))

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
        ("Hvilket enzym kopierer DNA under celledeling?", "DNA-polymerase", ["amylase", "pepsin", "lipase"], "DNA-polymerase bygger en ny DNA-streng ud fra en skabelon."),
        ("Hvad kaldes en permanent ændring i DNA?", "en mutation", ["en emulsion", "en erosion", "en refleksion"], "En mutation er en ændring i arvematerialets sekvens."),
        ("Hvilken type binding holder natrium og klor sammen i køkkensalt?", "ionbinding", ["metalbinding", "hydrogenbinding alene", "mekanisk binding"], "Natriumchlorid består af modsat ladede ioner."),
        ("Hvad viser et Hertzsprung-Russell-diagram?", "stjerners lysstyrke og temperatur", ["kontinenters højde", "cellers DNA", "havets saltholdighed"], "Diagrammet ordner stjerner efter blandt andet lysstyrke og temperatur."),
        ("Hvilken elektromagnetisk stråling har kortere bølgelængde end synligt lys?", "ultraviolet stråling", ["radiobølger", "mikrobølger", "infrarød stråling"], "Ultraviolet lys har kortere bølgelængde end synligt lys."),
        ("Hvad er en halvleder?", "et materiale med kontrollerbar elektrisk ledningsevne", ["et perfekt isolerende vakuum", "en mekanisk gearkasse", "en type brændstof"], "Halvledere som silicium bruges i elektronik."),
        ("Hvilken protokol krypterer normalt forbindelsen til en sikker webside?", "HTTPS", ["HTTP uden TLS", "FTP", "DNS alene"], "HTTPS bruger TLS til at beskytte forbindelsen."),
        ("Hvad gør en hashfunktion i computersikkerhed?", "danner et fast digitalt fingeraftryk", ["gør en skærm lysere", "måler spænding", "sorterer fysisk post"], "En hashfunktion omsætter data til en fast længde værdi."),
        ("Hvilken celledel styrer, hvad der passerer ind og ud?", "cellemembranen", ["ribosomet", "cellekernen alene", "kromosomet"], "Cellemembranen er selektivt gennemtrængelig."),
    ]
    add_facts("13-15", teen_facts, "🧬", 3)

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
        ("Hvilken binding dannes ved deling af elektronpar?", "kovalent binding", ["ionbinding", "metalbinding", "hydrogenionisering"], "I en kovalent binding deles et eller flere elektronpar."),
        ("Hvilket princip begrænser samtidig præcision for position og impuls?", "Heisenbergs usikkerhedsprincip", ["Pascals princip", "Bernoullis princip", "Le Chateliers princip"], "Usikkerhedsprincippet sætter en fundamental grænse for samtidig præcision."),
        ("Hvilken type RNA transporterer aminosyrer til ribosomet?", "tRNA", ["mRNA", "rRNA", "miRNA"], "Transfer-RNA bringer aminosyrer til ribosomet."),
        ("Hvilken protokol oversætter domænenavne til IP-adresser?", "DNS", ["HTTP", "SMTP", "SSH"], "DNS slår domænenavne op og returnerer blandt andet IP-adresser."),
        ("Hvilket designprincip beskriver, at softwaredele bør have ét klart ansvar?", "Single Responsibility Principle", ["CAP-sætningen", "Parkinsons lov", "Moores lov"], "SRP siger, at en komponent bør have én primær grund til at ændre sig."),
        ("Hvad måler Youngs modul?", "et materiales stivhed", ["elektrisk modstand", "varmeledning", "magnetisk flux"], "Youngs modul beskriver forholdet mellem spænding og elastisk tøjning."),
        ("Hvilken celletype producerer antistoffer efter aktivering?", "B-lymfocytter", ["røde blodlegemer", "blodplader", "neutrofile alene"], "Aktiverede B-celler kan udvikle sig til plasmaceller, der producerer antistoffer."),
        ("Hvad kaldes et atoms varianter med forskelligt antal neutroner?", "isotoper", ["isomerer", "ioner", "allotroper"], "Isotoper har samme protonantal, men forskelligt neutronantal."),
        ("Hvilken logisk operator er kun sand, når præcis ét input er sandt?", "XOR", ["AND", "NOR", "XNOR"], "XOR er sand, når inputtene er forskellige."),
        ("Hvilken enhed bruges til magnetisk fluxtæthed?", "tesla", ["weber", "henry", "siemens"], "Magnetisk fluxtæthed måles i tesla."),
        ("Hvilken proces danner tungere atomkerner ved at sammensmelte lettere kerner?", "kernefusion", ["kernefission", "radioaktivt henfald", "ionisering"], "Ved fusion smelter lette atomkerner sammen."),
    ]
    advanced_facts = [
        ("Hvilket værktøj bruges til målrettet genredigering ved hjælp af guide-RNA?", "CRISPR-Cas9", ["ELISA", "Southern blot", "centrifugering"], "CRISPR-Cas9 kan styres til en bestemt DNA-sekvens."),
        ("Hvilket enzym danner RNA ud fra en DNA-skabelon?", "RNA-polymerase", ["DNA-ligase", "protease", "lipase"], "RNA-polymerase transskriberer DNA til RNA."),
        ("Hvilken teori forklarer mitokondriers oprindelse fra fritlevende bakterier?", "endosymbioseteorien", ["kimteorien", "strengteorien", "kontinentaldrift"], "Endosymbioseteorien forklarer organellers bakterielle oprindelse."),
        ("Hvad kaldes tilsætning af kontrollerede urenheder til en halvleder?", "doping", ["destillation", "galvanisering", "annealing alene"], "Doping ændrer antallet af ladningsbærere i en halvleder."),
        ("Hvilken transportprotokol garanterer rækkefølge og genafsendelse af tabte pakker?", "TCP", ["UDP", "ARP", "ICMP alene"], "TCP etablerer en pålidelig byte-strøm."),
        ("Hvad identificerer en Git-commit kryptografisk?", "et hash-id", ["et filnavn", "en IP-adresse", "et serienummer fra CPU'en"], "En commit adresseres med en kryptografisk hash."),
        ("Hvilken strømtype skifter retning periodisk?", "vekselstrøm", ["jævnstrøm", "statisk elektricitet", "ionstrøm alene"], "Vekselstrøm ændrer retning med tiden."),
        ("Hvilken komponent ændrer vekselspænding ved elektromagnetisk induktion?", "en transformer", ["en diode", "en sikring", "en kondensator alene"], "En transformer kobler spoler gennem et skiftende magnetfelt."),
        ("Hvad afskærmer et ledende kabinet mod ydre elektriske felter?", "et Faraday-bur", ["et termokammer", "en Wheatstone-bro", "en venturi"], "Ladningerne fordeler sig på lederens overflade og skærmer indersiden."),
        ("Hvilken effekt ændrer en observeret bølgefrekvens ved relativ bevægelse?", "Dopplereffekten", ["Hall-effekten", "fotoeffekten", "Casimir-effekten"], "Dopplereffekten skyldes bevægelse mellem kilde og observatør."),
        ("Hvad kaldes et punkt, hvor to himmellegemers tyngdefelter og omløb giver en stabil geometri?", "et Lagrange-punkt", ["et brændpunkt", "et tripelpunkt", "et zenitpunkt"], "Lagrange-punkter er særlige positioner i et roterende tolegemesystem."),
        ("Hvad er grænsen omkring et sort hul, hvorfra lys ikke kan undslippe?", "begivenhedshorisonten", ["fotosfæren", "magnetopausen", "heliopausen"], "Inden for begivenhedshorisonten kan intet signal nå ud."),
        ("Hvilken proces driver bevægelsen af Jordens lithosfæreplader?", "konvektion i kappen", ["Månens faser", "atmosfærisk tryk", "havets saltholdighed"], "Varmebevægelser i kappen bidrager til pladetektonikken."),
        ("Hvilken isotop bruges ofte til datering af organisk materiale?", "kulstof-14", ["uran-235", "ilt-16", "helium-4"], "Kulstof-14-datering bruges på tidligere levende materiale."),
        ("Hvad beskriver kiralitet i kemi?", "molekyler der ikke kan lægges oven på deres spejlbillede", ["molekylers masse alene", "stoffers kogepunkt", "atomers neutronantal"], "Kirale molekyler findes i spejlbilledformer."),
        ("Hvad sænker en katalysator for at øge en reaktions hastighed?", "aktiveringsenergien", ["grundstoffernes atomnummer", "massens bevarelse", "lysets hastighed"], "En katalysator giver en reaktionsvej med lavere aktiveringsenergi."),
        ("Hvilket industriproces fremstiller ammoniak af kvælstof og brint?", "Haber-Bosch-processen", ["Hall-Héroult-processen", "Solvay-processen", "Bessemer-processen"], "Haber-Bosch-processen danner ammoniak under tryk."),
        ("Hvilken metode opformerer bestemte DNA-sekvenser gennem temperaturcyklusser?", "PCR", ["kromatografi", "dialyse", "elektrolyse"], "PCR kopierer målrettede DNA-stykker."),
        ("Hvad består et kodon i mRNA af?", "tre nukleotider", ["to aminosyrer", "fire proteiner", "ét kromosom"], "Et kodon er en triplet af nukleotider."),
        ("Hvad studerer epigenetik?", "arvelige ændringer i genaktivitet uden ændring af DNA-sekvensen", ["kun mutationer i DNA", "planetbaner", "mineralers hårdhed"], "Epigenetiske markører kan påvirke geners aktivitet."),
        ("Hvilken SI-grundenhed måler lysstyrke i en retning?", "candela", ["lumen", "lux", "watt"], "Candela er SI-grundenheden for lysstyrke."),
        ("Hvad bruges Reynolds tal til at vurdere?", "om en strømning er laminær eller turbulent", ["en syres pH", "et atoms masse", "en stjernes alder"], "Reynolds tal sammenligner inertikræfter og viskøse kræfter."),
        ("Hvad afslører et grundstofs spektrallinjer?", "karakteristiske elektronovergange", ["kun prøvens masse", "lydens hastighed", "materialets form"], "Elektronovergange giver bestemte bølgelængder."),
        ("Hvilket princip siger, at energi ikke kan skabes eller forsvinde i et lukket system?", "energibevarelse", ["ubestemthedsprincippet", "eksklusionsprincippet", "superposition alene"], "Energi kan omdannes, men den samlede energi bevares."),
        ("Hvilken slags hukommelse mister normalt data uden strøm?", "RAM", ["SSD", "ROM", "optisk disk"], "Almindelig RAM er flygtig hukommelse."),
        ("Hvilket databasesystem organiserer data i tabeller med relationer?", "en relationel database", ["et filsystem uden struktur", "en billedsensor", "en DNS-zone alene"], "Relationelle databaser bruger tabeller, nøgler og relationer."),
        ("Hvilket lag i OSI-modellen står IP-protokollen på?", "netværkslaget", ["fysisk lag", "sessionslaget", "præsentationslaget"], "IP håndterer adressering og routing på netværkslaget."),
        ("Hvilken proces omdanner glukose til pyruvat i cellen?", "glykolyse", ["fotosyntese", "translation", "beta-henfald"], "Glykolyse er første del af nedbrydningen af glukose."),
        ("Hvilken struktur regulerer passage mellem cellekernen og cytoplasmaet?", "kerneporer", ["centrioler", "lysosomer", "mikrovilli"], "Kerneporer kontrollerer transport gennem kernemembranen."),
    ]
    add_facts("16+", adult_facts + advanced_facts, "🔬", 3)
    result["16+"].append(make_candidate(
        "En modstand på 20 Ω gennemløbes af 3 A. Hvad er spændingen ifølge Ohms lov?", "60 V",
        ["17 V", "23 V", "80 V"], "Ohms lov giver U = R × I = 20 Ω × 3 A = 60 V.", "⚡", 2))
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
            ("Martin Luther offentliggør sine 95 teser", "1517", "Wittenberg", "kritik af afladshandel"),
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
                f"Hvor fandt begivenheden '{event}' sted?", place,
                [value for value in places[age] if value != place],
                f"Begivenheden fandt sted i eller ved {place}.", "🗺️", diff))
            candidates.append(make_candidate(
                f"Hvilket udsagn beskriver begivenheden '{event}' korrekt?", key,
                [value for value in keys[age] if value != key],
                f"Det korrekte udsagn er: {key}.", "⌛", diff))
        result[age] = candidates
    return result


def fun_candidates():
    result = {age: [] for age in MIN_AGE}

    def add_sports(age, items, difficulty):
        equipment = [item[1] for item in items]
        venues = [item[2] for item in items]
        goals = [item[3] for item in items]
        for sport, gear, venue, goal in items:
            result[age].append(make_candidate(
                f"Hvilket udstyr bruger man i {sport}?", gear, [x for x in equipment if x != gear],
                f"I {sport} bruger man {gear}.", "🏅", difficulty))
            result[age].append(make_candidate(
                f"Hvor foregår {sport}?", venue, [x for x in venues if x != venue],
                f"{sport.capitalize()} foregår på eller i {venue}.", "🏟️", difficulty))
            result[age].append(make_candidate(
                f"Hvad er en central del af målet i {sport}?", goal, [x for x in goals if x != goal],
                f"I {sport} er målet blandt andet {goal}.", "🎯", difficulty))

    def add_foods(age, items, difficulty):
        ingredients = [item[1] for item in items]
        methods = [item[2] for item in items]
        kinds = [item[3] for item in items]
        for dish, ingredient, method, kind in items:
            result[age].append(make_candidate(
                f"Hvilken ingrediens er central i {dish}?", ingredient, [x for x in ingredients if x != ingredient],
                f"{ingredient.capitalize()} er en central ingrediens i {dish}.", "🍴", difficulty))
            result[age].append(make_candidate(
                f"Hvordan tilberedes {dish} i sin almindelige form?", method, [x for x in methods if x != method],
                f"{dish.capitalize()} tilberedes ved at {method}.", "👩‍🍳", difficulty))
            result[age].append(make_candidate(
                f"Hvilken type mad er {dish}?", kind, [x for x in kinds if x != kind],
                f"{dish.capitalize()} er {kind}.", "🍽️", difficulty))

    def add_games(age, items, difficulty):
        equipment = [item[1] for item in items]
        goals = [item[2] for item in items]
        kinds = [item[3] for item in items]
        for game, gear, goal, kind in items:
            result[age].append(make_candidate(
                f"Hvilket udstyr bruger man til {game}?", gear, [x for x in equipment if x != gear],
                f"Til {game} bruger man {gear}.", "🎲", difficulty))
            result[age].append(make_candidate(
                f"Hvad er målet i {game}?", goal, [x for x in goals if x != goal],
                f"Målet i {game} er {goal}.", "🏁", difficulty))
            result[age].append(make_candidate(
                f"Hvilken spiltype er {game}?", kind, [x for x in kinds if x != kind],
                f"{game} er {kind}.", "🧩", difficulty))

    add_sports("8-9", [
        ("fodbold", "en fodbold", "en græsbane med mål", "at få bolden ind i modstanderens mål"),
        ("badminton", "en ketsjer og en fjerbold", "en bane med et højt net", "at slå fjerbolden ned på modstanderens banehalvdel"),
        ("svømning", "badetøj og svømmebriller", "et svømmebassin", "at gennemføre en svømmedistance"),
        ("gymnastik", "måtter og gymnastikredskaber", "en gymnastiksal", "at udføre kontrollerede øvelser"),
        ("bowling", "en bowlingkugle", "en bane med kegler", "at vælte keglerne"),
        ("bordtennis", "et bat og en let bold", "et bord med et lavt net", "at slå bolden så modstanderen ikke returnerer den"),
    ], 1)
    add_foods("8-9", [
        ("pandekager", "mel, æg og mælk", "stege en tynd dej på en pande", "en flad, stegt kage"),
        ("popcorn", "majskerner", "varme kernerne til de popper", "en sprød snack"),
        ("rugbrød", "rugmel", "bage en mørk dej i ovnen", "et fuldkornsbrød"),
        ("frugtsalat", "frisk frugt", "skære og blande frugtstykker", "en kold frugtret"),
    ], 1)
    add_games("8-9", [
        ("Ludo", "farvede brikker og en terning", "at få alle sine brikker hjem", "et klassisk brætspil"),
        ("Memory", "kort med billedpar", "at finde flest matchende par", "et huskekortspil"),
        ("gemmeleg", "et aftalt gemmeområde", "at finde de spillere der har gemt sig", "en bevægelsesleg"),
        ("et puslespil", "brikker med dele af et motiv", "at samle hele motivet", "en samleopgave"),
    ], 1)

    add_sports("10-12", [
        ("håndbold", "en håndbold", "en hal med to mål", "at kaste bolden i modstanderens mål"),
        ("basketball", "en basketball", "en bane med to kurve", "at sende bolden gennem modstanderens kurv"),
        ("volleyball", "en volleyball", "en bane delt af et net", "at få bolden til at ramme gulvet hos modstanderen"),
        ("ishockey", "stav, puck og skøjter", "en isbane med bander", "at skyde pucken i mål"),
        ("tennis", "en tennisketsjer", "en rektangulær bane med net", "at vinde dueller ved en bold modstanderen ikke returnerer"),
        ("orienteringsløb", "kort og kompas", "et terræn med poster", "at finde poster i den rigtige rækkefølge"),
    ], 2)
    add_foods("10-12", [
        ("sushi", "eddikekrydret ris", "forme ris med grønt, fisk eller andre fyld", "en japansk risret"),
        ("tacos", "små tortillas", "fylde og folde tortillaer", "en mexicansk håndholdt ret"),
        ("pizza", "en flad gærdej", "bage dej med fyld ved høj varme", "et italiensk fladbrød med fyld"),
        ("hummus", "kikærter", "blende kikærter med tahin og krydderier", "en cremet dip"),
    ], 2)
    add_games("10-12", [
        ("skak", "et bræt med 32 brikker", "at sætte modstanderens konge skakmat", "et strategisk brætspil"),
        ("Uno", "et sæt farvede talkort", "at komme af med alle sine kort", "et kortspil"),
        ("Catan", "landskabsfelter, kort og byggebrikker", "at samle point ved at bygge", "et ressource- og strategispil"),
        ("Minecraft i overlevelsestilstand", "en figur, værktøj og blokke", "at samle ressourcer og overleve", "et digitalt sandkassespil"),
    ], 2)

    add_sports("13-15", [
        ("rugby", "en oval rugbybold", "en græsbane med målfelter", "at føre bolden over modstanderens mållinje"),
        ("baseball", "bat, handske og baseball", "en diamantformet bane", "at løbe rundt om baserne og score runs"),
        ("cricket", "et fladt bat og en hård bold", "en oval bane med en pitch", "at score runs og beskytte gærderne"),
        ("fægtning", "kårde, flore eller sabel", "en smal piste", "at ramme modstanderen efter våbnets regler"),
        ("sportsklatring", "klatresko, sele og reb", "en klatrevæg", "at gennemføre en fastlagt rute"),
    ], 2)
    add_foods("13-15", [
        ("risotto", "ris med meget stivelse", "tilsætte varm bouillon lidt ad gangen", "en cremet italiensk risret"),
        ("falafel", "kikærter eller hestebønner", "forme krydret fars og fritere den", "en mellemøstlig bælgfrugtsret"),
        ("ramen", "hvedenudler", "servere nudler i en smagfuld bouillon", "en japansk nudelsuppe"),
        ("paella", "ris og safran", "koge risene med fond og øvrige råvarer i en bred pande", "en spansk risret"),
    ], 2)
    add_games("13-15", [
        ("bridge", "et almindeligt kortspil og en makker", "at tage stik efter en melding", "et makkerbaseret stikspil"),
        ("Dungeons & Dragons", "terninger, karakterark og en spilleder", "at løse eventyr gennem fælles fortælling", "et bordrollespil"),
        ("geocaching", "GPS eller mobil og koordinater", "at finde skjulte beholdere", "en udendørs skattejagt"),
        ("Azul", "farvede flisebrikker og spillerplader", "at bygge mønstre og score point", "et abstrakt brætspil"),
    ], 2)

    add_sports("16+", [
        ("curling", "granitsten og koste", "en isbane med målområder", "at placere sten tæt på centrum"),
        ("lacrosse", "en stav med netkurv", "en bane med mål og målfelt", "at sende bolden i modstanderens mål"),
        ("squash", "en kort ketsjer og en gummibold", "en lukket bane med frontvæg", "at slå bolden så modstanderen ikke når den"),
        ("vandpolo", "en vandpolobold og badehætter", "et bassin med flydende mål", "at kaste bolden i modstanderens mål"),
        ("biatlon", "langrendsski og riffel", "en snebane med skydeområde", "at kombinere hurtig langrend med præcis skydning"),
        ("banecykling", "en cykel med fast nav", "en oval velodrom", "at gennemføre banedisciplinens løbsformat hurtigst"),
    ], 3)
    add_foods("16+", [
        ("ceviche", "rå fisk eller skaldyr", "marinere råvaren i citrusjuice", "en syrlig latinamerikansk fiskeret"),
        ("bouillabaisse", "flere slags fisk og skaldyr", "simre råvarerne i en krydret fond", "en fransk fiskesuppe"),
        ("bibimbap", "ris, grøntsager og ofte æg", "anrette ingredienserne samlet i en skål", "en koreansk risret"),
        ("shakshuka", "æg og krydret tomatsauce", "pochere æg direkte i saucen", "en varm nordafrikansk og mellemøstlig ret"),
        ("tiramisu", "mascarpone, kaffe og ladyfingers", "lægge kaffevædede kager og creme i lag", "en italiensk dessert"),
    ], 3)
    add_games("16+", [
        ("backgammon", "et bræt, 30 brikker og to terninger", "at flytte alle sine brikker ud før modstanderen", "et løbs- og strategispil"),
        ("Go", "et gitterbræt og sorte og hvide sten", "at kontrollere mest territorium", "et abstrakt strategispil"),
        ("Texas Hold'em", "et kortspil og fælleskort", "at vinde puljen med hånd eller indsats", "en pokervariant"),
        ("mahjong", "et sæt kinesiske spillebrikker", "at samle en gyldig hånd af kombinationer", "et brikbaseret kombinationsspil"),
        ("Scrabble", "bogstavbrikker og et ordbræt", "at score point ved at danne ord", "et ordspil"),
        ("Risk", "verdenskort, hære og terninger", "at erobre territorier efter scenariets sejrsmål", "et strategisk erobringsspil"),
    ], 3)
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
