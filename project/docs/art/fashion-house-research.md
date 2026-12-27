# Fashion House research, 26 December 2026

Henno chose study 04 for the Tailors’ Stage 4 hero. Keep the recessed gallery,
latticed balcony and clipped gables without dormers. The game still uses
Fashion House. The naming options below remain proposals.

At gameplay zoom the player should see **a fitting in a private garden**.
The gown, mirror and screen stand to the right of the walk. Across from them
a tailored coat stands beside the cutting room. A flash of ivory and crimson
on the loaded coach connects the fitting with a commission for the theatre.

## What the name has to cover

The [gameplay definition](../../../Civ%20Supply%20Chains/Data/CSC_Q_TAILORS.sql)
and [Civilopedia](../../localization/CSC_TAILORS_TEXT.md) give the business
two markets. At Humanism it can follow the Textile Workshop directly.
Workshop cloth, rich dyes, silk and silver finishing suggest expensive
commissions for patrons. The regional Amenity reaches six tiles and
trade can take fine clothing beyond the city. Even before a Service, each
eligible adjacent venue brings demand in steps of five citizens in its own
city. See the [customer and Service rules](../quarters/tailors-stage4-review.md).

At Opera and Ballet, improved Base and Specialty supplies and an adjacent
eligible venue activate the second look. It serves the Amphitheater, Bolshoi
Theatre, Broadway or Sydney Opera House. One art property covers all four.
Stage Manager, Ballet Dancer, Musical Actor and Opera Singer belong to the
venues. A costume commission works for all four.

