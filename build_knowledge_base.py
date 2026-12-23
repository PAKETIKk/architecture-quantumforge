"""Build the transformed Hollow Knight reference set from concise original summaries."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "knowledge_base"

# Original names are retained here only so the transformation is reproducible.
TERMS = {
    "The Hollow Knight": "The Sealed Heir",
    "Hollow Knight": "Sealed Heir",
    "The Pale King": "The Ivory Regent",
    "Pale King": "Ivory Regent",
    "The White Lady": "The Root Matriarch",
    "White Lady": "Root Matriarch",
    "The Radiance": "The Dawn Presence",
    "Radiance": "Dawn Presence",
    "The Knight": "The Wanderer",
    "Hornet": "Silk Sentinel",
    "Herrah the Beast": "Murk Matron",
    "Herrah": "Murk Matron",
    "Monomon the Teacher": "Tide Archivist",
    "Monomon": "Tide Archivist",
    "Lurien the Watcher": "Tower Watcher",
    "Lurien": "Tower Watcher",
    "The Dreamers": "The Three Sleepers",
    "Dreamers": "Sleepers",
    "Hallownest": "The Belowrealm",
    "Dirtmouth": "Cinder Hamlet",
    "Greenpath": "Mossway",
    "City of Tears": "Rainfall Capital",
    "Deepnest": "Gloam Burrows",
    "Fungal Wastes": "Spore Marches",
    "Crystal Peak": "Glasspeak",
    "Ancient Basin": "Sunken Reach",
    "Kingdom's Edge": "Outer Verge",
    "Queen's Gardens": "Verdant Court",
    "Forgotten Crossroads": "Lost Junctions",
    "Resting Grounds": "Quiet Barrows",
    "White Palace": "Ivory Citadel",
    "Abyss": "The Chasm",
    "Temple of the Black Egg": "Obsidian Reliquary",
    "Black Egg Temple": "Obsidian Reliquary",
    "Dream Nail": "Reverie Blade",
    "Void Heart": "Heart of Gloom",
    "Void": "Gloom",
    "Infection": "The Amber Blight",
    "Mantis Lords": "Mantis Sovereigns",
    "Grimm Troupe": "Ember Masque",
    "Godhome": "Pantheon Sanctum",
    "Quirrel": "Marlowe",
    "Cornifer": "Mapmaker Venn",
    "Grubfather": "Brood Elder",
    "Elderbug": "Old Burrower",
    "The Seer": "The Moth Oracle",
    "Seer": "Moth Oracle",
    "King's Brand": "Regent's Sigil",
    "Pale Ore": "Frostsilver",
    "Geo": "Shards",
    "SOUL": "Vita",
    "Soul": "Vita",
    "Nail": "Blade",
    "Moth Tribe": "Lantern Kin",
    "Mantis Tribe": "Thorn Clan",
    "Weavers": "Threadkin",
    "Grubs": "Burrowlings",
}

# Each entry is a short, independently written factual summary.
# source_slug points to the corresponding Fandom reference page.
PAGES = [
    ("The Knight", "Knight", "A small, masked wanderer returns to a ruined underground kingdom. The journey is largely self-directed: exploration, encounters, and fragments of memory gradually reveal the land's history. The traveller can use a nail-like weapon, gather energy from foes, and enter dreams with a special blade. The story leaves room for several outcomes shaped by what the wanderer discovers."),
    ("Hornet", "Hornet", "A swift protector repeatedly tests the traveller and later helps expose the deeper conflict beneath the kingdom's collapse. She fights with a needle and thread, moving quickly and controlling space with thrown traps. Her family ties connect the royal line to the isolated spider realm. Her role shifts from apparent obstacle to a key participant in the endgame."),
    ("Pale King", "Pale_King", "An ancient wyrm changed shape and established a kingdom among the insects below. He expanded the minds of many inhabitants and ruled beside a root-like queen. When an old light returned through dreams, he sought to contain it by creating a vessel and binding it behind a seal. The plan delayed disaster but did not produce a perfectly empty vessel."),
    ("White Lady", "White_Lady", "A higher being associated with roots and growth, she was the Pale King's queen. After the kingdom's fall she withdrew to a secluded garden, where she remains bound by her own roots. She can provide one half of a charm tied to the royal past. Her dialogue gives a partial account of the vessel plan and its consequences."),
    ("Radiance", "Radiance", "An ancient being of light once revered by the moths. As the new king's rule displaced that worship, the forgotten presence returned through dreams. Its influence spread as a contagious glow that altered minds and drove inhabitants to attack. The final confrontation takes place within a dream, making memory and belief central to the conflict."),
    ("Hollow Knight", "The_Hollow_Knight", "The chosen vessel was raised in the royal palace and sealed inside the Black Egg to contain the returning light. The vessel was intended to have no mind or desire, but the story suggests that this ideal was not achieved. As the seal weakens, the imprisoned being becomes both a boss and a tragic reminder of the kingdom's failed solution."),
    ("Herrah", "Herrah_the_Beast", "The ruler of Deepnest accepted a place among the three Dreamers in exchange for a child. That child was Hornet. Herrah's choice helped seal the Black Egg, but it also tied the kingdom's defense to the cooperation of a realm that remained outside royal rule. She sleeps in a distant lair protected by the customs and dangers of her territory."),
    ("Monomon", "Monomon_the_Teacher", "A scholar known as the Teacher became one of the Dreamers. Her archive lies in Fog Canyon, protected by barriers that prevent easy entry. Before accepting the sleeping role, she entrusted her mask to her apprentice Quirrel; that safeguard later becomes part of the process for undoing her seal. Her story joins study, memory, and sacrifice."),
    ("Lurien", "Lurien_the_Watcher", "A noble observer watched over the capital from a tall tower. He agreed to sleep as one of the Dreamers, helping bind the Black Egg shut. His chamber overlooks the City of Tears, and reaching him requires climbing through the Watcher's Spire. His choice reflects the ruling class's attempt to preserve the kingdom by surrendering individual lives to a seal."),
    ("Dreamers", "Dreamers", "Three figures accepted eternal sleep so their combined seals would guard the Black Egg. They are Herrah, Monomon, and Lurien, each located in a different region and connected to a distinct community. Removing their protections opens the central temple. Their arrangement was a containment measure, not a cure for the force held inside."),
    ("Infection", "Infection", "A dream-born sickness spread through the kingdom as an orange glow, changing bodies and overriding their wills. It reappeared after the old light was forgotten and resisted ordinary attempts at containment. Infected creatures become hostile, while sealed routes and protective masks show how extensively the kingdom tried to isolate the outbreak."),
    ("Hallownest", "Hallownest", "The underground kingdom was built around a former wyrm's rule and drew many bug tribes into a shared realm. Its regions range from a rainy capital to fungal caverns, forests, mines, and deep tunnels. Trade, travel, and monuments hint at a prosperous past. The returning infection left the kingdom fragmented, with surviving inhabitants preserving only pieces of its history."),
    ("Dirtmouth", "Dirtmouth", "A quiet settlement sits above the ruins and serves as an early hub. Its well descends into the Forgotten Crossroads, while a bench and shopkeepers offer safe preparation between expeditions. Few residents remain, and their conversations change as the traveller explores. The arrival of a travelling troupe can temporarily transform the village with tents and red light."),
    ("Greenpath", "Greenpath", "A lush, overgrown region of moss, acid pools, and plantlike creatures. Paths twist through vegetation, with hidden rooms and a stag station connecting the area to other settlements. The local ecosystem contrasts with the stone architecture elsewhere. A recurring masked challenger appears here, making this region an early test of movement and combat."),
    ("City of Tears", "City_of_Tears", "The old capital is defined by constant rain falling through cracks above its blue stone buildings. Its gates, towers, and elevators reveal a once-connected urban centre now occupied by infected residents. The Nailsmith works in a secluded corner, while the Soul Sanctum and Watcher's Spire hold separate parts of the kingdom's past. A city crest grants access through the main entrance."),
    ("Deepnest", "Deepnest", "A sprawling, dark region of narrow tunnels and webs, home to a spider society that resisted the kingdom's authority. Limited visibility and deceptive passages make navigation dangerous. The area contains Herrah's lair, a hot spring, and the abandoned Weaver's Den. Its atmosphere and hostile wildlife make it one of the most isolating parts of the map."),
    ("Fungal Wastes", "Fungal_Wastes", "A network of mushroom-covered caverns lies between several major routes. Bouncing fungal platforms create a distinctive movement challenge, and the Mantis Village occupies its southern reaches. The mushroom inhabitants once accepted the Pale King's authority, while the mantises maintained their own traditions. Paths from here lead toward the capital, Deepnest, and the Queen's Station."),
    ("Crystal Peak", "Crystal_Peak", "A former mining complex is filled with bright crystals, machinery, and hazards that punish careless movement. Crystal Heart enables a long horizontal dash across open gaps, while the summit contains a statue associated with an ancient light. Miners and crystal growth show how industry shaped this part of the kingdom before the outbreak."),
    ("Ancient Basin", "Ancient_Basin", "A desolate region beneath the kingdom, marked by sparse inhabitants and signs of infection. The western side contains a broken vessel and the Monarch Wings; the Palace Grounds lie to the east. A locked door at the basin's lowest point leads to the Abyss, while a tram tunnel connects distant regions. The former palace's disappearance leaves the area unusually empty."),
    ("Kingdom's Edge", "Kingdom%27s_Edge", "A windswept border region covered in pale ash. It contains the cast-off shell of the wyrm that became the Pale King, a colosseum, and the route to Hornet's second encounter. The King's Brand found here opens the Abyss. Bardoon, a huge caterpillar-like creature, offers a reflective view of the kingdom from its edge."),
    ("Queen's Gardens", "Queen%27s_Gardens", "A once-kept royal garden has become overgrown and dangerous. Thorny platforms and mantis traitors guard routes through the area. The White Lady's refuge lies here, as does one of the Dreamer seals. A passage to Deepnest underscores the uneasy relationship between the royal realm and the spider kingdom."),
    ("Forgotten Crossroads", "Forgotten_Crossroads", "A central set of caverns links many early routes and contains shops, stations, and the Grubfather's home. After the infection advances, parts of the crossroads become more dangerous and orange. Its central position makes it a useful landmark, while blocked passages gradually reveal that access depends on abilities found elsewhere."),
    ("Resting Grounds", "Resting_Grounds", "A quiet cemetery region contains the memorial to the Dreamers and the moth oracle. The traveller receives the Dream Nail here, opening access to thoughts, spirits, and dream spaces. Whispering Roots and warrior memories reward exploration with essence. A hidden tram station links the area to the City of Tears."),
    ("White Palace", "White_Palace", "The vanished royal residence can be entered through a memory using an awakened Dream Nail. Its shining halls conceal a corpse of the king and difficult platforming routes. The palace's architecture and lore tablets expose more about the vessel experiment and the king's use of the Void. A fragment of the Kingsoul charm is found within."),
    ("Abyss", "Abyss", "A deep, sealed chasm beneath the Ancient Basin holds the remains of discarded vessels and a lake of living darkness. The King's Brand opens its entrance. A lighthouse can calm the hostile shadows in one section, and the Shade Cloak is obtained after a dangerous crossing. The birthplace scene links the traveller to the royal vessel project."),
    ("Temple of the Black Egg", "Temple_of_the_Black_Egg", "The central temple is sealed by the three Dreamers and contains the imprisoned vessel. Once their protections are removed, the entrance opens and the final challenge begins. The temple's black shell contrasts with the kingdom's pale stone and symbolizes the containment plan at the heart of the story."),
    ("Dream Nail", "Dream_Nail", "A sacred blade lets its wielder cross the boundary between waking life and dreams. It can gather essence from spirits, reveal thoughts, challenge dream warriors, and open special memories. The Seer can awaken it after enough essence is collected. Its uses make it both a practical exploration tool and a way to uncover lore."),
    ("Void", "Void", "A dark substance associated with the Abyss and opposed to light. It appears as liquid darkness, animated tendrils, and shadowy siblings. The king attempted to harness it in the creation of vessels, but it resists control. The Void Heart changes how the shadows respond and is central to the ending in which they confront the old light."),
    ("Soul", "SOUL", "A pale energy used to cast spells and focus healing. Striking enemies with the nail replenishes it, while soul totems provide limited reserves. The Soul Sanctum contains researchers who tried to master this power in hopes of overcoming death. Charms can alter how efficiently the traveller gathers or spends it."),
    ("Geo", "Geo", "The common currency appears as small mineral deposits dropped by defeated creatures and found in caches. Vendors accept it for maps, charms, keys, and travel aids. On death, the traveller loses carried Geo until recovering a shade at the place of defeat. The currency links exploration and risk to the kingdom's scattered economy."),
    ("Mantis Lords", "Mantis_Lords", "Three rulers of the Mantis Tribe challenge the traveller in a formal duel. Their attacks are fast, patterned, and emphasize reading movement rather than trading blows. Defeating them earns the tribe's respect and makes ordinary mantis warriors passive. The fight reflects the mantises' independent code and their long-standing rivalry with Deepnest."),
    ("Grimm Troupe", "Grimm_Troupe", "A travelling company arrives when its nightmare lantern is lit. Its master asks the traveller to gather flames for a ritual, using a small companion to collect them. The quest branches: completing the ritual leads to a fiery duel, while helping Brumm can banish the troupe. Its red carnival imagery introduces a separate realm and cycle of rebirth."),
    ("Godhome", "Godhome", "A hidden sanctuary accessed through a dream contains the Godseeker and a sequence of pantheons. These trials assemble bosses into increasingly demanding gauntlets, while the Hall of Gods allows individual rematches. The area reframes remembered battles as objects of worship and adds an alternate ending route connected to the Void."),
    ("Quirrel", "Quirrel", "An upbeat traveller explores the kingdom because its legends have drawn him there. He was once Monomon's apprentice and carries her mask, though much of his memory has faded. The mask helps undo the protection around the Teacher. After the encounter at the archive, Quirrel travels to the Blue Lake, where his story reaches a quiet and ambiguous close."),
    ("Cornifer", "Cornifer", "A cheerful cartographer can be found humming in many regions while drawing maps. He sells a local map after the traveller locates him, and his wife Iselda runs the shop in Dirtmouth. Missing him does not permanently block progress: completed maps can later be purchased from the shop. His recurring presence turns exploration into a practical mapping process."),
    ("Grubfather", "Grubfather", "An elderly grub waits in a chamber in the Forgotten Crossroads after his children are taken and trapped in jars. Returning rescued grubs earns escalating rewards, including currency and useful items. Once every grub is returned, the family gathers around him and the life cycle of these creatures is hinted at rather than fully explained."),
    ("Elderbug", "Elderbug", "The oldest resident of Dirtmouth greets the traveller and comments on the settlement's few visitors. His dialogue changes as new characters arrive and as the journey advances. He provides a calm introduction to the world and can receive a delicate flower later in the game, linking a simple village resident to a demanding side quest."),
    ("Seer", "Seer", "The last known member of the moth tribe lives among the Resting Grounds' graves. She interprets essence gathered with the Dream Nail and grants rewards at milestones, eventually awakening the blade. Her memories explain the moths' former worship and their choice to turn toward the Pale King. Her final words close a small but important strand of the kingdom's history."),
    ("King's Brand", "King%27s_Brand", "This royal mark is found inside the wyrm's cast-off shell after a battle with Hornet. It recognizes the traveller's connection to the king and opens the sealed route to the Abyss. The shell begins to collapse after the mark is taken, and Hornet prevents the traveller from being buried in the debris."),
    ("Pale Ore", "Pale_Ore", "A rare, cold metal prized by weapon makers. The Nailsmith uses it together with Geo to strengthen the traveller's nail. Six pieces are scattered across the kingdom, rewarding exploration, rescue quests, combat challenges, and the collection of essence. Each upgrade increases damage and requires more material than the last."),
    ("Nail", "Nail_(weapon)", "The basic weapon is a short blade used for close combat and for striking switches, objects, and enemies. The Nailsmith can improve it with Geo and Pale Ore, increasing its damage through several named stages. Nail arts provide charged attacks, while movement techniques such as pogoing let skilled travellers use the weapon to cross hazards."),
]


def transform(text: str) -> str:
    for source in sorted(TERMS, key=len, reverse=True):
        text = re.sub(re.escape(source), TERMS[source], text, flags=re.IGNORECASE)
    return text


def main() -> None:
    OUT.mkdir(exist_ok=True)
    sources = {}
    used = set()
    documents = {}
    for source_title, slug, summary in PAGES:
        alias = TERMS[source_title]
        filename = re.sub(r"[^a-z0-9]+", "_", alias.lower()).strip("_") + ".md"
        if filename in used:
            continue
        used.add(filename)
        documents[filename] = f"# {alias}\n\n{transform(summary)}\n"
        sources[filename] = {
            "source_entity": source_title,
            "url": f"https://hollowknight.fandom.com/wiki/{slug}",
        }
    for old in OUT.glob("*.md"):
        old.unlink()
    for filename, body in documents.items():
        (OUT / filename).write_text(body, encoding="utf-8")
    (ROOT / "terms_map.json").write_text(
        json.dumps(TERMS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "sources.json").write_text(
        json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "README.md").write_text(
        "# Transformed reference set\n\n"
        f"Contains {len(used)} concise, independently worded entity summaries. "
        "Fandom page references and original entity names are recorded separately in `../sources.json`; "
        "the replacement dictionary is `../terms_map.json`. The summaries are paraphrases, not copied page text.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
