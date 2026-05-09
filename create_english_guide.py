#!/usr/bin/env python3
"""
Creates a markdown guide from the scraped 816 Museum exhibit files.
Extracts English content and translates Chinese-only content.
"""

import os
import re
from pathlib import Path

INPUT_DIR = "scraped_data"
OUTPUT_FILE = "816_Museum_Guide_English.md"

# Known title translations (Chinese -> English)
TITLE_TRANSLATIONS = {
    "101工号": "Cavern 101 - Nuclear Reactor",
    "101工号-反应堆锅底": "Cavern 101 - Reactor Pot Bottom",
    "101工号－仪表室": "Cavern 101 - Instrument Room",
    "101工号反应堆大厅": "Cavern 101 - Reactor Hall",
    "101工号-中央控制室": "Cavern 101 - Central Control Room",
    "102工号": "Cavern 102",
    "102元件储存池": "Cavern 102 - Component Storage Pool",
    "103工号": "Cavern 103",
    "103堆工排风中心": "Cavern 103 - Reactor Exhaust Center",
    "104工号": "Cavern 104",
    "105工号": "Cavern 105",
    "105堆工热工回路厂房": "Cavern 105 - Thermal Circuit Plant",
    "129洞内进风中心": "Cavern 129 - Air Intake Center",
    "201化学后处理厂房": "Cavern 201 - Chemical Post-Processing Plant",
    "202-1铀净化机镎提取厂房": "Cavern 202-1 - Uranium Purification & Neptunium Extraction",
    "230高压配电站": "Cavern 230 - High-Voltage Distribution Station",
    "9号引水洞": "No. 9 Diversion Tunnel",
    "5号导洞": "No. 5 Guide Tunnel",
    "7号主导洞": "No. 7 Main Guide Tunnel",
    "26号支洞": "No. 26 Branch Tunnel",
    "8号环道": "No. 8 Ring Road",
    "主洞口": "Main Entrance",
    "展厅": "Exhibition Hall",
    "6楼展厅": "6th Floor Exhibition Hall",
    "816主体": "816 Main Structure",
    "816工程介绍1": "Introduction to the 816 Project (Part 1)",
    "816工程介绍2": "Introduction to the 816 Project (Part 2)",
    "816工程前言": "Preface to the 816 Project",
    "洞体三维模型图": "3D Model of the Cave Complex",
    "洞体标语讲解": "Cave Slogans Explanation",
}