| Candidate | Judgment |
|---|---|
| **House of Finery** | Preferred if changing. An invented English building name for luxurious occasion wear, independent of garment cut, gender, court or region. [Finery](https://dictionary.cambridge.org/dictionary/english/finery) can include jewellery. Keep the garment unmistakable beside the Goldsmiths. Test “two Houses of Finery” in stacked tooltips. |
| Fashion House | Clearest familiar term for design and prestige. Its association with designer collections evokes a later business, as in [Worth and Bobergh, Paris, 1858](https://www.metmuseum.org/art/collection/search/156080). Keep as the fallback. |
| Embroiderer | Strongest concise trade name. Silk and metallic thread fit beautifully. It singles out one finishing skill within a larger commission. |
| Fine Clothier | Can sound like a second Tailor or a fabric merchant. Historical [clothiers](https://yorkshiredictionary.york.ac.uk/words/clothier) also made cloth. |
| Costumier | Excellent for the delivery, too narrow for patrons, regional demand and trade. Court Dressmaker would assume a court and suggest a narrower wardrobe. |

Keep all gameplay and asset identifiers stable if the display name changes.
Review generated localisation, Pedia, customer and trade text, plurals,
notifications, compatibility text and player docs together. No rename here.

## Precedents and interpretation

- [Ottoman silks](https://www.metmuseum.org/essays/silks-from-ottoman-turkey)
  include a mid-sixteenth-century kaftan fragment woven with metal-wrapped
  thread. Use a single bold metallic border against saturated dyed silk.
- [The Met’s chōken](https://www.metmuseum.org/art/collection/search/55961)
  is eighteenth century. The museum traces the earlier passage of elite
  garments into Noh performance through gifts. That connection between fine
  dress and costume supports showing the same craft in both variants.
- [The Tabriz bazaar assessment](https://whc.unesco.org/document/152434#page=2)
  describes commercial courtyards with one or two storeys of surrounding
  rooms. Borrow the sheltered approach and courtyard light. A private garden
  fitting room is a game interpretation. None of these sources establishes
  this exact building type, historical name or arrangement.

## Proposed architecture and work

Keep the diagonal site, slim garden path and clipped flowering border.
Replace the long three-dormer roof with a **compact two-storey rear house
under one gently bowed hipped roof**. A short one-storey wing turns forward
on the left. Leave the near-right corner open to the sky. A deep shaded
opening at the elbow frames the fitting, with a claret curtain drawn to one
side. The gap between roofs should show the activity in plan.

1. Receive folded lengths under cover at the side. Cut and embroider upstairs
   by a band of paired windows. The rear room houses the master’s household.
   Warm light escapes through two upper windows and a downstairs transom.
2. Bring one broad ivory robe with a dark claret lining and bright metallic
   hem into the light, just beyond the eaves on the right of the walk. Turn
   the tall mirror toward it, with a folding screen behind and a chair in
   shade. Keep the walk clear. A second finished coat glimpsed inside connects
   the fitting to the shop. Retain the planted arbour as an edge to the court.
   This proposed regrouping is for concept review. Preserve the AE original.
3. Use a deep masonry footing, pale rendered bearing walls and a stout timber
   lintel between square piers. Land the upstairs joists on the rear wall
   and beam. Support the lower roof on its own plate and outer posts below
   the windows. First test a floor break at 37, wall head at 64 and ridge
   near 100. Keep the broken roof, structural piers and open window frames
   legible in damage. Fit supplies and broken roof pieces to the wing.
4. Exaggerate the opening, turned hem and mirror frame. Keep the roof quiet.
   Paint borders, panel joins, window tracery, stitching and surface courses.
   Try a single needle and button clasp on the curtain in place of readable
   lettering. Check that the gesture reads without a sign. Preserve the
   existing lettered fascia with the old model.
5. Standard uses deep violet tiles and lighter trim. Service reverses that
   relationship. Keep both saved claret coaches in the first test. The left
   one brings a patron. Try a strapped wardrobe trunk on the right one with
   a glimpse of matching bordered cloth. Check its size, wheel contact and
   culling. Both existing attachments are OPTIONAL, so the load may vanish.
   The standard fitting stays. No venue-specific mask or musical emblem.

The Workshop shows lengths drying in quantity, the Tailor has a street
counter and kiosk, and this business gives one client privacy. Avoid another
dryer, tall front gable, dormer row, public stall or sign-led frontage.
Earlier [garden and fitting decisions](quarter-building-art-plan.md) include
the inside garments, screened fitting, storage use of the shelter, connected
planting and slim approach. Preserve their purpose. Keep the old kit under
the agreed `_old` suffix at replacement time. Protect shared path consumers.

## Reference views and limits

Self-check on d2ab0263 with local edits. Reopen
`Desktop/Working Files/3D Art/TAILORS/Review/References/CSC-Fashion-House-Research-20261226`
on Shadow. The current ASTs supersede older composed scenes. Pair-10 under
`Working Files/3D Art/TAILORS/Fashion House` holds the editable models.
See the [coach master](fashion-house-coach.md) and
[garden runs A and B](../../tools/art/aprons/README.md).

- Compare `now-full-CSC_TAILORS_Classical_Base_0{4,5,6}.png`, the matching
  plans and `05-front.png`, `06-front.png`. Flat Pantry Hex guide, Worked
  bind pose, district tint approximation, forced choices, Blender. Attachment
  rotations with multiple axes are approximate. The roof dominates the
  existing composition, the arbour conceals much of the skirt overhead and
  the two coaches do little to identify the cargo. The small garden path
  already connects the entrance to the road. Compare the real neighbours
  separately in `Desktop/Working Files/3D Art/TAILORS/Review/Tailor19/Final.png`.
- Strict Quarter audit with Pantry passed. Base 04 has Workshop and Fashion
  House, 05 adds Tailor, 06 shows all three Services. All have a fountain.
  Roads are 04, 05, 05 and storage is L, L, L_2 respectively. Preserve
  stopped delivery variants on 04 and 05 when the Workshop is pillaged.
- The kit building spans X 94.2–226.6 and Y 25.8–127.8, top Z 112.9.
  `clearance.py` projects the standing house, fixed work, path and coaches
  onto all six Hex sides. Closest margin 93.4 units, excluding loose plants
  and district props. Across all 2,041 frames on 04–06 of the matching
  Gallery 30 clip, sampled above-ground body and cargo vertices at Y above
  −35 stay at X ≤ −22.85. The nearer coach starts at X 50.8. Recheck the
  new footprint with foliage, road contact, motion, slopes and rivers live.
- Inspect the colour icon in `CSC_TAILORS_256.dds` cell 0 and hero cells
  4–6. Compare the lower-left cells of both `CSC_Atlas_B_TAILORS` palettes.
  Keep the Workshop, Tailor and storage cells intact. Reuse painted gown,
  screen, mirror, foliage and upholstery where suitable. The fitting is
  bundled geometry. Reuse from source requires checking its pivots and AO.

Reopen the [Firaxis shelf](../../tools/blender/csc_model/references/README.md)
at `Desktop/Codex/CSC-Reference-Browser-20261219/shelf/renders`. These are
Worked clay and paint studies with separate Pantry B and N inspections.
The images fit each subject independently. Top Z is in model units.

| Reference | Folder and top Z | Use |
|---|---|---|
| DIS_COM_Market | b2632f829f/005, 82.6 | Two large rolls advertise volume. Borrow that scale for a single fitted silhouette. |
| DIS_COM_Shop_B | a797b99098/000, 48.14 | Filler control. A low awning alone reads as retail. Both use DIS_COM_Base, with painted folds and restrained relief. |
| DIS_CMP_Madrasa | 845aa66c50/006, 162.27 | Real shadow through thick openings. DIS_CMP_MDRSA_Base carries the stone joints. Borrow depth only. |
| DIS_CMP_University | 845aa66c50/005, 164.49 | Wings frame an arrival. DIS_CMP_Base paints repeated windows on quiet walls. Reduce this to one return wing. |
| DIS_CTY_Granary_RE | 845aa66c50/002, 129.03 | Renaissance scale control. A pair of conspicuous forms explains an occupation at distance. |

The [paired Blender study](../../tools/art/fashion_house/README.md) retains
the two Café-inspired rear flues. Only the taller right pot smokes during
work. The Service preview moves the right coach onto the road to clear the
mirror, gown and hedge. The left coach keeps its saved transform. Check the
new placement on terrain before promoting it to the saved assembly.
