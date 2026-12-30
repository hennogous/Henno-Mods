# Great People for Quarter Services and Supply Chain Pioneers

**Review implementation · 30 December 2026** · Twelve recruits in seven existing classes on `codex/quarter-great-people`. All twelve portraits are integrated. See the live checks below. [Gameplay](../../../Civ%20Supply%20Chains/Data/CSC_GreatPeople.sql) · [Civilopedia source](../../localization/CSC_GreatPeople_TEXT.md)

The most distinctive recruit is **Harry Bailly**. Let players turn a busy Commercial Hub into an inn where foreign visitors leave stories and take home a meal. A well-placed Bakery can already feed the same visitors. The two effects work together, and each keeps its own conditions.

## Which pools get additions?

The current [Bakers](../../../design/quarters/bakers.md), [Tailors](../../../design/quarters/tailors.md) and [Apothecaries](../../../design/quarters/apothecaries.md) designs match the class arguments in their three `CSC_Q_*.sql` files. [Leugi’s Garden](../../../Civ%20Supply%20Chains/ModSupport/ModSupport_LGD.sql) adds a separate Artist source.

| Quarter and Service | Class | Proposed recruit |
|---|---|---|
| Bakers · Storekeeper, Groundskeeper, Ride Technician | Engineer | Wang Zhen |
| Bakers · Innkeeper | Merchant | Harry Bailly |
| Tailors · Dockmaster | Admiral | Kılıç Ali Pasha |
| Tailors · Sacristan | Prophet | Lydia of Thyatira |
| Tailors · Stage Manager, Ballet Dancer, Musical Actor, Opera Singer | Artist | Tōshūsai Sharaku and Giuseppe Arcimboldo |
| Apothecaries · Incense Bearer | Prophet | Jianzhen |
| Apothecaries · Surgeon | General | Caterina Sforza |
| Apothecaries · Pharmacologist | Scientist | Li Shizhen |
| Bakers · Horticulturist with Leugi’s Garden | Artist | Giuseppe Arcimboldo (available in all games) |

The other five Quarters have no registered Service point classes yet. Revisit this list when they do. There is no current Writer or Musician award, even at Broadway or the Sydney Opera House.

All recruits enter ordinary competition for their class and era. Any civilization normally eligible for the class can recruit them. Recruitment has no Quarter requirement, extra point income, special cost or guaranteed appearance. An additional choice can displace an existing favorite in a given game. Check that effect in small pools before adding more. Two Prophets distinguish the textile and aromatic traditions without adding religions.

**Activation limits.** The five Service-themed one-off abilities use customer districts. The three Supply Chain Pioneers each require their own completed Quarter on an owned tile. The engine’s individual schema can require a district or a missing building. It has no affirmative active-Service predicate. [Supply loss can leave a Service building behind](../quarters/apothecaries-review.md). Testing the effect after the player spends a charge can waste the unit. A UI check would bypass AI players. No workaround or extra hidden buildings are installed. The two Prophets and two Artists retain normal class targeting.

## Recruitment cards and balance

Effects below use standard Gathering Storm rules with no other gameplay mods. All building bonuses apply to existing and future operational buildings in the recruiter's empire. They count buildings once each, independently of supply and active Service count. Unit and building costs are Standard-speed comparisons. These are starting values for playtesting.

### Harry Bailly · Medieval Great Merchant

**The Host’s Table** · Activate once in an owned Commercial Hub.

> Gain 1 Trade Route capacity. Each international Trade Route to this city gives this city +1 Culture and its origin city +1 Food.