# Translations for exhibits that don't have English content
# These are marked as machine-translated in the output
TRANSLATED_CONTENT = {
    1: """The reactor hall is 35 meters long, 24.8 meters wide, with an area of 868 square meters. It houses the core section of the 816 Project's main reactor and is where nuclear energy exchange takes place.

The 816 Project's main reactor uses a "graphite water-cooled thermal neutron reactor" process and is China's second nuclear reactor. This reactor uses natural uranium elements as fuel, graphite as moderator material and reflector, and ordinary water as the heat carrier. It is a system assembled with nuclear fuel to achieve large-scale controllable fission chain reactions. Its core product, Plutonium-239, is the essential main nuclear fuel required for nuclear bombs to release enormous energy. The reactor body consists of the core, metal structure, water inlet system, loading/unloading system, monitoring system, and control system. There are 2,001 process pipes installed on the graphite lattice columns in the active zone of the core. Each process pipe contains 64 natural uranium heat-releasing elements and 60 aluminum spacer blocks. The total loading capacity of uranium elements is 215 tons.""",

    7: """The excavation and lining of the 816 main project was carried out by the 54th Division of the Engineering Corps. The No. 7 main guide tunnel is approximately 400 meters long and primarily serves as a personnel access tunnel. The tunnel entrance was originally designed with two 1.5m x 2m manually reversible arch-shaped reinforced concrete doors and wave-dampening devices to withstand atomic and conventional weapons attacks. One side of the tunnel features a pipeline corridor and valve room. There are 19 similar guide tunnels throughout the project.""",

    10: """No. 26 Branch Tunnel is 70 meters long, 6.7 meters wide, and 6.7 meters high, with a building area of 469 square meters.""",

    13: """No. 26 Branch Tunnel is 70 meters long, 6.7 meters wide, and 6.7 meters high, with a building area of 469 square meters. It was formerly used for storing wine inside the cave.

Baijiu (Chinese liquor) cellar storage typically requires constant temperature and humidity. The 816 Project is completely hidden inside the mountain, connected to the earth's energy, with constant temperature throughout the year and suitable humidity—warm in winter and cool in summer. With the passage of time, absorbing the essence of the sun and moon, given enough time, any liquor stored here would become a premium product.""",

    16: """This is the central control room of the 816 Project's main reactor. It once housed the most advanced computer systems in China at that time, serving as the "heart" of the entire nuclear military cave complex and the central hub coordinating the entire nuclear fuel manufacturing process. Facing the computer console are four circular control panels, each approximately 2 meters in diameter. These panels are filled with hundreds of small holes used to control the temperature, pressure, and flow rate of the process tubes.""",

    22: """The excavation and lining of the 816 main project was carried out by the 54th Division of the Engineering Corps. The No. 7 main guide tunnel is approximately 400 meters long and primarily serves as a personnel access tunnel. The tunnel entrance was originally designed with two 1.5m x 2m manually reversible arch-shaped reinforced concrete doors and wave-dampening devices to withstand atomic and conventional weapons attacks. One side of the tunnel features a pipeline corridor and valve room. There are 19 similar guide tunnels throughout the project.""",

    23: """The diversion tunnel is 3 kilometers long and serves as the water supply system for the entire project. The water pipeline is 2,862.2 meters long with a diameter of 3.5 meters and a storage capacity of 27,000 cubic meters. Eight Yuanjiang 48-15 type water pumps draw water directly from the Wujiang River, with a lifting height of up to 60 meters. The water primarily serves as cooling water for the reactor's third circuit.""",

    24: """The reactor thermal circuit plant is 177.6 meters long, 20.0 meters wide, and 32.5 meters high, with a building area of 15,214.34 square meters. The plant houses the primary circuit system equipment. From the entrance inward, it contains ten evaporators, ten pairs of main heaters, five main pumps, and other circuit equipment.""",

    25: """The reactor pot bottom was designed to be the area with the strongest radiation in the entire project. Once operational, this area would be completely sealed. Above the pot bottom are 2,001 small circular holes—these are slots for installing fuel rods, corresponding to the 2,001 circular holes in the reactor core on the 8th floor. After neutron collisions and energy exchange in the reactor, three substances are produced: unburned Uranium-238, Plutonium-239, and impurities. These three substances enter the pot bottom through process tubes, are transported to the post-processing workshop, and after more than a year of cooling and nuclear elimination treatment, become finished Plutonium-239.""",

    26: """This instrument room primarily contains automatic potentiometers manufactured by Shanghai Guanghua Instrument Factory. Currently, 1,034 instruments are still completely preserved. Their main function is to measure process rod flow rates. When a fault occurs, the automatic potentiometer indicator light displays red.""",

    27: """The reactor hall is 35 meters long, 24.8 meters wide, with an area of 868 square meters. It houses the core section of the 816 Project's main reactor and is where nuclear energy exchange takes place.

The 816 Project's main reactor uses a "graphite water-cooled thermal neutron reactor" process and is China's second nuclear reactor. This reactor uses natural uranium elements as fuel, graphite as moderator material and reflector, and ordinary water as the heat carrier. It is a system assembled with nuclear fuel to achieve large-scale controllable fission chain reactions. Its core product, Plutonium-239, is the essential main nuclear fuel required for nuclear bombs to release enormous energy. The reactor body consists of the core, metal structure, water inlet system, loading/unloading system, monitoring system, and control system. There are 2,001 process pipes installed on the graphite lattice columns in the active zone of the core. Each process pipe contains 64 natural uranium heat-releasing elements and 60 aluminum spacer blocks. The total loading capacity of uranium elements is 215 tons.""",

    28: """This is the central control room of the 816 Project's main reactor. It once housed the most advanced computer systems in China at that time, serving as the "heart" of the entire nuclear military cave complex and the central hub coordinating the entire nuclear fuel manufacturing process. Facing the computer console are four circular control panels, each approximately 2 meters in diameter. These panels are filled with hundreds of small holes used to control the temperature, pressure, and flow rate of the process tubes.""",

    29: """The building area is approximately 5,857 square meters, measuring 119.95 meters long, 15.7 meters wide, and 17.2 meters high. Its main function is to transport air through ventilation ducts to various work units, operation rooms, and work spaces inside the project, ensuring air circulation throughout the facility.""",

    30: """The reactor exhaust center is 48.0 meters long, 15.6 meters wide, and 21.4 meters high, with a building area of 3,002.93 square meters. It connects to an exhaust tower at the top that rises 151.79 meters above ground level with a diameter of 4 meters.""",

    31: """The component storage pool is 66 meters long, 12 meters wide, and 12.5 meters high, with a building area of 1,326.53 square meters. It is used for long-term storage of components and non-working blocks. The 102 plant is mainly divided into two sections: the operation room and the storage pool. Each pool is equipped with water gates (9 in total) for alternating water filling and drainage.""",

    32: """No. 5 Guide Tunnel is 339.7 meters long, 4.5 meters wide, and 3.5 meters high, with a building area of 1,650 square meters. This is where the scenic area exit is located.

Inside the tunnel, 37 stone piers remain on each side. While preserving the original appearance, the 37 piers on the right have been converted into a themed exhibition area. Currently, the theme is "Eternal Engineering Soldiers," mainly displaying work, life, and study items from the countless engineering soldiers across different periods—from joining the army and digging tunnels to retirement and returning to visit. Through these ordinary yet precious items, we hope to authentically present the engineering soldiers who made tremendous contributions and sacrifices for the 816 Project construction, and to commemorate every veteran who participated in the 816 Project.""",

    33: """The chemical post-processing plant is 169.4 meters long, 18 meters wide, and 29.0 meters high, with a construction area of 3,045.07 square meters. The main plant is designed with three zones and eight work sections. Zone One contains high and low equipment rooms with radioactive equipment, pipes, instruments, and valves, as well as analysis rooms and pedestrian walkways. Once radioactive equipment and pipes have been cleaned and decontaminated to allowable standards, maintenance personnel can enter Zone One for direct maintenance.""",

    37: """The exhibition hall contains the construction history of the 816 Project. In the early days, China's path to nuclear industry was extremely difficult. Initially, Chairman Mao held a dismissive attitude toward nuclear weapons. He once said, "The American atomic bomb and hydrogen bomb look terrifying, but they are actually not scary—they are paper tigers meant to frighten people." What changed his mind was during his three-month friendly visit to the Soviet Union in December 1949, when he watched a shocking film of the Soviet Union's first successful atomic bomb explosion. Additionally, Frédéric Joliot-Curie, the son-in-law of Marie Curie, wrote to Chairman Mao advising that "to resist nuclear weapons, you must possess nuclear weapons." In 1956, Chairman Mao said at the Supreme State Conference, "We still need atomic bombs. In today's world, if we don't want to be bullied, we cannot do without this thing." In 1958, Chairman Mao formally stated, "Well then, let's make some atomic bombs and hydrogen bombs—I think ten years is entirely feasible."

On October 16, 1964, China's first atomic bomb was successfully detonated, and the nation rejoiced. Following the United States, Britain, the Soviet Union, and France, China became the fifth nuclear power. Also in the early 1960s, China's surrounding security situation was severe—the United States was eyeing China covetously, and relations with the Soviet Union had deteriorated and broken down, giving rise to the Third Front Construction period.

The "Three Fronts" referred to: coastal and border regions as the First Front, central interior regions as the Second Front, and the northwest and southwest regions as the Third Front. The provinces of Yunnan, Guizhou, Sichuan, Shaanxi, Gansu, and Ningxia were particularly designated as the "Great Third Front." Many key projects were relocated to the rear for construction. The 816 Project was one of the key national defense projects of the Third Front Construction, featuring the typical Third Front layout of "mountain, dispersed, cave"—meaning close to mountains, dispersed, concealed, and some even going into caves. The 816 Project is a "cave project."

Geological site selection lasted two years, examining over 90 locations and proposing 17 plans. Initially, a site near the Min River in Hongya, Sichuan was selected, but it was abandoned when surveys found the mountain was aging and the Min River's water supply was insufficient. Then Ganluo in the Liangshan Yi Autonomous Prefecture was chosen, but it was also abandoned due to inconvenient transportation. Finally, Jinzi Mountain in Baitao Town, Fuling was selected because the geology is very stable, far from earthquake zones, close to the abundant Wujiang River (nuclear plants require large amounts of cooling water), surrounded by high mountains and dense forests with frequent fog for good concealment, and Jinzi Mountain is composed of hard limestone formed 200 million years ago with excellent rock layer structure—which allowed the engineering soldiers to excavate large caverns using simple tools.

Due to the complex building design, construction difficulty, and simple tools of that era, most procedures required manual labor, making the construction period very long. In late October 1966, the engineering corps troops arrived in Baitao and began building roads and bridges. Formal tunnel excavation began in February 1967. The project went through three phases: urgent construction, slow construction, and suspension. Before 1982, construction was urgent; in 1982, it began to slow down; and finally, in 1984, it was halted. When halted, over 4,000 people had been assigned to work here, including 872 technical backbone personnel. Most of these people stayed in Baitao Town, transitioning from military to civilian life on the spot, undertaking difficult second and third entrepreneurial ventures, continuing the Third Front spirit of "arduous struggle, selfless dedication, unity and cooperation, and courage to innovate.\"""",
}


