# Taxes & Politics

Agreed direction from the design interview, 28 December 2026. These are design decisions for the companion mod. The [original proposal](taxes+politics.md) and [commissioning ideas](../../../TaxesPolitics/docs/starter-docs.md) remain background material. See the [glossary](../../../GLOSSARY.md) for shared terms.

## The player's problem

Loyalty puts a brake on unchecked expansion in Civ VI. In Taxes & Politics it should also put a brake on maximising every yield within a city. A tile that offers the best economic return can put rival institutions close enough together to make another site worth considering.

Domestic politics is the central experience. Taxation is the player's main means of negotiating competing interests. Even an empire that levies no taxes must contend with the political consequences of district placement. Political institutions and the player's authority should evolve through history.

## What belongs to the treasury

Taxes & Politics requires Civ Supply Chains. This lets the player govern the same economic relationships they created through placement and trade. Supporting a standalone economy would require a second account of who produces, sells and buys goods.

Taxation replaces the [automatic Payment](../../../docs/content/design/transactions.md) on private sales. An untaxed Bakery still earns Production from a Market, and the customer still receives Food. The treasury receives no Gold from that sale. Taxing it leaves both yields intact. Charter fees and ordinary government income remain separate from this decision.

Under Taxes & Politics the Crown pays district maintenance. Private operators cover the upkeep of Quarter buildings. Construction still costs the player Production and the Quarter still occupies a district slot. This keeps untaxed businesses from requiring a permanent operating subsidy.

## Tax policy

The player chooses activities to tax through empire-wide policy cards. The cards can stack. Each should touch a distinct interest of the affected bloc so that a ruler can encourage one activity while drawing revenue from another. A Guild excise on sales within a Quarter, a tax on sales to adjacent customers and an export duty are candidate examples. Transaction taxes scale with the underlying CSC Payment.

The political cost scales with the Gold collected. A policy that raises more revenue from the same number of transactions places a greater burden on the bloc. Keep the relationship simple enough to show before the player adopts the policy. Ordinary taxation imposes a standing cost that a supportive bloc can bear indefinitely. Excessive taxation also accumulates Domestic Grievances. The boundary between the two remains open.

### Tax bases for the Landed Elite and the Church

| Bloc | Proposed policy name | What the policy taxes |
|---|---|---|
| Landed Elite | Land Tax | Worked improvements within Estate influence, once per plot |
| Landed Elite | Agricultural Duties | Each eligible material sale from those worked improvements, scaled by Payment |
| Church | Ecclesiastical Levy | Worked unimproved tiles within Holy Site influence, once per plot |
| Church | Tithes | Religious buildings and followers |

The two land levies draw on different uses of the countryside. A tile's Appeal can affect Church support independently of whether it is worked. The Church can also raise wealth in a dense city through Shrines, Temples, Worship buildings and followers. The precise follower counts, rates and policy names remain open.

Review the number of Economic slots in every government against the range of tax policies and the ordinary policies they would displace. Additional slots could give players room to combine taxes, but they would also accommodate ordinary economic policies. No slot changes have been agreed.

## Soft claims on land

Buying a plot brings it into the empire on the same terms as cultural expansion. Apply all relevant local claims immediately. Two otherwise identical plots have the same political and tax consequences regardless of acquisition history.

Estates exert influence within three tiles and Holy Sites within two, including across city boundaries within the same civilisation. The plot's characteristics and current use determine which interests apply. Farms, Pastures, Mines, Quarries and Plantations are natural interests of the Landed Elite. The Church values appealing open land, Woods, Rainforest and Natural Wonders. Guilds welcome urban development. These examples guide the detailed rules still to come.

Conflicting claims can persist indefinitely. The player chooses how to use the land and lives with the political consequences. The game needs no domestic title for each plot, priority by construction date, distance tie-breaker or inherited record of previous holdings. After conquest the surviving institutions and landscape supply the local interests. Domestic Grievances can preserve the political consequences of past actions.

