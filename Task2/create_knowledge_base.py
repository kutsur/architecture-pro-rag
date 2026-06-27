#!/usr/bin/env python3
"""
create_knowledge_base.py — generates the "Chronicles of Vorynthia" knowledge base.

Original source universe: Game of Thrones / A Song of Ice and Fire (George R.R. Martin).
All key terms have been replaced with fictional equivalents.
See terms_map.json for the full substitution mapping.

Run from Task2/ directory:
    python create_knowledge_base.py
"""

import json
from pathlib import Path

# ---------------------------------------------------------------------------
# Document content — already written with replaced terms
# ---------------------------------------------------------------------------

DOCS: dict[str, str] = {

    # ── CHARACTERS ──────────────────────────────────────────────────────────

    "characters/kael_voss.md": """\
# Kael Voss

Kael Voss was raised as the bastard son of Lord Aldric Vraan of Frostholm,
growing up alongside the trueborn children of House Vraan in the Highlands.
From childhood he showed uncommon skill with a blade and an unusual bond with
his Ironhound companion, Ghost — a pale beast far larger than any normal
Ironhound and seemingly immune to cold.

At the age of fourteen Kael joined the Veil Guard, the ancient brotherhood
charged with defending Vorynthia from whatever threats lurked beyond the Veil.
His natural ability and refusal to bend rules made him both respected and
resented. He rose to become the youngest Lord Commander in three centuries,
largely because he was the first officer to take the threat of the Pale Ones
seriously when his peers dismissed it as legend.

The truth of Kael's birth was a closely guarded secret. He was in fact the
legitimate son of Prince Raen Drakmor and Lyanna Vraan, giving him a stronger
claim to the Shard Throne than any living rival under the name Aegor Drakmor.

After forging an uneasy alliance with the Wildborne clans beyond the Veil,
Kael was betrayed and stabbed by members of his own order. He was later
resurrected through a ritual performed by the Flamecaller sorceress Melara.
He subsequently joined forces with Sera Drakmor to fight both the war for the
Shard Throne and the existential threat of the Great Cold.

Kael's defining trait was a rigid sense of duty inherited from his Vraan
upbringing — a quality that earned him loyalty and enemies in equal measure.
""",

    "characters/sera_drakmor.md": """\
# Sera Drakmor

Sera Drakmor — known as the Ashwyrm Queen, the Breaker of Chains, and the
Mother of Fire — was the last acknowledged member of House Drakmor after the
downfall of her father, the Mad Lord Aeran Drakmor. Born during a violent
storm on the island of Ashenmere, she spent her formative years in exile
across Terrath, entirely dependent on the whims of her older brother Viserran.

Her fortunes changed when Viserran sold her hand in marriage to Khal Durgon,
supreme chieftain of the Karaveth horsemen. Rather than remain a passive
prize, Sera immersed herself in Karaveth culture and earned genuine authority
within the khalasar. After Durgon's death she gathered his followers and
began her campaign to reclaim the Shard Throne.

Her most extraordinary assets were three Ashwyrms — great winged fire-beasts
believed extinct for over a century. Named Dranax, Raekar, and Velarys, they
hatched from stone-cold eggs in a funeral pyre and bonded solely with Sera.
These creatures made her militarily unmatched but also constantly endangered
her, as rivals sought to capture or destroy them.

After returning to Vorynthia and defeating the Pale Ones alongside Kael Voss,
Sera's judgment became increasingly erratic following the deaths of two of her
Ashwyrms and the assassination of her closest advisor. She burned large parts
of Ashenveil with Dranax, a decision that permanently divided her supporters.
""",

    "characters/elric_goldvane.md": """\
# Elric Goldvane

Elric Goldvane was the youngest son of Lord Gorvyn Goldvane, patriarch of
House Goldvane, and widely regarded as the most brilliant mind in Vorynthia
despite — or perhaps because of — being born a dwarf. His family viewed him
as a source of shame; the realm viewed him as indispensable.

He served two monarchs as Hand of the Crown, the highest appointed office in
Vorynthia, and proved exceptionally capable in both roles: managing the
treasury, outmanoeuvring rivals, and keeping Ashenveil functioning during
crises his siblings created. His political instincts were unmatched, though
his fondness for wine and his habit of collecting enemies made his position
perpetually precarious.

Elric was twice tried for crimes he did not commit. During the second trial,
after his champion lost in trial by combat, he confessed sarcastically to
crimes extending back to childhood and demanded the same trial by combat for
his actual sentence — a gambit that bought him time to escape. He later
crossed to Terrath, where he became an advisor to Sera Drakmor.

His relationship with his family was poisoned from birth. His sister Mira
despised him and his father Gorvyn used him as a tool. His brother Daven was
the only family member who showed him consistent affection. Elric eventually
killed Gorvyn after discovering the extent of his father's manipulation.

Despite his cynicism, Elric's decisions consistently favoured stability and
the survival of ordinary people over the ambitions of noble houses.
""",

    "characters/mira_goldvane.md": """\
# Mira Goldvane

Mira Goldvane was the eldest child of Lord Gorvyn Goldvane and twin sister to
Daven Goldvane. As queen consort and later queen regent of Vorynthia, she
wielded enormous political power, though always through proxies and
manipulation rather than formal office.

Her marriage to King Aldren Stonemark was arranged to seal the alliance
between House Goldvane and House Stonemark. The union was personally
miserable for both parties; Aldren drank and hunted, Mira accumulated debts
and plotted. All three of her children were quietly fathered not by Aldren but
by her twin Daven — a secret whose exposure would have been fatal.

Mira's political method was to eliminate threats before they fully formed.
She orchestrated the downfall of Lord Aldric Vraan, who had uncovered the
truth of her children's parentage, and steered the realm toward civil war
rather than accept any constraint on her sons' claims to the Shard Throne.

As queen regent for her son Jorvyn Goldvane, Mira controlled Ashenveil's
Small Council. She survived multiple attempts to remove her from power through
a combination of strategic marriages and targeted violence. Her downfall came
during the Great Sept Burning, when she used Voidfire to destroy the central
temple and all her political enemies gathered inside — an act that caused her
own son to take his life in despair.

Mira died at the hands of her brother Daven, who strangled her after she
ordered the assassination of a woman he loved.
""",

    "characters/daven_goldvane.md": """\
# Daven Goldvane

Daven Goldvane was the eldest son and heir of Lord Gorvyn Goldvane and twin
brother of Mira Goldvane. Known across Vorynthia as the finest swordsman of
his generation, he served as Lord Commander of the Kingsguard — an elite
force of knights sworn to protect the monarch.

For most of his adult life, Daven's reputation rested entirely on his
extraordinary martial skill. His relationship with his twin sister Mira was
the great scandal of the age, kept secret at enormous cost. Their bond drove
many of his decisions, including his unwillingness to press claims or exercise
independent judgment even when doing so might have prevented catastrophe.

His defining transformation came when he was captured by Jaeron Vraan's
forces. He lost his sword hand to a sadistic captor. Stripped of the identity
he had built around fighting, Daven was forced to discover whether anything
remained. What emerged was a man capable of genuine loyalty outside his family
— he saved Brynda Stonefield from a bear pit and protected the innocent in
ways his earlier self would have considered inconvenient.

He returned to Ashenveil changed. He attempted to break from his sister's
influence and to act with more conscience, though he could rarely bring himself
to oppose her directly. He died protecting his queen from the armies that
Sera Drakmor sent to take the city — not because he believed in the cause,
but because he had nowhere left to go.
""",

    "characters/aldric_vraan.md": """\
# Aldric Vraan

Lord Aldric Vraan of Frostholm was the head of House Vraan and Warden of the
Highlands — the most powerful northern lord in Vorynthia. Renowned for his
absolute personal honour and his refusal to engage in deception, he was
exactly the wrong man for the political world of Ashenveil.

Aldric was summoned south after the death of his old friend, King Aldren
Stonemark, to serve as Hand of the Crown. He discovered quickly that the court
operated on secrets, not principles. His investigation into the succession of
the Shard Throne led him to uncover the truth that Mira Goldvane's children
were not Aldren's sons — a finding that made him the most dangerous man in
Ashenveil.

Rather than move immediately against Mira, Aldric attempted to give her an
honourable exit: time to flee with her children. She used that time to have
him arrested. Offered a choice between public confession of treason and death,
Aldric chose confession — not to save himself, but to protect his daughter
Vela, who was being held hostage. He was executed in the plaza of the Great
Sept regardless.

His death ended any possibility of a peaceful resolution to the succession
crisis and triggered the War of Five Lords. Paradoxically, the rigid honour
that made him ineffective as a political operative also made his execution the
single act that unified the North against the crown.

Aldric's legacy was the subject of fierce debate: did his honesty make him
great, or did it make him catastrophically naive?
""",

    "characters/jaeron_vraan.md": """\
# Jaeron Vraan

Jaeron Vraan was the eldest trueborn son of Lord Aldric Vraan and heir to
Frostholm and the Warden of the Highlands title. At nineteen years old,
following his father's execution, he was declared King in the Highlands by
his bannermen — making him one of five claimants to power during the War of
Five Lords.

Jaeron proved a gifted battlefield commander, winning every major engagement
he fought. His tactical brilliance was matched by a political blind spot:
he consistently acted on principle when pragmatism would have served him
better. After breaking his marriage contract with House Frey-Hollows to wed
a healer named Raelys, he forfeited the alliance that gave him passage south.

The consequence was the Scarlet Feast. Lord Walder Greybridge, whose daughter
Jaeron had been pledged to marry, invited Jaeron, his mother Lyse Vraan, and
his core command staff to a feast at his hall under the ancient laws of guest
rights — which guaranteed safety to any person eating under a host's roof.
The Greybridges violated those laws and slaughtered the Vraan leadership in a
single night.

Jaeron died aged twenty, his military campaign intact but his political
foundation destroyed. His story became a cautionary tale in the Highlands:
that honour must be matched with judgment, and that winning battles does not
guarantee winning wars.
""",

    "characters/lyra_vraan.md": """\
# Lyra Vraan

Lyra Vraan was the third child of Lord Aldric Vraan and youngest daughter of
House Vraan. Where her sister Vela was trained for courtly life, Lyra showed
from early childhood a preference for sword practice over needlework — a
preference her father quietly encouraged by arranging training with a master
blade instructor.

After the destruction of House Vraan's leadership, Lyra spent years in
hiding, then as a captive, then as a student of the Shadowbound in the free
city of Silvara. The Shadowbound taught her to abandon identity entirely: to
suppress personality, adopt faces, and kill without hesitation. Lyra learned
the skills but never fully surrendered the self they required her to erase.

She maintained a private list — names of people she intended to kill in
revenge for her family's deaths. Over the following years she methodically
worked through it: Walder Greybridge, who orchestrated the Scarlet Feast;
Melara, whose vision the Flamecaller used against the Vraans; and ultimately
the Pale Sovereign itself.

Lyra's Mindwalker abilities — a latent gift she shared with her brother Bren —
allowed her to briefly inhabit the consciousness of animals, an unsettling
skill she used tactically.

After the Great Cold, she declined to remain in Ashenveil under any monarch,
including her own sister Vela. She departed Vorynthia entirely, sailing west
into unmapped ocean. Whether this represented freedom or an inability to exist
outside of survival and purpose remained an open question.
""",

    "characters/bren_vraan.md": """\
# Bren Vraan

Bren Vraan was the second son of Lord Aldric Vraan. When he was ten years
old, he witnessed Mira Goldvane's secret from a window — and was thrown from
the tower window by Daven Goldvane to silence him. He survived but was
permanently paralysed from the waist down.

Bren's accident awakened powerful Dreamsight abilities — the capacity to see
through the eyes of animals and, in time, to perceive events across great
distances and across time itself. He was guided north by a recurring vision
of a great tree with an ancient face, eventually reaching the cave of the
last Veilseer, a being who had merged with the root network of the world.

The Veilseer's previous host died during an attack by Pale Ones and passed
the accumulated knowledge of centuries directly into Bren. He became the new
Veilseer: simultaneously Bren Vraan and something far older, capable of
perceiving the entire history of Vorynthia as a continuous present.

After the Great Cold, Bren was elected to lead Vorynthia's six kingdoms —
a choice that surprised many, given his youth and apparent detachment. The
argument made on his behalf was that the Veilseer's perspective above
personal ambition made him uniquely qualified, as he had no individual
interest in power for its own sake.

Whether Bren the person still fully existed inside the Veilseer's consciousness
was a philosophical question that he himself declined to answer.
""",

    "characters/theron_tidemark.md": """\
# Theron Tidemark

Theron Tidemark was the youngest son of Lord Balric Tidemark of the Iron
Shore, taken as a ward — effectively a political hostage — by House Vraan
following a failed rebellion by his father. He grew up at Frostholm alongside
the Vraan children, treated well but always aware of his conditional status.

His relationship with Jaeron Vraan was a genuine friendship complicated by
his awareness that one harsh political decision could have him executed. He
overcompensated by performing loyalty constantly and loudly, making himself
useful, making himself likeable, never quite relaxing.

His worst decision came when he betrayed House Vraan during the War of Five
Lords, seizing Frostholm with a small force in an attempt to prove to his
father and himself that he was truly a Tidemark, not an honorary Vraan. The
gambit failed militarily and destroyed him morally: he faked the murder of
two young children to maintain the pretense of control.

He was captured, stripped of his name, and renamed Reek by the man who broke
him. He spent years in psychological captivity, reduced to an instrument of
his captor's will. His eventual escape and recovery of a partial sense of self
became one of the stranger redemption arcs of the War of Five Lords.

At the war's end Theron worked to free the Iron Shore from its oppressors
and was acclaimed its lord — an outcome he never anticipated and was not
certain he deserved.
""",

    "characters/daevos_stonemark.md": """\
# Daevos Stonemark

Daevos Stonemark was the second son of Lord Steffan Stonemark and younger
brother of King Aldren Stonemark. Following Aldren's death, Daevos claimed
the Shard Throne as the rightful heir, citing Vorynthian inheritance law and
his brother's failure to produce legitimate heirs.

Daevos was a hard, humourless man whose personal integrity was beyond
question and whose political instincts were poor. He genuinely believed in
the rule of law and hated compromise, which made him incapable of building
the coalitions necessary for victory. He was militarily competent but
tactically conservative, preferring sieges to open battle.

His greatest liability was his advisor Melara, the Flamecaller sorceress who
had attached herself to his cause and convinced him that her deity had
chosen him as the destined ruler of Vorynthia. Daevos's devotion to the
Flamecaller caused him to make several decisions that cost him supporters:
burning statues of the Sevenfold Accord, sacrificing prisoners in fire
ceremonies, and ultimately burning his own daughter Shela alive as an
offering to win a battle.

Shela's death broke his army's loyalty, and Daevos was killed in the
subsequent engagement by forces from House Stonefield — ironically saved
from a worse fate only because the Flamecaller deserted him for a newer
champion just before the end.
""",

    "characters/melara.md": """\
# Melara

Melara, known as the Red Sorceress, was a priestess of the Flamecaller — the
deity of fire and rebirth worshipped across Terrath. She attached herself to
the cause of Daevos Stonemark, claiming that divine vision had revealed him
as the Promised Warrior destined to end the Great Cold.

Her abilities were genuine and disturbing. She could see images in fire that
proved accurate. She gave birth to a shadow-creature that killed Daevos's
rival claimant Renly Stonemark in a locked room. She resurrected Kael Voss
after his assassination, a feat that even she seemed to find unsettling.

Melara was not cruel by disposition but ruthless by conviction. She believed
completely in the Flamecaller's purpose and treated collateral damage as a
theological inevitability. The burning of Daevos's daughter Shela — a child
she had shown genuine affection for — was the act that finally fractured her
own certainty about whether she was serving a god or manufacturing
justifications for a powerful man's ambitions.

After Daevos's death she disappeared for years, surfacing in Silvara and
then in Frostholm, where she served Kael Voss as counsel and assisted the
Wildborne integration south of the Veil.

She was executed by Lyra Vraan, who had put her name on the list years
earlier and never removed it.
""",

    "characters/jorah_stonefield.md": """\
# Jorah Stonefield

Ser Jorah Stonefield was a knight of House Stonefield, a minor northern house
sworn to House Vraan. He was a capable fighter and a cultured man who had
spent time in Terrath and spoke several of its languages.

He fled Vorynthia after being exposed for selling poachers into slavery —
a practice banned under Lord Aldric Vraan's authority — and eventually came
to serve as an informant for the Ashenveil court, reporting on the movements
of the exiled Drakmor heirs. He transferred his loyalty entirely to Sera
Drakmor before she learned of his original deception.

His feelings for Sera went beyond professional service into something closer
to devotion, which she acknowledged with genuine warmth but never returned
in kind. He served as her advisor, bodyguard, and moral compass for years.

When Sera learned of his early betrayal, she exiled him. He spent years
trying to earn readmission to her service, travelling across three continents,
fighting in pit arenas, and eventually contracting Greyscale — a progressive
skin-hardening disease considered fatal. He was cured by Samuel Ashvale at
the Lorekeepers' Vault through an agonising treatment.

He was killed by the Pale Ones during the Battle of Frostholm, dying in
the service of the woman he had loved from a respectful distance for the
better part of a decade.
""",

    "characters/petyr_shadowthorn.md": """\
# Petyr Shadowthorn

Petyr Shadowthorn, known informally as "the Thorn," was a minor lord who rose
from obscure origins to become one of the most powerful figures in Vorynthia
through a combination of financial genius and a complete willingness to
betray any person at any moment.

He controlled the Crown's finances for years, using the position to build a
network of debt that made the monarchy dependent on him. He also owned a
chain of establishments across Ashenveil that served as intelligence networks
as much as commercial enterprises.

His attachment to Lyse Vraan — Aldric Vraan's wife, whom he had loved since
childhood — motivated several of his most consequential decisions, none of
which benefited Lyse. His deflected obsession then transferred to Vela Vraan,
Lyse's daughter, whom he groomed as a political asset with an unsettling
personal investment.

Shadowthorn arranged the poisoning of Lord Jon Arrenwatch during the War of
Five Lords, framing House Goldvane for the murder, triggering events that led
directly to Aldric Vraan's death. He then sold Vela to House Stonemark,
betrayed Daevos Stonemark to Mira Goldvane, and continued climbing until he
controlled Vela's ancestral lands.

He was killed by Vela Vraan at Frostholm after Bren Vraan produced evidence
of his crimes. He died insisting he had always acted in her interest, which
may have even been partially true.
""",

    # ── LOCATIONS ───────────────────────────────────────────────────────────

    "locations/vorynthia.md": """\
# Vorynthia

Vorynthia is the primary continent in the known world of the Chronicles,
stretching roughly from the Frozen Reaches in the far north to the warm
peninsula of Sunhollow in the south. It is divided into several distinct
regions, each with its own climate, culture, and ruling house.

The continent is bounded to the north by the Veil — a massive structure of
ice and ancient stone that separates the civilised kingdoms from the
Wildborne territories and, beyond them, the domain of the Pale Ones. To
the west lies the Sunset Sea, unexplored. To the east lie the Free Cities
of the eastern coast and, beyond a narrow sea, the vast continent of
Terrath.

Vorynthia contains six major kingdoms that historically operated with
significant autonomy before the Drakmor conquest unified them under a
single Shard Throne. These kingdoms are the Highlands, the Westerlands,
the Riverlands, the Stormlands, the Reach, and the Iron Shore. The Crownlands
around Ashenveil operate under direct crown authority.

The continent is rich in resources: the Highlands produce timber and cattle,
the Westerlands hold vast gold mines, the Reach feeds the continent with
its fertile farmland, the Iron Shore dominates sea trade, and the Crownlands
concentrate administrative and financial power.

Despite unification, old regional identities remain strong. The Highlands
in particular have always considered themselves distinct, governed by a
different code of conduct than the southern kingdoms.
""",

    "locations/frostholm.md": """\
# Frostholm

Frostholm is the ancestral seat of House Vraan and the administrative centre
of the Highlands, located in the northern interior of Vorynthia several days'
ride south of the Veil. The castle is built into and around a natural hot
spring system, which keeps it habitable even in the most brutal Highlands
winters — the steam from the hot springs vents through channels in the stone
and warms entire wings of the fortress.

The castle has stood for eight thousand years, predating the current
political structure of Vorynthia entirely. Its oldest sections are built from
a dark volcanic stone found nowhere else in the region, suggesting the
original builders brought materials from great distances.

Frostholm's Great Hall is famous for its long tables and the enormous hearth
at its northern end, which burns continuously from the first frost of autumn
to the last thaw of spring. The castle's highest tower, the Broken Tower,
collapsed during an earthquake a generation ago and was never fully repaired.

The crypts beneath Frostholm run deep into the bedrock. Every Lord of
Frostholm since the founding of House Vraan is interred there, along with the
stone statues that Highlands tradition holds guard the dead. During the Great
Cold, Bren Vraan's Dreamsight traced a convergence of ancient Root God power
beneath the crypts — suggesting the site was chosen for reasons beyond
defensibility.
""",

    "locations/ashenveil.md": """\
# Ashenveil

Ashenveil is the capital of the Six Kingdoms and the largest city in
Vorynthia, located on a natural bay where the Blackwater Rush meets the sea.
With a population estimated at half a million, it is by a significant margin
the most densely populated place on the continent.

The city occupies a peninsula and spreads inland along the bay shore. It is
divided informally into distinct districts: the Hill, where noble families
maintain townhouses; the harbourfront, which handles the commercial traffic
that makes the city wealthy; Flea Bottom, a dense slum housing the city's
labourers; and Fishmonger's Square, which serves as informal public forum and
execution grounds.

The Ember Citadel dominates the city from a hill at its centre, its walls and
towers constructed from the same fused black stone that gives the city its
name. The Red Keep's great hall houses the Shard Throne.

The city's strategic weakness is its harbour: the mouth of the bay is narrow,
making it defensible but also potentially trappable. The Voidfire chain
stretched across the bay mouth has been used twice in recorded history to
prevent naval assault.

The city was partially destroyed in the final stages of the War of Five Lords,
when Mira Goldvane ignited the Voidfire cache beneath the Great Sept. It was
burned again more extensively when Sera Drakmor attacked with her Ashwyrm
Dranax. Reconstruction occupied the first years of the new reign.
""",

    "locations/the_veil.md": """\
# The Veil

The Veil is a massive structure of ice and ancient stone stretching entirely
across the northern width of Vorynthia, from the Shivering Sea in the east
to the Frozen Shore in the west. It stands roughly two hundred metres tall at
its highest point and has served for eight thousand years as the northern
boundary of the civilised kingdoms.

Its origins are disputed. The official position of the Lorekeepers' Vault
holds that the Veil was constructed at the end of the first Great Cold by a
legendary figure known as Bran the Builder, using techniques now lost. The
Root God traditions suggest it was grown rather than built, drawing on the
same network of ancient power that runs beneath Frostholm.

The Veil is maintained and patrolled by the Veil Guard, whose nineteen
castles (now reduced to three actively staffed) are built against the
southern face at irregular intervals. The surface of the Veil is not uniform
ice: beneath the outer face lies older material, harder and differently
coloured, that resists melting even in summer.

During the Great Cold, the Pale Sovereign drove a section of the Veil down
using reanimated Ashwyrms. The breach at Eastwatch allowed the Pale Ones'
army to enter Vorynthia en masse for the first time in eight thousand years.
The breach was subsequently sealed through means that the Lorekeepers have
declined to fully document.
""",

    "locations/ashenmere.md": """\
# Ashenmere

Ashenmere is a volcanic island fortress located in the narrow sea between
Vorynthia and Terrath, and the ancestral seat of House Drakmor from before
the Drakmor conquest of Vorynthia. The island is geologically active: its
interior contains lava fields, and the stone of the fortress itself was
quarried from volcanic deposits, giving it the distinctive black appearance
common to all Drakmor holdings.

The castle is built partially into the cliffs above the island's only harbour.
Its towers are connected by a series of walkways and bridges that become
treacherous in bad weather. The island's inner courtyard, called the
Dragonsteel Pit, was where House Drakmor's Ashwyrms historically roosted —
the heat from the volcanic ground beneath kept the pit warm even in winter.

Ashenmere served as Sera Drakmor's primary base during her initial return to
Vorynthian waters. She used its harbour to receive Vorynthian lords who came
to offer allegiance, and its dungeons to hold those who refused. The castle
also contained a chamber called the Painted Table: a massive stone table
carved in the shape of Vorynthia, with ports for positioning markers during
strategic planning.

The island was nearly indefensible against naval attack from multiple
directions, which is why Sera ultimately abandoned it as her primary base
once she moved operations to the mainland.
""",

    "locations/silvara.md": """\
# Silvara

Silvara is the wealthiest and most powerful of the Free Cities on Terrath's
western coast. It is built on a lagoon and accessed entirely by water, with
no roads connecting it to the mainland — all transport within the city is by
canal. Its wealth derives from its position as a banking and trade hub, its
fleet of fighting ships, and its Iron Bank, which finances rulers across both
continents.

The Iron Bank of Silvara is the largest financial institution in the known
world. It has a policy of always collecting its debts — if a government
defaults, the bank finances that government's enemies. This policy has
outlasted dozens of individual rulers.

Silvara is also home to the Shadowbound, the guild of assassins who train
their members to surrender individual identity entirely and serve the Many-
Faced deity. The Shadowbound maintain the House of Black and White within
Silvara, which serves simultaneously as a temple and a training facility.
They accept commissions against high-profile targets and require payment in
forms other than currency.

Lyra Vraan spent approximately two years training with the Shadowbound after
fleeing Harrenhal. She learned to change her appearance, to move without
being tracked, and to kill cleanly. She declined the final step of full
identity erasure, which placed her in conflict with the guild and eventually
forced her departure.

The city is governed by a council of magisters elected by its wealthy
merchant class.
""",

    "locations/goldspire.md": """\
# Goldspire

Goldspire is the seat of House Goldvane, carved into the cliffs of the
western coast of Vorynthia overlooking the Sunset Sea. It is built primarily
underground, with most of its chambers, storage, and defensive positions
located inside the rock of the cliff itself rather than in surface structures.

The fortress's primary distinction is its gold. House Goldvane's wealth
derives from the greatest gold mines in Vorynthia, the majority of which
run beneath Goldspire itself. The upper levels of the fortress sit above
active mine shafts; the background sound of distant digging is audible
in some interior chambers at all hours.

Despite its wealth, Goldspire was always politically marginal until the
Goldvane marriage into the royal line. It was well-garrisoned and nearly
impossible to assault frontally, but its isolation on the western coast
meant it played little role in continental politics before the Stonemark
dynasty.

The fortress has a sewer system that opens into the sea — a detail that
became significant when Elric Goldvane, after his conviction for murder,
escaped through the sewers rather than waiting for execution. The body of
Lord Gorvyn Goldvane was found in a privy chamber connected to the same
system.
""",

    "locations/old_drakmar.md": """\
# Old Drakmar

Old Drakmar was the greatest civilisation in the history of the known world
before its destruction approximately four centuries before the events of the
Chronicles. Located across a peninsula in central Terrath, it was a society
built on dragonlord technology: the ability to bond with and command Ashwyrms
gave the Drakmar families unmatched military and economic power.

At its height, Old Drakmar controlled a dozen subject cities across Terrath
and conducted trade as far as the eastern deserts. Its architecture was
characterised by fused dragonstone — a technique using Ashwyrm fire to melt
and fuse stone into monolithic structures without mortar joints. Several of
these structures survive in Vorynthia, including Frostholm's oldest sections
and the Ember Citadel in Ashenveil.

The Doom of Drakmar was catastrophic and rapid. Within a single generation,
the peninsula was destroyed by volcanic activity, magical catastrophe, or
both — the records disagree and the peninsula itself is now uninhabitable.
Most of the forty dragonlord families perished. House Drakmor survived because
they had already relocated to Ashenmere.

The Lorekeepers dispute the exact cause of the Doom. The most widely accepted
account involves a sorcerous experiment gone wrong; others suggest deliberate
sabotage by rival families. The Shadowbound of Silvara claim to possess
records from the period but decline to share them.
""",

    # ── FACTIONS ────────────────────────────────────────────────────────────

    "factions/house_vraan.md": """\
# House Vraan

House Vraan is the ruling house of the Highlands and the most powerful noble
family in northern Vorynthia. Their seat is Frostholm. Their maxim is "Our
Roots Run Deep" — a reference both to the deep forest of the Highlands and
to the Root God traditions the family quietly maintains alongside the official
Sevenfold Accord.

The Vraan sigil is a grey Ironhound on a field of white, symbolising the
loyalty and endurance the house expects of itself and its bannermen.

House Vraan's authority over the Highlands is ancient and largely uncontested.
Their bannermen — House Stonefield, House Ashvale, House Flint, and others —
have been loyal across generations. The Highlands under Vraan governance
operates more collectively than the southern kingdoms: major decisions involve
the lords of the region, and the Warden of the Highlands title comes with
explicit obligations to defend all northern families, not merely their own.

The house's weakness is the same as its strength: its members take honour
seriously. This makes them reliable allies and predictable enemies, but
occasionally catastrophically bad politicians in environments where deception
is the primary currency.

The family was nearly exterminated during the War of Five Lords. Aldric Vraan
was executed, Jaeron Vraan killed at the Scarlet Feast, Lyse Vraan killed with
him, and Frostholm occupied. The surviving children — Lyra, Bren, Vela, and
Kael — eventually reclaimed the castle and rebuilt the house's authority.
""",

    "factions/house_goldvane.md": """\
# House Goldvane

House Goldvane is the ruling house of the Westerlands and the wealthiest
noble family in Vorynthia. Their seat is Goldspire. Their maxim is "Hear My
Roar," which is less a description than an instruction.

The Goldvane sigil is a golden lion on a crimson field — chosen centuries ago
by an ancestor who reportedly killed a lion in single combat and found the
story useful for establishing reputation.

The house's power rests on its gold mines, which have funded the Crown's
operations for generations. The Goldvanes are aware that money creates the
reality that armies merely enforce, and they have governed accordingly:
acquiring debts owed to them rather than military obligations.

Lord Gorvyn Goldvane was the dominant political figure of his generation —
cold, strategic, and entirely lacking in sentimentality. He used his children
as instruments: Mira to capture the throne through marriage, Daven to guard
it, and Elric to administer it while being denied any credit. His management
of the family was effective until the children began acting independently.

After Gorvyn's death and the subsequent collapse of Mira's regency, House
Goldvane's political position deteriorated rapidly. Elric Goldvane, working
as an advisor to Sera Drakmor, negotiated a conditional peace that preserved
the house's lands and titles in exchange for loyalty to the new regime —
widely considered the best outcome available given the circumstances.
""",

    "factions/house_drakmor.md": """\
# House Drakmor

House Drakmor was the last surviving dragonlord family of Old Drakmar and
the ruling dynasty of Vorynthia for approximately three centuries following
the Drakmor Conquest. Their ancestral seat is Ashenmere; their maxim is
"Fire and Blood."

The Drakmor sigil is a three-headed Ashwyrm on a field of black and red.
The three heads represent the three Ashwyrms ridden by Aegon Drakmor and his
sisters during the Conquest of Vorynthia — a campaign that unified six
warring kingdoms in less than three years through a combination of
overwhelming military force and calculated clemency.

The dynasty produced rulers ranging from exceptional to catastrophically mad
over its three centuries. The instability appears related to the family's
practice of close-kin marriage, maintained to preserve their rare ability
to bond with Ashwyrms. The last king, Aeran the Mad, burned his own lords,
relatives, and eventually large sections of Ashenveil before being killed
by Daven Goldvane, his own sworn protector.

Sera Drakmor restored the house's claim after nearly two decades of exile.
Her success in hatching three new Ashwyrms — the first born in over a century
— gave her a claim to legitimacy that transcended mere inheritance.

The house's maxim proved accurate in ways its originators probably did not
intend: fire and blood described both its method of conquest and the price
the family paid to hold power.
""",

    "factions/house_stonemark.md": """\
# House Stonemark

House Stonemark is the ruling house of the Stormlands, a coastal region of
Vorynthia subject to severe weather from the Sunset Sea. Their seat is
Stonemark Keep, a fortress that has been damaged by storms so many times that
its current form incorporates material from at least six distinct rebuilding
campaigns. Their maxim is "Ours Is The Fury" — a reference to the storms.

The Stonemark sigil is a crowned black stag on a field of gold.

House Stonemark produced two kings in successive generations. Aldren
Stonemark became king through Robert's Uprising, having personally killed
the last Drakmor king's heir in single combat. His reign was long and
increasingly passive: he lost interest in governance and spent his final
years hunting and drinking.

His death triggered the succession crisis at the centre of the War of Five
Lords. Three Stonemark claimants contested the throne simultaneously:
Aldren's official heir Jorvyn (actually a Goldvane); his brother Daevos;
and his younger brother Renly, who had the largest army and the least legal
claim. Renly was killed by a shadow-creature. Daevos was defeated at battle.
Jorvyn ruled briefly under his mother's regency.

By the end of the war, House Stonemark's direct line was effectively
extinguished, and the house itself was reduced to a regional power.
""",

    "factions/house_verdas.md": """\
# House Verdas

House Verdas is the ruling house of the Reach — the most fertile and
agriculturally productive region of Vorynthia. Their seat is Verdas Court,
a palace rather than a fortress, reflecting the Reach's distance from
historical conflict. Their maxim is "Growing Strong."

The Verdas sigil is a golden rose on a field of green. The Reach's wealth
comes from its farmland, which feeds a significant portion of the continent,
and from the flower trade, which supplies perfumes, dyes, and medicinal
compounds across Vorynthia and beyond.

House Verdas historically preferred alliance-building over military
confrontation, a strategy that left them wealthy and influential but
occasionally without strong allies when conflict became unavoidable.

Lady Olenna Verdas, the family matriarch during the War of Five Lords, was
widely considered one of the most politically perceptive people of her
generation. She quietly arranged the assassination of Jorvyn Goldvane at his
own wedding feast, having determined he was dangerous to her granddaughter
Margaela, who had been promised to him in marriage.

The house was effectively destroyed when Mira Goldvane used Voidfire to burn
the Great Sept, killing most of the Verdas family leadership who were present
for a hearing. Lady Olenna survived only because she had not yet arrived.
She subsequently met with Elric Goldvane and informed him that she was
responsible for Jorvyn's death, and that she wished him to know that before
she died.
""",

    "factions/house_tidemark.md": """\
# House Tidemark

House Tidemark rules the Iron Shore — a cluster of cold, rocky islands off
the western coast of Vorynthia. Their seat is Tidemark Isle. Their maxim is
"We Do Not Sow" — a statement of identity as much as description, since the
Iron Shore's poor soil makes agriculture nearly impossible.

The Tidemark sigil is a golden kraken on a black field. The Iron Shore's
economy is built on reaving: raiding coastal settlements, demanding tribute
from passing ships, and extracting iron ore from their islands' deposits.

The Tidemarks are culturally distinct from mainland Vorynthia. They practice
the Old Way, which dictates that a lord earns land through conquest rather
than inheritance, worship the Drowned God (a deity distinct from both the
Flamecaller and the Sevenfold Accord), and maintain a fleet-based military
tradition that makes them exceptional naval fighters.

Lord Balric Tidemark launched a failed rebellion against the Crown that ended
with the Iron Shore's submission and his youngest son Theron taken as a ward
by House Vraan. The house subsequently maintained loyalty through the early
stages of the War of Five Lords before Theron's seizure of Frostholm broke
the alliance.

After the war, the Iron Shore was occupied by House Stonefield until Theron
Tidemark's return. The house's current status is nominally loyal to the new
regime while remaining culturally separate from mainstream Vorynthian politics.
""",

    "factions/veil_guard.md": """\
# The Veil Guard

The Veil Guard is an ancient military order sworn to defend Vorynthia from
threats beyond the Veil. Founded approximately eight thousand years ago at
the conclusion of the first Great Cold, it predates the Shard Throne, the
Drakmor Conquest, and most of the current noble houses.

Members of the Veil Guard take a lifetime oath that supersedes all prior
obligations: they renounce family names, inheritance claims, and allegiances
to any house or monarch. In return, they receive lifetime quarters in one of
the order's castles, regular provisions, and an institutional identity. The
oath was designed to ensure the Veil Guard could not be used as a political
instrument by any single faction.

The order once maintained nineteen castles along the southern face of the Veil
with a combined garrison of several thousand men. By the period of the
Chronicles, the Guard had deteriorated to three active castles staffed by a
few hundred men combined, recruited primarily from criminals offered a choice
between the Wall and execution.

The Guard's authority to recruit from prisons was matched by its near-total
political isolation — no southern lord considered it a relevant institution
until Kael Voss demonstrated that the Pale Ones were genuinely mobilising.
Even then, the Veil Guard's appeals for reinforcement were largely ignored.

Kael Voss served as Lord Commander. His controversial decision to allow
Wildborne through the Veil to fight against the Pale Ones divided the order
and ultimately led to his assassination by members of his own command.
""",

    "factions/karaveth.md": """\
# The Karaveth

The Karaveth are a nomadic people of Terrath who inhabit the vast open plains
known as the Karaveth Sea. They are organised into khalasars — large war
bands each commanded by a khal, whose authority is total and whose position
is held only as long as he can physically defend it.

Karaveth culture places absolute value on strength, horsemanship, and
directness. They have no written language; their history and law exist in oral
tradition. They do not use currency — wealth is measured in horses, weapons,
and followers. Settled people, from a Karaveth perspective, are people who
have accepted confinement: a condition the Karaveth find philosophically
incomprehensible.

Their military effectiveness rests on mobility. A Karaveth khalasar can cover
ground that would take a conventional army weeks in a matter of days, and
can disperse and reform in ways that fixed-position defenders cannot counter.

Sera Drakmor's integration with the Karaveth was exceptional. She learned
their language, adopted their customs, and earned the title Khaleesi through
marriage to Khal Durgon. After Durgon's death she was the first outsider to
hold authority in her own right within a khalasar, rather than through a
male guardian.

The Karaveth forces she brought to Vorynthia were the largest khalasar ever
to cross the narrow sea. Their impact on the War of Five Lords' final phase
was decisive. Following the war, the Karaveth soldiers were promised land in
exchange for settling — a concept most of them found deeply uncomfortable.
""",

    "factions/pale_ones.md": """\
# The Pale Ones

The Pale Ones — also called Frostborn, the Others, or simply the Cold — are
ancient beings of unclear origin who inhabit the far north beyond the Veil.
They are humanoid in shape but not human in any meaningful sense: their
bodies are formed of ice and cold magic, they cannot be killed by conventional
weapons, and they can raise human corpses as wights — reanimated soldiers
that retain no will of their own but fight without fatigue or fear.

The Pale Ones command absolute cold. Their approach drops temperatures
precipitously; their touch kills; the ground freezes beneath them. Their
wight army grows with every person killed in their path, since their dead
automatically rise to serve unless burned or killed with dusksteel or
Dragonglass — a volcanic material found primarily in ancient deposits beneath
Ashenmere and in caches maintained by the Veil Guard.

The Pale Sovereign is the ruler of the Pale Ones, distinguishable by greater
size and apparent intelligence. It was the Pale Sovereign that destroyed the
Veil at Eastwatch using a reanimated Ashwyrm, and the Pale Sovereign that
directed the assault on Frostholm.

The Pale Ones were defeated in the Battle of Frostholm when Lyra Vraan killed
the Pale Sovereign using a dusksteel blade. With the Sovereign's death, all
wights simultaneously collapsed and all active Pale Ones went inert.

Their origin, purpose, and whether they can return remain unanswered questions
in every surviving account of the Great Cold.
""",

    # ── CONCEPTS & TECHNOLOGY ────────────────────────────────────────────────

    "concepts/ashwyrms.md": """\
# Ashwyrms

Ashwyrms are large winged reptilian creatures capable of projecting streams
of superheated fire. They were the primary military asset of the dragonlord
families of Old Drakmar and later of House Drakmor in Vorynthia. At the height
of the Drakmor dynasty, dozens of Ashwyrms lived in the Dragonsteel Pit
beneath Ashenmere and in the Dragonpit of Ashenveil.

The last Ashwyrms died approximately a century before the events of the
Chronicles, their decline attributed variously to confinement, the extinction
of dragonlord families who could bond with them, and deliberate poisoning.
The eggs left behind were assumed to be stone-cold and inert.

Sera Drakmor hatched three Ashwyrms from ancient eggs: Dranax (the largest),
Raekar (the fastest), and Velarys (the most aggressive). Their hatching in
a funeral pyre in Terrath was the first Ashwyrm birth in over a century and
fundamentally altered the political landscape of the known world.

Adult Ashwyrms are effectively impervious to conventional weapons. Arrows,
swords, and siege weapons cannot penetrate their scales in vital areas. They
can be killed by ballista bolts through the eye or throat, or by other
Ashwyrms. The Pale Sovereign killed Velarys with an enormous spear of ice.
Raekar was shot down by the Night's Arrow ballista designed by the Golden
Company engineers for that purpose.

Dranax survived the events of the Chronicles. His eventual fate is unknown.
""",

    "concepts/dusksteel.md": """\
# Dusksteel

Dusksteel is a metal alloy produced using techniques known only to the
smiths of Old Drakmar and now believed lost. It is characterised by a
distinctive rippled pattern in the blade, a dark sheen that shifts colour
in different lights, and a hardness that allows it to maintain an edge
indefinitely without resharpening.

Its most significant property is its effectiveness against the Pale Ones.
Conventional weapons pass through Pale Ones as though striking smoke; dusksteel
wounds and kills them. The reason for this is unknown. The Lorekeepers' most
credible hypothesis involves the ancient magic woven into the metal during
its creation interacting adversely with the cold magic that animates the
Pale Ones.

Fewer than two hundred dusksteel weapons are known to exist in Vorynthia.
Known pieces include: Kael Voss's sword Lightbringer; Elric Goldvane's
dagger Sorrow; and the ancestral blade of House Stonefield. The Veil Guard
maintains a cache of dusksteel arrowheads at Castle Black specifically for
use against Pale Ones.

Several smiths have attempted to rediscover the forging technique over the
centuries, all without success. The Lorekeepers at the Vault maintain that
the technique requires both specific knowledge and an Ashwyrm's fire at a
precise temperature — a combination unavailable since the last Ashwyrms died.

During the Great Cold, Kael Voss's blade was the primary weapon used against
the Pale Ones. After his death and resurrection, he claimed the sword felt
different — heavier — without being able to specify why.
""",

    "concepts/voidfire.md": """\
# Voidfire

Voidfire is a highly flammable alchemical substance produced by the Guild of
Alchemists in Ashenveil. It is distinguished from ordinary fire by its colour
(bright green), its adhesive properties (it sticks to virtually any surface
including water), and its extreme difficulty to extinguish — it cannot be
smothered and water causes it to spread rather than suppressing it.

The Guild of Alchemists has produced Voidfire for centuries, initially for
military naval use. Its primary application in battle was to set enemy ships
alight with substances that could not be extinguished at sea. The Battle of
Ashenveil Bay, where Daevos Stonemark's fleet was destroyed, was won largely
through Voidfire deployed in a chain stretched across the bay mouth.

The Guild maintains large underground caches of Voidfire beneath Ashenveil,
initially for military contingency purposes. The location of these caches was
known to only a small number of crown officials.

Mira Goldvane discovered the cache locations through her network of informants
and used the substance to destroy the Great Sept of Baelor along with most
of her political enemies. The resulting fire spread beyond the intended area
and burned several surrounding districts before being contained.

The incident triggered an investigation into the Guild's remaining Voidfire
stores and a Crown decision to dispose of most of them, though "dispose of"
in this context raised its own questions about method and location.
""",

    "concepts/shard_throne.md": """\
# The Shard Throne

The Shard Throne is the seat of the monarch of the Six Kingdoms of Vorynthia,
located in the Great Hall of the Ember Citadel in Ashenveil. It was
constructed by Aegon Drakmor following the Drakmor Conquest, using the
melted and fused swords of the lords who had opposed him — approximately
eleven hundred blades according to contemporary accounts, though later
estimates suggest closer to two hundred.

The Throne is not comfortable. This was deliberate: Aegon Drakmor reportedly
said that a king should not be comfortable on his throne. The seat is
surrounded by jutting blade fragments at various angles, and multiple monarchs
over the centuries have suffered cuts from inadvertent contact with projecting
steel. At least two kings are recorded to have died of infections from Throne-
related wounds.

The Throne has immense symbolic significance. Controlling the Shard Throne
meant controlling the legitimacy of governance across Vorynthia; holding the
city of Ashenveil without the Throne was not sufficient to claim kingship.
This symbolism drove multiple military campaigns during the War of Five Lords.

The Throne was ultimately occupied by Bren Vraan following the defeat of
the Pale Ones, elected by a council of regional lords and representatives
of the major cities. His election was technically the first instance since
the Drakmor Conquest of the monarchy being granted by consensus rather than
claimed by force.
""",

    # ── EVENTS ──────────────────────────────────────────────────────────────

    "events/war_of_five_lords.md": """\
# The War of Five Lords

The War of Five Lords was the civil war that consumed Vorynthia for
approximately two years following the death of King Aldren Stonemark.
It takes its name from the five claimants to the Shard Throne who maintained
independent armed forces simultaneously at the conflict's peak.

The five claimants were:
- Jorvyn Goldvane (technically Stonemark), Aldren's official heir, managed
  by his mother Mira Goldvane as regent from Ashenveil.
- Daevos Stonemark, Aldren's brother, claiming the throne through male-line
  inheritance and the support of the Flamecaller faith.
- Renly Stonemark, Aldren's younger brother, commanding the largest army
  through his alliance with House Verdas.
- Jaeron Vraan, declared King in the Highlands by his bannermen after his
  father's execution.
- Balon Tidemark, Lord of the Iron Shore, claiming independence for his
  islands rather than the Shard Throne itself.

The war was characterised by shifting alliances, multiple betrayals, and a
high casualty rate among claimants themselves: Renly was killed by a shadow-
creature, Jaeron was killed at the Scarlet Feast, Balon Tidemark died in a
fall from a bridge during a storm, and Daevos was defeated in battle.

Jorvyn was poisoned at his own wedding. Mira continued as de facto ruler
until she destroyed herself through the Voidfire incident.

The war concluded not through a decisive military victory but through the
arrival of Sera Drakmor with her Ashwyrms and Karaveth forces, who established
military supremacy that made continued resistance pointless.
""",

    "events/the_scarlet_feast.md": """\
# The Scarlet Feast

The Scarlet Feast was a massacre that took place at the hall of Lord Walder
Greybridge during the War of Five Lords. It resulted in the deaths of Jaeron
Vraan, his mother Lyse Vraan, and most of the senior military leadership of
the northern campaign.

The context was Jaeron Vraan's breach of his marriage contract with House
Greybridge. Jaeron had been pledged to marry one of Lord Walder's daughters
as payment for Greybridge river-crossing rights. When Jaeron instead married
Raelys, a healer, Lord Walder publicly accepted the insult while privately
negotiating with Mira Goldvane's agents.

The feast was held ostensibly to mark a reconciliation. Under the laws of
guest right — one of Vorynthia's oldest and most binding customs, which
guaranteed the safety of any guest who had eaten a host's bread and salt —
Jaeron and his staff were protected by social contract as much as by the
armed escort they had brought.

Greybridge's men closed the hall, began playing music to cover sounds, and
killed the northern army leadership systematically. Lyse Vraan was stabbed
at the feast table. Jaeron was shot with multiple bolts in the courtyard.
His pregnant wife Raelys was also killed.

The Scarlet Feast was immediately and universally condemned, even by parties
who had benefited from it. The violation of guest right was considered a
transgression against the basic order of civilisation. Lord Walder Greybridge
was killed years later by Lyra Vraan, who had been outside the hall that night.
""",

    "events/the_great_cold.md": """\
# The Great Cold

The Great Cold was the cataclysmic event marking the return of the Pale Ones
to Vorynthia after eight thousand years beyond the Veil. It represented
an existential threat to human life on the continent — not merely a military
conflict but the potential end of Vorynthian civilisation.

The Pale Ones began moving south at scale approximately two years before
their assault on the Veil. The Veil Guard reported unusual dead wildlife
north of the barrier, then sightings of Pale Ones scouts, then entire villages
emptied and repopulated with wights. These warnings were not taken seriously
in Ashenveil until far too late.

The Veil was breached at Eastwatch when the Pale Sovereign drove a reanimated
Ashwyrm — the dead body of Velarys, killed in an ambush beyond the Veil —
through the ice. The breach allowed several hundred thousand wights and the
core Pale Ones force to enter Vorynthia.

The primary defence was organised at Frostholm, which served as the last
defensible position before the Pale Ones could reach the populated south.
The combined forces of House Vraan, the remaining northern houses, Sera
Drakmor's Karaveth and Unsullied, and the Wildborne fought the decisive
engagement there over a three-day period.

The Great Cold ended when Lyra Vraan killed the Pale Sovereign with a dusksteel
blade in the final hours of the third night. All wights ceased movement
simultaneously. The surviving Pale Ones retreated back beyond what remained
of the Veil.
""",

    "events/stonemark_uprising.md": """\
# The Stonemark Uprising

The Stonemark Uprising — called Robert's Rebellion in some older texts before
the name was formally revised — was the armed conflict approximately twenty
years before the main events of the Chronicles that ended the three-century
Drakmor dynasty and placed House Stonemark on the Shard Throne.

The immediate cause was the abduction of Lyanna Vraan by Prince Raen Drakmor.
The official Drakmor account described it as a willing elopement; the Vraan
and Stonemark accounts described it as a kidnapping. The truth — that Lyanna
had left willingly and was secretly married to Raen — was known only to a
handful of people and not made public until Bren Vraan revealed it decades
later.

Lord Aldric Vraan, believing his sister taken against her will, called his
bannermen. Aldren Stonemark, Lyanna's betrothed, joined the rebellion along
with several other houses who had their own grievances against King Aeran
Drakmor's increasingly erratic violence.

The Uprising lasted approximately a year. Its decisive engagement was the
Battle of the Trident, where Aldren Stonemark killed Prince Raen in single
combat. Aeran Drakmor subsequently ordered the burning of Ashenveil rather
than surrender — an order his own Kingsguard refused, leading to Daven
Goldvane's killing of the Mad Lord in what became known as the Lord Commander's
betrayal.

The infant Kael Voss — born to Lyanna Vraan and Prince Raen — was hidden
by Aldric Vraan under the cover story of bastardy to protect him from the
political consequences of his true parentage.
""",
}