def is_english_line(line):
    """Check if a line is primarily English text."""
    if not line.strip():
        return False
    ascii_letters = sum(1 for c in line if c.isascii() and c.isalpha())
    non_ascii = sum(1 for c in line if not c.isascii())
    if len(line.strip()) < 10:
        return False
    return ascii_letters > non_ascii * 2 and ascii_letters > 20


def extract_chinese_title(lines):
    """Extract the Chinese title from the content."""
    for line in lines:
        line = line.strip()
        if line.startswith("ID:") or line.startswith("URL:") or line.startswith("Title:"):
            continue
        if line.startswith("==="):
            continue
        if line and not is_english_line(line):
            return line
    return None


def get_english_title(chinese_title, exhibit_id):
    """Get English title from Chinese title or generate one."""
    if not chinese_title:
        return f"Exhibit {exhibit_id}"
    for cn, en in TITLE_TRANSLATIONS.items():
        if cn in chinese_title:
            return en
    numbers = re.findall(r'\d+', chinese_title)
    if numbers:
        return f"Location {numbers[0]}"
    return f"Exhibit {exhibit_id}"


def extract_english_content(lines):
    """Extract English paragraphs from the content."""
    english_paragraphs = []
    current_paragraph = []
    for line in lines:
        if line.strip().startswith(("ID:", "URL:", "Title:", "===")):
            continue
        if is_english_line(line):
            current_paragraph.append(line.strip())
        else:
            if current_paragraph:
                english_paragraphs.append(" ".join(current_paragraph))
                current_paragraph = []
    if current_paragraph:
        english_paragraphs.append(" ".join(current_paragraph))
    return english_paragraphs