Show players which blocs care about a plot and how a proposed change affects each one. District construction that displaces an established interest should offer compensation. How to handle competing claims when compensating blocs remains open.

### A river valley shared by an Estate and a Holy Site

An appealing, unimproved Wheat tile can satisfy the Church. Building an ordinary Farm removes this benefit without an additional Church penalty. The Farm pleases the Landed Elite even while unworked. Both preservation and cultivation can be reasonable. The player should sometimes have to choose a side.

### Work, sales and overlapping claims

An improvement has political value even without an assigned citizen. Only a worked plot yields income to the seller or generates plot-based tax revenue. Commercial activity increases the influence of the Landed Elite. Use four recognisable levels of political weight, in ascending order, for ordinary improvements, improved Luxury or Strategic resources, Industries and Corporations. The amounts remain open.

When no applicable economic claim exists, the Crown receives the CSC Payment on a worked plot's material sales automatically. A Farm within Holy Site influence but beyond every Estate qualifies because the Church's land levy covers only unimproved tiles. Buying the plot makes no difference. A sale that pays the Crown directly cannot also generate Agricultural Duties.

Two Estates can both benefit politically from one Farm. Each distinct [sale to a Mill](../../../docs/content/quarters/bakers.md) contributes its own Payment. A worked ordinary Wheat Farm supplying two eligible Mills generates two sales worth 1 Gold each, even if both Estates have a claim. A third Estate would add no sales. Without a worker the Farm earns no plot income, while the Mills can still receive their inputs.

Land Tax and Agricultural Duties can stack. At an illustrative 1 Gold per worked improvement and the full ordinary Payment per sale, the Farm above yields 1 Gold in Land Tax and 2 Gold in Agricultural Duties. Total revenue is 3 Gold regardless of how many Estates are in range.

## Political support and influence

Players can cultivate support to make heavier taxation politically viable. Preserving appealing countryside around a Holy Site might earn enough Church support to sustain an ecclesiastical tax.

Rival institutions can resent proximity even when they benefit from trading with one another. A Tailors' Quarter beside a Holy Site can cause friction. Supplying the Temple and establishing a Sacristan can offset that friction. This gives the player a reason to finish a chain after making a contentious placement.

Economic development increases a bloc's influence. A city with flourishing Quarters, customers, specialists and exports offers more taxable activity and gives the Guilds greater political weight than a city that has just opened its first Mill. How to measure that influence remains open.

## City Loyalty and individual opposition

The blocs' combined support contributes to city Loyalty. Each bloc can also impose consequences specific to its interests. For example, Guild support of +8 and Church support of +4 can outweigh opposition of −10 from the Landed Elite while leaving the player with a serious local dispute. These figures illustrate the distinction and carry no tuning commitment.

Political discontent has graduated consequences of its own, modelled on the way Amenities affect a city. Even a capital at full Loyalty with a positive trend must feel opposition. Amenities can influence the situation, but supplying luxuries alone cannot settle every political dispute.

## What survives a change of policy

Structural discontent tracks current conditions. An Estate resents urban encroachment while the offending district remains nearby. A Domestic Grievance records past treatment. Repealing an excessive tax removes the current burden immediately, while resentment from past collection fades over time.

A supportive bloc can offer benefits beyond Loyalty. Keep these smaller than the corresponding risks of opposition so that cultivating support remains a political choice. Rulers can also curtail a bloc's influence at an economic cost and in the face of resistance. Show these interests through the map, buildings, policies and trade. Leave petitions and event prompts out of the initial design.

## Who holds a grievance?

Structural discontent stays local. A Domestic Grievance can extend across cities when a ruler attacks a shared interest. An Estate can object to a neighbouring district while the Landed Elite across the empire can oppose the loss of hereditary privileges.