# ---------------------------------------------------------------------------
# Terms mapping (source → fiction)
# ---------------------------------------------------------------------------

TERMS_MAP = {
    "_metadata": {
        "source_universe": "Game of Thrones / A Song of Ice and Fire",
        "target_universe": "Chronicles of Vorynthia",
        "description": (
            "All key terms from Game of Thrones replaced with fictional equivalents "
            "to create a RAG knowledge base that the LLM cannot answer from memory. "
            "Replacements preserve story logic and internal consistency."
        ),
    },
    "characters": {
        "Jon Snow": "Kael Voss",
        "Daenerys Targaryen": "Sera Drakmor",
        "Tyrion Lannister": "Elric Goldvane",
        "Cersei Lannister": "Mira Goldvane",
        "Jaime Lannister": "Daven Goldvane",
        "Eddard Stark / Ned Stark": "Aldric Vraan",
        "Robb Stark": "Jaeron Vraan",
        "Arya Stark": "Lyra Vraan",
        "Bran Stark": "Bren Vraan",
        "Sansa Stark": "Vela Vraan",
        "Catelyn Stark": "Lyse Vraan",
        "Theon Greyjoy": "Theron Tidemark",
        "Stannis Baratheon": "Daevos Stonemark",
        "Melisandre": "Melara",
        "Jorah Mormont": "Jorah Stonefield",
        "Petyr Baelish / Littlefinger": "Petyr Shadowthorn",
        "Tywin Lannister": "Gorvyn Goldvane",
        "Robert Baratheon": "Aldren Stonemark",
        "Night King": "Pale Sovereign",
        "Samwell Tarly": "Samuel Ashvale",
        "Khal Drogo": "Khal Durgon",
        "Viserys Targaryen": "Viserran Drakmor",
        "Aerys Targaryen (Mad King)": "Aeran Drakmor (Mad Lord)",
        "Aegon Targaryen (Conqueror)": "Aegon Drakmor",
        "Renly Baratheon": "Renly Stonemark",
        "Walder Frey": "Walder Greybridge",
        "Joffrey Baratheon": "Jorvyn Goldvane",
        "Olenna Tyrell": "Lady Olenna Verdas",
        "Margaery Tyrell": "Margaela Verdas",
        "Ygritte": "Yara Wildborne",
        "Hodor": "Gorrak",
        "Brienne of Tarth": "Brynda Stonefield",
        "Balon Greyjoy": "Balric Tidemark",
    },
    "locations": {
        "Westeros": "Vorynthia",
        "Winterfell": "Frostholm",
        "King's Landing": "Ashenveil",
        "The Wall": "The Veil",
        "Dragonstone": "Ashenmere",
        "Braavos": "Silvara",
        "Red Keep": "Ember Citadel",
        "The North": "The Highlands",
        "Casterly Rock": "Goldspire",
        "Highgarden": "Verdas Court",
        "Pyke": "Tidemark Isle",
        "Storm's End": "Stonemark Keep",
        "Old Valyria": "Old Drakmar",
        "The Iron Islands": "The Iron Shore",
        "Essos": "Terrath",
        "The Dothraki Sea": "The Karaveth Plains",
        "Dorne": "Sunhollow",
        "The Reach": "The Reach",
        "Harrenhal": "Harrenhal",
        "The Eyrie": "The Aerie",
        "Blackwater Bay": "Ashenveil Bay",
        "Castle Black": "Castle Veil",
        "Eastwatch-by-the-Sea": "Eastwatch",
    },
    "factions_and_houses": {
        "House Stark": "House Vraan",
        "House Lannister": "House Goldvane",
        "House Targaryen": "House Drakmor",
        "House Baratheon": "House Stonemark",
        "House Tyrell": "House Verdas",
        "House Greyjoy": "House Tidemark",
        "House Mormont": "House Stonefield",
        "House Tarly": "House Ashvale",
        "Night's Watch": "The Veil Guard",
        "Wildlings / Free Folk": "Wildborne",
        "Dothraki": "Karaveth",
        "White Walkers / The Others": "Pale Ones / Frostborn",
        "Faceless Men": "Shadowbound",
        "Maesters": "Lorekeepers",
        "The Citadel": "The Lorekeepers' Vault",
        "Kingsguard": "Kingsguard (unchanged)",
        "Golden Company": "Golden Company (unchanged)",
    },
    "concepts_and_objects": {
        "Iron Throne": "Shard Throne",
        "Valyrian Steel": "Dusksteel",
        "Wildfire": "Voidfire",
        "Dragons": "Ashwyrms",
        "Direwolves": "Ironhounds",
        "Warg / Warging": "Mindwalker / Mindwalking",
        "Greensight": "Dreamsight",
        "Three-Eyed Raven": "Veilseer",
        "The Long Night": "The Great Cold",
        "R'hllor / Lord of Light": "The Flamecaller",
        "The Seven / Faith of the Seven": "The Sevenfold Accord",
        "The Old Gods": "The Root Gods",
        "The Drowned God": "The Drowned God (unchanged)",
        "Dragonglass / Obsidian": "Dragonglass (unchanged in text, concept same)",
        "Guest right": "Guest right (unchanged — universal concept)",
        "The Prince That Was Promised": "The Promised Warrior",
        "Wight": "Wight (unchanged — sufficiently generic)",
        "Longclaw (Kael's sword)": "Lightbringer",
        "Needle (Lyra's sword)": "Sting",
        "Drogon / Rhaegal / Viserion": "Dranax / Raekar / Velarys",
    },
    "events": {
        "War of Five Kings": "War of Five Lords",
        "Red Wedding": "The Scarlet Feast",
        "Battle of Blackwater": "Battle of Ashenveil Bay",
        "The Long Night": "The Great Cold",
        "Robert's Rebellion": "The Stonemark Uprising",
        "Sack of King's Landing": "The Burning of Ashenveil",
        "Doom of Valyria": "Doom of Drakmar",
        "Aegon's Conquest": "The Drakmor Conquest",
        "Battle of the Bastards": "Battle of Frostholm",
        "Destruction of the Great Sept": "Great Sept Burning",
    },
}


def main() -> None:
    base = Path("knowledge_base")

    created = 0
    for rel_path, content in DOCS.items():
        full_path = base / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content.strip(), encoding="utf-8")
        print(f"  created: {full_path}")
        created += 1

    terms_path = base / "terms_map.json"
    terms_path.write_text(
        json.dumps(TERMS_MAP, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"  created: {terms_path}")

    print(f"\nDone: {created} documents + terms_map.json")
    print(f"Universe: {TERMS_MAP['_metadata']['source_universe']}"
          f" → {TERMS_MAP['_metadata']['target_universe']}")


if __name__ == "__main__":
    main()