def process_exhibit_file(filepath):
    """Process a single exhibit file and return structured data."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = content.split('\n')

    filename = os.path.basename(filepath)
    match = re.search(r'exhibit_(\d+)', filename)
    exhibit_id = int(match.group(1)) if match else 0

    chinese_title = extract_chinese_title(lines)
    english_title = get_english_title(chinese_title, exhibit_id)
    english_paragraphs = extract_english_content(lines)

    # Check if we need to use translated content
    is_translated = False
    if not english_paragraphs or len(" ".join(english_paragraphs)) < 50:
        if exhibit_id in TRANSLATED_CONTENT:
            english_paragraphs = [TRANSLATED_CONTENT[exhibit_id]]
            is_translated = True

    return {
        "id": exhibit_id,
        "chinese_title": chinese_title,
        "english_title": english_title,
        "content": english_paragraphs,
        "is_translated": is_translated
    }


def create_markdown_guide(exhibits):
    """Create a markdown document from all exhibits."""
    md_lines = []

    # Header
    md_lines.append("# 816 Underground Nuclear Military Engineering")
    md_lines.append("")
    md_lines.append("*A Guide to China's Declassified Underground Nuclear Facility*")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

    # Note about translations
    md_lines.append("> **Note:** Sections marked with \u2020 have been translated from Chinese. ")
    md_lines.append("> Original English content from the museum's official tour is unmarked.")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

    # Table of Contents
    md_lines.append("## Table of Contents")
    md_lines.append("")
    for exhibit in exhibits:
        if exhibit["content"]:
            anchor = re.sub(r'[^\w\s-]', '', exhibit["english_title"].lower()).replace(" ", "-")
            marker = " \u2020" if exhibit["is_translated"] else ""
            md_lines.append(f"- [{exhibit['english_title']}{marker}](#{anchor})")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

    # Content sections
    for exhibit in exhibits:
        if not exhibit["content"]:
            continue

        # Chapter heading with translation marker
        marker = " \u2020" if exhibit["is_translated"] else ""
        md_lines.append(f"## {exhibit['english_title']}{marker}")
        md_lines.append("")

        if exhibit["chinese_title"]:
            md_lines.append(f"*{exhibit['chinese_title']}*")
            md_lines.append("")

        # Add translation notice
        if exhibit["is_translated"]:
            md_lines.append("*[Translated from Chinese]*")
            md_lines.append("")

        for para in exhibit["content"]:
            para = para.strip()
            if para:
                md_lines.append(para)
                md_lines.append("")

        md_lines.append("---")
        md_lines.append("")

    # Footer
    md_lines.append("## About This Document")
    md_lines.append("")
    md_lines.append("This guide was compiled from the official QR code tour content of the 816 Underground Nuclear Military Engineering scenic area (816\u5de5\u7a0b\u666f\u533a) located in Fuling District, Chongqing, China.")
    md_lines.append("")
    md_lines.append("The 816 Project was a massive underground nuclear facility built during the Cold War as part of China's Third Front construction. Construction began in 1966 and was halted in 1984. The facility was declassified in 2002 and opened to the public as a museum in 2010.")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("*\u2020 Translated sections were converted from Chinese to English as the original museum content was only available in Chinese for these locations.*")
    md_lines.append("")

    return "\n".join(md_lines)


def main():
    txt_files = sorted(Path(INPUT_DIR).glob("exhibit_*.txt"))
    if not txt_files:
        print(f"No exhibit files found in {INPUT_DIR}/")
        return

    print(f"Found {len(txt_files)} exhibit files")

    exhibits = []
    translated_count = 0
    for filepath in txt_files:
        print(f"Processing {filepath.name}...", end=" ")
        exhibit = process_exhibit_file(filepath)
        exhibits.append(exhibit)
        if exhibit["is_translated"]:
            print("(translated)")
            translated_count += 1
        elif exhibit["content"]:
            print("(original English)")
        else:
            print("(no content)")

    exhibits.sort(key=lambda x: x["id"])

    with_content = sum(1 for e in exhibits if e["content"])
    print(f"\nTotal exhibits with content: {with_content}/{len(exhibits)}")
    print(f"  - Original English: {with_content - translated_count}")
    print(f"  - Translated from Chinese: {translated_count}")

    markdown = create_markdown_guide(exhibits)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(markdown)

    print(f"\nCreated: {OUTPUT_FILE}")
    print(f"Total size: {len(markdown):,} characters")


if __name__ == "__main__":
    main()