- **Guilds.** Each Quarter contributes to one local Guilds bloc. A player with Bakers and Tailors in the same city sees their contributions to a single political position. Eight industries would make eight separate factions too cumbersome.
- **Landed Elite.** Estates represent local landed interests.
- **Church.** Holy Sites represent local religious institutions even when the ruler has founded no religion. The preferred direction is greater Church support in cities where the ruler's own founded religion is the majority. The size of that benefit and its interaction with existing religious Loyalty remain open.
- **Organised Labour.** Amenities represent popular satisfaction before workers organise as a political bloc. The Industrial Era is the intended point of emergence. The conditions for its appearance remain open.

## Legitimacy and diplomacy

Legitimacy measures how widely the ruler's authority is accepted across the empire. Two rulers can command full Loyalty in every city while enjoying very different levels of political support. Governors can help a ruler retain control even as opposition grows.

Measure the proportion of support across the empire, weighting cities by population and blocs by political influence. Three cities with broad support should outrank twenty with middling support, all else equal. Adding more cities with the same mix of interests and support should leave the rating unchanged.

Legitimacy modifies the current government's contribution to Diplomatic Favor per turn. Income from alliances, suzerainty and other independent sources stays intact. Players spend Favor in the World Congress and retain their Legitimacy rating. For the initial design, its effects stay international. Feeding the rating back into domestic support or Loyalty could make a political crisis self-reinforcing. The rating bands and multipliers remain open.

Foreign policy can affect domestic support through a few consequential actions with clear, predictable effects. The specific actions remain open.

## Government and constituency

Each government draws its Legitimacy primarily from particular interests. A Theocracy with strong Church backing can remain legitimate despite hostile Guilds. Those Guilds still affect local economic conditions and city Loyalty. Players may adopt a government whose natural constituency is absent, at a substantial disadvantage to Legitimacy.

Changing government can alter both whose support counts and how the blocs themselves feel. Reserve strong reactions for material changes in privileges. A reform can partially relieve Domestic Grievances that it addresses. Unrelated grievances survive. For example, adopting Merchant Republic could help reconcile Guilds whose rights it restores while provoking resistance from displaced landowners.

### Working constituency examples

The principle is settled. These examples remain provisional pending review of the individual governments, their weights and the Future Era.

| Government | Primary constituency | Secondary constituency |
|---|---|---|
| Chiefdom | General population | Church |
| Autocracy | Landed Elite | Church |
| Oligarchy | Landed Elite | Guilds |
| Classical Republic | Guilds | General population |
| Monarchy | Landed Elite | Church |
| Theocracy | Church | Landed Elite |
| Merchant Republic | Guilds | Landed Elite |
| Fascism | General population | Landed Elite |
| Communism | Organised Labour | General population |
| Democracy | General population | Guilds |

## Historical comparisons

- **Guilds.** [London's livery companies](https://www.cityoflondon.gov.uk/about-us/law-historic-governance/livery-companies) exercised authority within the City. [Chinese guilds](https://www.cambridge.org/core/journals/international-review-of-social-history/article/chinese-guilds-from-the-seventeenth-to-the-twentieth-centuries-an-overview/61A96EB7FF67CE0BE8073C36DDB049CD) also organised around common places of origin. A local craft guild fits a Quarter, though trade could link people across cities.
- **Landed Elite.** [Manorial courts](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/manors) handled the affairs of individual estates. [English barons acting together in 1215](https://www.parliament.uk/about/living-heritage/evolutionofparliament/2015-parliament-in-the-making/get-involved1/2015-banners-exhibition/ruth-ewan/1215-magna-carta-gallery/) challenged royal taxation. Local land disputes and common privileges have different constituencies.
- **Church.** [Diocesan government](https://www.cambridge.org/core/books/abs/bishops-and-reform-in-the-english-church-15201559/introduction/0705465037E9EABFDFFE8F05A6986742) gave bishops local authority. [The interdict over England](https://www.cambridge.org/core/books/abs/history-of-the-abbey-of-bury-st-edmunds-11821256/vacancy-121115-and-election-of-hugh-of-northwold/C0143A909B510C14C70B2F90946D6EBD) illustrates how a religious institution could also act across a realm. These examples leave open how to represent several religions within one civilisation.
