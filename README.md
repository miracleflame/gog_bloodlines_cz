# Čeština pro Vampire: The Masquerade – Bloodlines

Czech translation of "Vampire: The Masquerade – Bloodlines" with the Unofficial Patch 12.0 in a single installer.
---

## Instalace

1. Spusťte `VTMB_Bloodlines_UP12.0_CZ_<verze>.exe`. Hru z GOG, Steamu i starších vydání najde instalátor sám.
2. Vyberte součásti:

| Součást | Obsah |
|---|---|
| Čeština | texty, titulky, textury a písma |
| Patch Basic | opravy chyb, vždy |
| Popis změn | readme patche, anglicky |
| Patch Plus | obnovený obsah a herní úpravy |
| Doplňky | návod, shadery, nástroje a mody, anglicky |

3. Hru spouštějte zástupcem **Unofficial Patch** na ploše (`Vampire.exe -game Unofficial_Patch`).

* Uložené pozice ze starších verzí patche nejsou s verzí 12.0 kompatibilní a přesunou se do `save\incompatible`.
  Kdo už verzi 12.0 má, o pozice nepřijde.
* Čeština už **neinstaluje písma do Windows** a nezáleží na jazyku systému. Písma po staré češtině umí instalátor odstranit.
* Odinstalací češtiny se obnoví původní anglické soubory, patch zůstane.

Chyby hlaste v [Issues](https://github.com/miracleflame/gog_bloodlines_cz/issues).

## Jak je repozitář uspořádaný

| Složka | Obsah |
|---|---|
| `UPbasicCZ` | čeština pro patch Basic: `dlg` dialogy, `vdata` a `resource` ostatní texty, `sound` titulky a scény, `materials` textury a písma |
| `UPplusCZ` | rozdíly pro patch Plus |
| `tools` | sestavení češtiny |
| `Installer` | skript instalátoru, zdrojová písma |
| `UPplus`, `extra`, `obsolete_scripts&tools`, `converter.py` | historie, sestavení je nepoužívá |

Všechny texty jsou v UTF-8 s normální češtinou. O kódování pro hru se stará až sestavení.

* **Dialogy** se upravují jen v `dlg/*.dlg`. Titulky k nim (`line*_col_*.lip`) včetně správného počtu znaků vyrobí sestavení.
* **Ostatní titulky** (výkřiky, rozhovory v okolí, rádio) jsou v `sound/**/*.lip`. Počet znaků se také dopočítá.
  Hodnota `99` znamená, že se titulek nemá zobrazit.
* **Ženský rod:** hra použije třetí sloupec dialogu, jen když existuje zvuk `line*_col_f.mp3`. Instalátor ho zkopíruje
  z mužské verze. V repozitáři k tomu stačí malý soubor `line*_col_f.vcd`.

## Sestavení

Potřebujete Python 3.12, Inno Setup 6.7+ a vedle repozitáře naklonovaný `installer-template`.
Původní `VTMBup120.exe` dejte do `dist`.

```
python tools/unpack_patch.py dist/VTMBup120.exe dist/patch
python tools/build.py dist/patch dist/files
ISCC Installer/Bloodlines.iss
```

Písma se mění jen výjimečně: `tools/bake_fonts.py` (potřebuje nainstalovanou hru).

Na GitHubu totéž dělá `.github/workflows/release-installer.yml` po nahrání tagu `v*`. Předtím je potřeba jednou nahrát
původní `VTMBup120.exe` jako přílohu Release s tagem `patch-12.0`.

## Poděkování

Neoficiální patch: Werner Spahl (Wesp5) a přispěvatelé. Přibalen je beze změny, jak dovoluje jeho licence.

## Historie

2026

  * čeština pro UP 12.0: nové a změněné texty, titulky ke 4 485 replikám, které měly jen anglické, korektura
  * nová písma přímo ve hře, instalátor s přibaleným patchem

2022

  * Po "finálnom" vydaní češtiny pre UP 10.0 na ktorom, bol zakotvený GOG release hry, prešlo zopár rokov a GOG vydalo release založený na UP 11.1, čím sa tento projekt znovu otvoril a od základu prekopáva... Môj nový converter.py skript nahrádza všetky predošlé skripty a nástroje, aby vykonal rovnaký výsledok rýchlejšie a pohodlnejšie.

9.9.2017

  * update češtiny na UP 9.8
  
  4.8.2017

  * Dokončení překladu všech rádio relací

14.4.2017

  * update češtiny na UP 9.7 final
  
19.3.2017

  * update češtiny na UP 9.7 beta 4

13.3.2017

  * beta testeři pomohli doteď odhalit a opravit přes 300 chybek

1.1.2017

  * dokončení Hollywoodu v rámci prvního hrubého beta testu

18.12.2016

  * konverze výchozího překladu do UTF a rozšíření o 1250 + úprava skriptů pro efektivní práci s repem

4.12.2016

  * přeloženy všechny nově přidané titulky k postavám, které titulky neměly

16.11.2016

  * update textur pro 9.6

26.10.2016

  * update češtiny na 9.6

8.10.2016

  * přidány nové float titulky k postavám, které titulky neměly

3.10.2016

  * dokončení centra LA v rámci prvního hrubého beta testu

10.9.2016

  * dokončení Santa Moniky v rámci prvního hrubého beta testu

2.9.2016

  * zahájeno beta testování

21.8.2016

  * přeložené textury

14.8.2016

  * BETA instalátor češtiny v0.1
  
1.8.2016

  * rozšíření češtiny o dodatek Unofficial Patch PLUS 
  
27.7.2016

  * implementace českých fontů
  
18.7.2016

  * všechny soubory češtiny jsou připravené na dodatečnou revizi a lipy na zpracování
  * nový ASCII dump

17.6.2016

  * dokončeny první opravy pro všechny dialogy
  * nový ASCII dump

30.5.2016

  * první várka dialogových souborů
  * nový ASCII dump

22.5.2016

  * výchozí verze souborů vdata pro patch9.5 
  * první verze odháčkováváče pro ASCII dump
  * výchozí verze ASCII verze čestiny pro testování


14.5.2016

Přidán a rudimentárně otestován překlad pro:

  * hlavní menu hry
  * pojmenování akcí kláves v nastavení hry
  * počeštěné textury