The 1380–81 Southwark tax rolls record an innkeeper. Chaucer makes Harry the Host who shepherds pilgrims and their stories. The connection to the Tabard belongs to the literary account. The rolls alone do not establish which inn he kept. [University of Saskatchewan, historical performance notes](https://artsandscience.usask.ca/english/research/performances/the-millers-tale-in-historically-based-performance.php)

**Why this amount.** Marco Polo offers the same capacity, a Trader and +2 Gold for each end of an incoming foreign route. Bailly gives no unit. His host gets 0, 2 or 5 Culture per turn at 0, 2 or 5 foreign arrivals. At two arrivals, two origin cities each receive 1 Food if they send one route each. Domestic routes and outgoing routes get nothing from this ability. The capacity remains useful inland or in isolation. Keep an eye on diplomatic hubs attracting many foreign routes.

**CSC interaction.** A qualifying route to a locally supplied Bakery from a city without a Bakers’ Quarter can already give the origin 1 Food and 1 Amenity. With Bailly, that guest gets 2 Food and 1 Amenity. The host gets the Bakery’s 1 Production and 1 Gold plus 1 Culture. Neither reward switches on the Innkeeper or bypasses its adjacency check.

### Wang Zhen · Medieval Great Engineer

**The Geared Mill** · Activate once in an owned City Center.

> Granaries in cities with a Bakers’ Quarter provide +1 Food. Water Mills and Wind Mills provide +1 Production.

Wang’s 1313 *Nong Shu* illustrates a geared watermill. The design rewards the spread of mechanical knowledge. The Wind Mill is an extension to CSC’s alternative site, with no claim that Wang invented either machine. [UC Davis, Quanzhou source set, p. 26](https://chssp.ucdavis.edu/sites/g/files/dgvnsk8426/files/inline-files/Quanzhou.pdf#page=26) · [Watermill illustration](https://commons.wikimedia.org/wiki/File:水磨.jpg)

**Why this amount.** Four Granaries but only two Bakers’ cities with Mills give 2 Food and 2 Production per turn across the empire. A single Quarter can host only one Mill. After 100 turns the two Mills have contributed 200 Production across ordinary queues. Isidore of Miletus can deliver 2 × 215 Production immediately to wonders. Bi Sheng adds district capacity in one city and boosts Printing. Wang favors expansion and steady growth. A very wide empire with eight Mills earns 8 Production per turn, so check that case and the Mausoleum’s extra activation before raising either number. The additional charge can double both effects. A city without a Bakers’ Quarter receives nothing from Wang.

### Kılıç Ali Pasha · Renaissance Great Admiral

**Rebuild the Fleet** · One retirement in a completed Harbor you own.

> Retire in a Harbor with no naval units within 2 tiles to gain a Caravel. All cities gain +20% Production toward Naval Melee units.

Measure from the Harbor. A ship on the district or in either of the first two rings blocks retirement, regardless of ownership or visibility. A ship three tiles away is clear. The button can therefore signal the presence of a hidden ship without identifying it. Great Admirals and embarked land units do not count as ships. The existing military stacking rule still applies on the spawn tile itself. When the area clears, the player must choose **Retire**.

After Lepanto in 1571, Kılıç Ali oversaw the rebuilding of the Ottoman fleet through the winter and took the new fleet to sea in 1572. The Dockmaster connection is equipping a fleet at scale. The Caravel represents the era’s melee ship in Civ VI. The historical account describes galleys. [TDV İslâm Ansiklopedisi](https://islamansiklopedisi.org.tr/kilic-ali-pasa)

**Why this amount.** Gathering Storm’s Themistocles grants a Quadrireme and +20% toward Naval Ranged units. Yi Sun-sin gives a promoted Ironclad and 1 Coal per turn. Kılıç Ali’s Caravel costs 240 Production against the Ironclad’s 380, with no promotion or resource grant. A Dockmaster’s existing +20% should combine with his +20% for a Renaissance Caravel. A later Ironclad gets only his bonus. Check the actual queue with policies and more than one Dockmaster. Avoid a free Shipyard package since Horatio Nelson already grants a Lighthouse and Shipyard.

### Caterina Sforza · Renaissance Great General

**Field Dispensary** · Retire once in an owned Encampment. Check the Medic’s spawn tile separately from the General’s retirement tile.

> Gain a Medic in this city, even if you have yet to research Sanitation.

Sforza directed fortress defenses and compiled the *Experimenti*, a collection of medicinal, alchemical and cosmetic preparations. A mobile dispensary extends the Surgeon’s theme beyond the city. Describing her as a battlefield surgeon would overstate the evidence. [Treccani biography](https://www.treccani.it/enciclopedia/caterina-sforza_%28Dizionario-Biografico%29/) · [National Endowment for the Humanities](https://www.neh.gov/humanities/2017/winter/curio/caterina-sforza-fearless-regent-and-scientist-15th-century-italy)

**Why this amount.** Gustavus Adolphus gives a promoted Bombard worth 280 Production. A Medic costs 370 and normally comes an era later, but costs 5 Gold per turn and cannot take a city. The player trades a frontline command bonus for early mobile healing. Use normal Medic rules and upkeep. No added healing aura, promotion or empire-wide heal. Check healing where Medic and Surgeon overlap before tuning.

**Both commanders** give the stock +5 Combat Strength and +1 Movement to friendly Renaissance and Industrial units of their domain within two tiles while active. Retirement ends that aura.

### Li Shizhen · Renaissance Great Scientist

**Compendium of Materia Medica** · Activate once in an owned Campus.

> Triggers the Eureka for Chemistry. Herbalists provide +2 Science.

Li (1518–1593) compiled the *Bencao gangmu*, a systematic account of medicinal substances. The bonus starts with the Herbalist and helps unlock the University–Alchemist partnership. [UNESCO, Memory of the World](https://www.unesco.org/en/memory-world/ben-cao-gang-mu-bencaogangmu-compendium-materia-medica?hub=1081)

**Why this amount.** At three Herbalists he gives 6 Science per turn. Newton gives 6 at three Universities and builds a Library and University worth up to 340 Production. Herbalists are earlier and cheaper but require their own Quarter. Leonardo gives +3 Culture per Workshop and a random Modern Eureka. Li’s single fixed Modern Eureka is more predictable and can be wasted if already earned. No replacement boost or free technology.

**Timing.** In Gathering Storm, Chemistry is Modern. Pharmacologist points usually come too late to recruit Li. His role is to help create that Service. Keep his historical era. With Grand Eras, switch the Eureka and its text to Medicine in the existing 6T support path, matching the [CSC Service gate](../../../Civ%20Supply%20Chains/ModSupport/ModSupport_6T.sql).

### Tōshūsai Sharaku · Industrial Great Artist

**Actors in Costume** · Three Great Works, one per use in a compatible free slot under normal Artist rules.

Sharaku’s 1794 Kabuki prints put faces, gestures and fabric on the same stage. In the first print a hand pulls at a garment. In the second, the drapery directs the eye to the actor’s tense hands. The set fits the Fashion House’s theatrical customers and enters play around Opera and Ballet. [Tokyo National Museum](https://www.tnm.jp/modules/r_free_page/index.php?id=451&lang=en)

Use these three **Portraits**. The Met marks each image public domain.

1. [Segawa Tomisaburō II as Yadorigi](https://www.metmuseum.org/art/collection/search/37366)
2. [Ichikawa Ebizō IV as Takemura Sadanojō](https://www.metmuseum.org/art/collection/search/37353)
3. [Ichikawa Komazō III as Shiga Daishichi](https://www.metmuseum.org/art/collection/search/37352)

**Why this amount.** Each has the standard base 3 Culture and 2 Tourism, matching Angelica Kauffman’s three Portraits. Together they have a nominal 9 Culture and 6 Tourism before display rules. A normal Art Museum needs works of the same type by different artists to theme. Trading or distributing these prints is part of the design. Keep the usual same-artist rules and give no extra Fashion House Tourism.

### Giuseppe Arcimboldo · Renaissance Great Artist

**The Seasons** · *[Spring](https://commons.wikimedia.org/wiki/File:Arcimboldo,_Giuseppe_~_Spring,_1573,_oil_on_canvas,_Musée_du_Louvre,_Paris.jpg)*, *[Summer](https://commons.wikimedia.org/wiki/File:Giuseppe_Arcimboldo_-_Summer,_1573.jpg)* and *[Autumn](https://commons.wikimedia.org/wiki/File:Giuseppe_Arcimboldo_-_Autumn,_1573.jpg)* from the 1573 series. Three standard Portraits at 3 Culture and 2 Tourism each. Arcimboldo designed festival costumes and floats as well as composing faces from flowers, fruit and vegetables. His connection to both the Fashion House and the optional Garden makes him a good fit for both. The global Artist pool includes him even without Leugi’s mod. [National Gallery of Art, exhibition catalogue](https://www.nga.gov/sites/default/files/2025-07/arcimboldo_brochure.pdf)

### Lydia of Thyatira · Classical Great Prophet

**Found Religion** · Use the normal Prophet action at a Holy Site or Stonehenge under ordinary eligibility rules.

Acts 16 describes a purple-cloth merchant in Philippi who welcomed the visitors into her household. Her connection to the Sacristan is the textile trade supporting a community of worship. The text does not assign her that office. Her Classical availability gives her a chance to appear during the religion race, usually before Divine Right. [Acts 16, verses 14–15 and 40](https://bible.usccb.org/bible/acts/16)

### Jianzhen (Ganjin) · Medieval Great Prophet

**Found Religion** · Same normal Prophet action and eligibility.

The monk arrived in Japan in 753 to transmit Buddhist precepts. The Kyoto National Museum includes aromatics and medicines among the things he brought. The Incense Bearer is an unusually close match. [Kyoto National Museum, exhibition guide, pp. 3–4](https://www.kyohaku.go.jp/eng/learn/assets/guides/2021_kairitsu_guide_en.pdf#page=4)

**Why these two use the same action.** Like Simon Peter and Bodhidharma, both are historical names for the existing founding action. No unique belief, additional founder, relic or yield. The stock Standard map allows five Great Prophets, with one per eligible player. Jianzhen may never appear if all are claimed early. The class represents religious leadership in Civ VI. Neither biography should claim the figure originated the faith.

## Supply Chain Pioneers

The three pioneers enter the existing pools and each have one activation charge. Players can use a completed Quarter before constructing its first building. The player retains empire-wide benefits if the activation city changes hands.

### Francesco di Marco Datini · Medieval Great Merchant

**The Prato Ledger** · Activate in a Tailors’ Quarter. Gain one Trade Route capacity. International Trade Routes from this city yield +1 Production here.

Datini’s [merchant network](https://travelerslab.research.wesleyan.edu/letters-of-the-datini-company/) sourced wool abroad for Tuscan workshops. [Cloth samples survive among the letters](https://www.persee.fr/doc/mefr_1123-9883_1991_num_103_1_3158). Production represents procurement without changing local supplies or unlocking Services. Four outbound international routes give +4 Production before modifiers. This is half the Sukiennice’s per-route bonus. Unlike Bailly, Datini rewards the player who sends the Trader. Attach the continuing native route bonus to the city and the capacity to the player. No free Trader.

### Yaezakiya Genroku · Renaissance Great Merchant

**Use First, Pay Later** · Activate in an Apothecaries’ Quarter. Gain 200 Gold on Standard speed. Each of your domestic routes importing from a supplied Apothecary gives the origin +1 Science and the destination +1 Gold.

[Genroku’s traditional role](https://kotobank.jp/word/%E5%85%AB%E9%87%8D%E5%B4%8E%E5%B1%8B%E6%BA%90%E5%85%AD-1116150) was selling medicine on the road. Credit the later replenishment and payment practice to [Toyama’s merchants collectively](https://www.toyama-kusuri.jp/ja/history/index.html). The initial cash uses Jakob Fugger’s speed-scaled grant. Four routes yield an additional 4 Science and 4 Gold each turn, compared with Li’s 8 Science from four Herbalists.

The player modifier sets `CSC_GP_GENROKU_ACTIVE`. The gameplay receiver exposes a read-only lookup for declared domestic gates because the live UI player returned nil after activation. The shared route reader checks the flag and same-owner endpoints before counting a separate `GP_GENROKU` transaction. It shares the Apothecary’s Stage 3 producer, supply and origin exclusion. A non-pillaged foundation already blocks imports. When both the Apothecary and Alchemist supply the route, standard CSC bonuses including Genroku total 3 Science and 2 Amenities at origin, 2 Production and 3 Gold at destination. An Alchemist alone earns no pioneer bonus. His 1 Gold is independent of optional ordinary export Gold.

Schema loads at 94, Apothecaries at 100, recruits at 2400 (before the transaction compiler at 2500) and the route reader at 9999000. The host counts eligible routes and the synchronized gameplay receiver derives plot and city bits. Existing channels keep their five bits. The new counter includes bit 4096 for the full route scan budget. SUIA reads the paid origin Science bits. The shared arithmetic also feeds AI forecasts, BTS and the selected Trader, which only shows origin rewards. Datini’s Production comes from native arrays. BTS clears interim previews again when core events finish publishing.

### Oliver Evans · Industrial Great Engineer

**The Automated Mill** · Activate in a Bakers’ Quarter. Trigger the Steam Power Eureka. Each functioning Bakery and Café adds 1 Production to its Quarter’s Mill.

[Evans’s machinery](https://www.mountvernon.org/the-estate-gardens/gristmill/oliver-evans-systems) connected successive milling operations. Four permanent city modifiers cover the two Mill choices and two independent downstream buildings. A Café can precede a Bakery. Targeting the Mill keeps Production local. Four complete chains give +8 Production, comparable to James Watt’s +2 per Factory. Check repeat activations with the Mausoleum, including Wang’s separate +1 per Mill. There is no second Eureka for an already boosted technology.

## Implementation handoff

### Gameplay and localization

Follow the shipped `Base/Assets/Gameplay/Data/GreatPeople*.xml`, `GreatWorks.xml`, the Expansion2 Admiral overrides and the Babylon additions as examples. Babylon is a reference only. Use existing CSC project registration and localization generation. Keep optional patches in ModSupport.

1. Register twelve `GREAT_PERSON_INDIVIDUAL_CSC_*` entries in `Types` with `KIND_GREAT_PERSON_INDIVIDUAL`. Add `GreatPersonIndividuals` rows with class, era, gender, name, charges and targeting. Use 1 for the eight active abilities. Both Prophets and both Artists use **0** ordinary action charges. Their actions come from the Prophet unit and linked Great Works respectively.
2. In `GreatPersonIndividualBirthModifiers`, reuse the matching Renaissance land and sea strength and movement pairs, radius 2. Use the stock retirement label. In `GreatPersonIndividualActionModifiers` attach the effects below. Preserve the relevant original modifier’s permanence and run-once settings. Use CSC IDs for new definitions, with `Modifiers`, `ModifierArguments` and summary strings or a combined `ActionEffectTextOverride`. Static amount changes should never alter a Firaxis definition.
3. Register six `KIND_GREATWORK` entries. Use `GreatWorks` with `GREATWORKOBJECT_PORTRAIT`, the respective artist’s individual ID, localized name, image and Tourism 2. Give each a `GreatWork_YieldChanges` row for 3 Culture. Reuse normal Great Work creation, slot rules and trading.
4. Register gameplay via `UpdateDatabase`, names, action text, Great Work titles and biographies via `UpdateText`, and art via `UpdateIcons` and texture imports. Add actions to the authored [project action manifest](../../modbuddy/CivSupplyChains.actions.json) and use the existing project sync workflow. Follow `LOC_PEDIA_GREATPEOPLE_PAGE_GREAT_PERSON_INDIVIDUAL_CSC_<ID>_CHAPTER_HISTORY_PARA_1` for the first biography paragraph. Check recruitment and Pedia summaries separately. No new class, unit model, district, custom recruitment script or native hook is expected.

| Activation target | Firaxis pattern and changes |
|---|---|
| Wang · City Center district in tile | Three player-wide building yield changes using Leonardo’s Workshop pattern. Filter Granary subjects to Bakers’ cities. Use `BUILDING_GRANARY`, `BUILDING_CSC_BAKERS_WATER_MILL` and `BUILDING_CSC_BAKERS_WIND_MILL`. |
| Bailly · Commercial Hub district in tile | Marco Polo’s capacity plus his two single-city incoming route modifiers. `FROM_OTHERS` gives the host Culture, `TO_OTHERS` gives the guest Food. Omit the Trader grant. |
| Kılıç Ali · unit and player | Gate the native command with the Harbor, military stacking and missing-building checks described below. Grant `UNIT_CARAVEL` on the Admiral’s tile with 0 experience and the normal unique override. Attach the permanent 20% `PROMOTION_CLASS_NAVAL_MELEE` production modifier to the player. |
| Sforza · Encampment district in tile | Use the single-city grant from Marco Polo with `UNIT_MEDIC`, amount 1. Check spawn with an occupied support slot and before unlock. |
| Li · Campus district in tile | Bi Sheng’s specific Eureka pattern and Newton’s player-wide building pattern on `BUILDING_CSC_APOTHECARIES_HERBALIST`. |

### Art and optional compatibility

**Stock UI.** The standard recruitment popup uses a generic class icon. The stock Civilopedia uses the class unit portrait. Existing unit models and class art cover all twelve. Sharaku’s prints and Arcimboldo’s paintings are required even with no UI mods installed.

**Great Works.** Six full showcase textures preserve each work’s vertical composition. Six thumbnails appear in 45, 64 and 256 px atlases. For `GREATWORK_CSC_SHARAKU_1`, register `ICON_GREATWORK_CSC_SHARAKU_1` and ship the standalone texture as `CSC_SHARAKU_1.dds`. The shipped `Base/Assets/UI/GreatWorkShowcase.lua` derives the texture name by stripping `GREATWORK_`. Setting the database Image field alone will not display it. Check the 467 px showcase height adjustment and inspect any 256 px fog variants needed by enabled UI replacements.

**[Infixo’s Real Great People 5.0.1](https://steamcommunity.com/sharedfiles/filedetails/?id=900089445).** The installed mod ID is `6a18ae19-df93-4322-a3d5-33c5a5087b36`. Use a single optional `ModInUse` criterion for the portrait imports and icon registrations. The installed `UI/greatpeoplepopup.lua` and `UI/civilopediapage_greatperson.lua` look for `ICON_` followed by the full individual ID at size 160. CSC packs twelve 160 × 160 cells in a single 480 × 640 DDS atlas. For example, `ICON_GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY`. Check the 40 px overview rendering too. Missing entries fall back to generic art. Leave the Workshop files and popup untouched. Test [Plati’s Stylish replacement](https://steamcommunity.com/sharedfiles/filedetails/?id=2383232087) with Infixo’s UI as well. Its installed files replace artwork and do not supply that popup themselves.

**Approved portraits.** Lydia, Jianzhen, Kılıç Ali, Arcimboldo, Datini and Evans use cutouts from the historical images linked below. The other six use processed ImageGen studies. Caterina and Li follow historical depictions, while Wang Zhen, Harry Bailly, Genroku and Sharaku have imagined faces. Each portrait has its own print treatment and shares a light sepia palette with the RGP references. The atlas follows [ModSupport_RGP.sql](../../../Civ%20Supply%20Chains/ModSupport/ModSupport_RGP.sql) index order. The six Great Works retain the public-domain reproductions linked above.

| Index | Source and interpretation |
|---|---|
| 0 | Lydia · [Russian icon](https://commons.wikimedia.org/wiki/File:Lidia.jpg), later religious representation |
| 1 | Jianzhen · [Ogawa Kazumasa’s 1888–89 photograph](https://commons.wikimedia.org/wiki/File:Priest_Ganjin_at_Toshodaiji.jpg) of the temple sculpture |
| 2 | Wang Zhen · imagined Yuan scholar in a folded cloth cap |
| 3 | Harry Bailly · imagined medieval innkeeper inspired by Chaucer’s Host |
| 4 | Kılıç Ali · [Johannes Lewenklau’s 1586 manuscript](https://commons.wikimedia.org/wiki/File:Ali_Kilic_Pasha.jpg) |
| 5 | Caterina Sforza · sketched profile based on the [portrait medal, NGA](https://www.nga.gov/artworks/44840-caterina-sforza-riario-1463-1509-countess-forli-and-imola-obverse) |
| 6 | Li Shizhen · ink study based on a [traditional portrait, unknown artist](https://commons.wikimedia.org/wiki/File:Li_Shizhen_portrait.jpg) of uncertain date |
| 7 | Arcimboldo · [self-portrait](https://commons.wikimedia.org/wiki/File:Giuseppe_Arcimboldo.jpg) |
| 8 | Sharaku · imagined Edo print designer, with no features borrowed from the actors portrayed in the prints |
| 9 | Datini · Ludovico Buti’s 1588 portrait, [photograph by Burkhard Mücke](https://commons.wikimedia.org/wiki/File:Portr%C3%A4t_des_Francesco_di_Marco_Datini%2C_Lodovico_Buti%2C_Prato_1588.jpg). Cropped, masked, scaled and toned. Photograph and adapted portrait under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). |
| 10 | Genroku · imagined merchant. [Toyama Municipal Folk Museum](https://www.city.toyama.toyama.jp/etc/muse/kikakuhaku/list/h24/2405/2405.html) lists a portrait held by Myōkokuji. Its leaflet shows other merchants and informed the dress only. |
| 11 | Evans · [W. G. Jackman engraving](https://commons.wikimedia.org/wiki/File:Oliver_Evans_%28Engraving_by_W.G.Jackman%2C_cropped%29.jpg), Smithsonian Libraries, public domain |

Wang, Bailly and Sforza use lighter broken ink and graphite contours. The packer requires all twelve square cutouts. Include the Datini credit and licence with distributions.

**Texture export.** The approved masters and their processing recipe live under `Desktop/Working Files/2D Art/GreatPeople` on Shadow. To reproduce the atlas from the source images, run the following from the repository root in PowerShell 7 on Windows. Set `$stage` to a fresh folder under `Desktop/Codex` and `$texconv` to the DirectXTex executable.

```powershell
$masters = "$HOME/Desktop/Working Files/2D Art/GreatPeople"
New-Item -ItemType Directory -Force -Path "$stage/png" | Out-Null
Copy-Item -Path "$masters/png/*.png" -Destination "$stage/png"
& "$masters/prepare_portraits.ps1" -Sources "$masters/sources" -Studies "$masters/studies" -Output "$stage/portraits"
& "$masters/prepare_pioneers.ps1" -Sources "$masters/sources" -Studies "$masters/studies" -Output "$stage/portraits"
./project/tools/great_people/pack_art.ps1 -ArtRoot $stage -Texconv $texconv
```

For a straight repack, copy the approved `portraits` folder into staging in place of both preparation scripts. The packer places each 156 px cutout in a 160 px cell with a two-pixel gutter. It uses `--ignore-srgb` to preserve display-ready colour and checks dimensions and all pixel channels against the PNGs. For portrait-only changes, copy just `$stage/dds/CSC_RGP160.dds` into `Civ Supply Chains/Textures`.

Additional biographical references include [Chaucer’s narrative frame](https://chaucer.fas.harvard.edu/summary-framing-narrative), [Wang’s printing work](https://www.ahjd.gov.cn/News/show/1644423.html) and [the defense of Ravaldino](https://www.visitromagna.it/en/culture/cesare-borgia-and-caterina-sforza).

## Checks and limitations

Run `python project/tools/great_people/check.py <pre-change CSC DebugGameplay.sqlite>` and `python project/tools/great_people/check_routes.py <same snapshot>` with Lupa available for the latter. They use in-memory copies, temporary type IDs and simulated game objects. The checks cover twelve people, twenty action links, four aura links, six works, 55 text entries, ten DDS files, optional icon registration and gameplay load order. The route harness exercises both endpoints, the host and receiver, mixed owners, pillage and recovery, both ordinary Gold settings, SUIA metadata, activation cache invalidation and forecast streams. The SDK GenerateModInfo task ran in a separate staging directory. The live checks below use the installed cooked art and a fresh Firaxis manifest.

The [international trade tests](../../tools/quarter_contracts/tests/test_international_trade_routes.py) exercise the real preview functions and selected Trader view with simulated native payouts. BTS discards its local cache when Bailly activates, even for a foreign player. The selected unit displays the origin’s yields. The host’s Culture belongs in BTS destination yields. No UI code awards yields. Confirm the engine supplies both native arrays in game.

### DX11 checks on 30 December 2026

FireTuner ran disposable Gathering Storm games with Rome on Standard speed, Pangaea, Small, map seed 314159 and game seed 911417. Optional mods were CSC, Real Great People (900089445) and Better Trade Screen (873246701). The test used the Firaxis manifest and existing cooked art. The Tuner created specific individuals, districts and buildings on eligible plots. The tests used native activation commands, real museum slots and a real domestic route. They bypassed the normal points race and restored movement between artist charges. An initial run lost its DX11 device. The remaining probes ran in fresh sessions.

| Check | Live observation |
|---|---|
| RGP and Civilopedia | The RGP planner control accepted each icon at 160 and 40 px. All twelve atlas coordinates, localized names and both history paragraphs per person resolved. The RGP effect helper returned summaries for all eight active effects. |
| Arcimboldo and Sharaku | Each produced their three distinct works in a Museum of Art. All six work icons resolved at 45, 64 and 256 px. |
| Lydia and Jianzhen | Both spent their Holy Site charge after a pantheon. Rome founded Buddhism with Jianzhen and Catholicism with Lydia in separate games. |
| Wang Zhen and Li Shizhen | One city with a Granary, Water Mill and Herbalist gained 1 Food, 1 Production and 2 Science. Chemistry received its Eureka. |
| Sforza and Kılıç Ali | The combat and movement auras each had a matching target. The Musketman and Frigate lost their extra movement on retirement and a Medic and Caravel appeared. Attaching naval production to the Admiral lost the modifier at retirement. With the player attachment a Galley at 4 base Production dropped from 17 to 14 turns. Its displayed progress over five turns was 4, 9, 14, 19, 23 and the modifier remained active. |
| Datini and Bailly | Both capacity gains applied. BTS and native international preview arrays agreed on 1 Production only from Datini’s city. A foreign visitor gained 1 Food and the host gained 1 Culture after Bailly. |
| Genroku | 200 Gold. The UI player reported nil even when Gameplay reported 1. The route reader now checks the gameplay value. With a supplied Apothecary simulated through its supply property, BTS showed 2 Science at origin and 2 Gold at destination including ordinary trade. Both Genroku counters became 1 and both modifiers had subjects. The selected Trader panel rendered 2 Science. Removing supply cleared the counters and the preview and panel bonuses. |
| Evans | Steam Power received its Eureka. With both downstream buildings pillaged, both Water Mill conditions were unmet and the Mill dropped from 6 Production to 4. Repair restored 6. The Wind Mill city separately met the Café condition before the Bakery. |

Each pioneer failed the native activation check on a mismatched district and passed on its own completed Quarter. The tests checked the UI controls and data through FireTuner. Visual inspection, complete AI games, the normal recruitment race, multiplayer, save and reload, and the optional mod combinations below remain separate checks.

### Kılıç Ali’s retirement radius

[CSC_KilicAli.lua](../../../Civ%20Supply%20Chains/Lua_UI/CSC_KilicAli.lua) tracks the Admiral by player and unit ID. While he stands in an owned Harbor or its replacement, the script checks the 19 hexes around that district for noncivilian sea units. A ship sets a hidden, free City Center building on that city. Moving clear or leaving the Harbor removes it. Movement and unit events update the check within the turn. The script reconstructs its local references from saved objects at load. It uses no UI selection or visibility data.

The native `ActionRequiresMissingBuildingType` condition checks the marker before spending the charge. The existing rewards remain unconditional on success. The shared English failure message accepts the marker phrase as well as a building name such as Medieval Walls for James of St. George. Only the wording of that shared reason changes for other Great People.

In a Gathering Storm DX11 game with Real Great People and Better Trade Screen, the native command and UnitPanel agreed for an empty Harbor and a Galley at distances 0, 1, 2 and 3. A foreign Frigate and a friendly Quadrireme each blocked at distance 2. Sending a blocked command preserved the Admiral and granted neither reward. Leaving and re-entering the Harbor cleared and restored the marker. Removing the last blocker enabled retirement that turn. With a Medic on the Harbor and a Galley three tiles away, retirement created one Caravel on the Harbor, left one player production modifier and cleared the marker.

The in-game hex enumeration matched an independent full-map `Map.GetPlotDistance` check on even and odd rows and at the horizontal seam. Each test included the center, 6 neighbors and 12 second-ring plots. A separate Lua simulation with a replacement Harbor checked a ship on every one of those 19 plots and all 18 third-ring plots, including recovery from a saved marker. That simulation does not verify a real save/load cycle.

### Further coverage

- Recruit each pioneer with and without their Quarter. Verify the AI finds a legal target. Check Datini’s production in only the chosen city and Genroku’s player flag across city transfer, loss of the original Quarter, save and reload. Check active routes and new previews against native yields and test Genroku with only an Alchemist. Verify the four Evans building combinations, including pillaged and repaired buildings.

- Compare unmodified Gathering Storm plus CSC with Grand Eras, Garden, Real Great People and the Stylish combination. Confirm era placements, point pools, Prophet cap, legal targets, AI activation and no extra dependency.
- Count both endpoints of foreign and domestic routes with zero, one and several visitors, with and without a qualifying Bakery. Recheck on reroute, capture and reload.
- Check existing, newly built, pillaged and repaired buildings, both Mills, Mausoleum extra charges, a previously boosted Chemistry and Medicine under Grand Eras.
- Compare both military auras before and after retirement. Try occupied tiles, a unique Caravel replacement, Dockmaster stacking, Medic upkeep and the Surgeon overlap.
- Create, inspect, move and trade all six works. Compare a same-artist museum against a properly themed one. Check recruitment, overview, history, Civilopedia, showcase and gallery at normal and small sizes. Verify fallbacks with the portrait pack absent.
