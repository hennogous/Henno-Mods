// Each diagram supplies its own icons, materials and verbatim design rules.
const { key, icons, materials, rules, quarterName } = JSON.parse(
  document.getElementById("design").textContent,
)
const bakers = key === "bakers",
  tailors = key === "tailors",
  apoths = key === "apothecaries"
const [focus, accent, tint, edge, card] = bakers
  ? ["food", "#80af22", "#e5f1d2", "#b6d685", "#c6df9e"]
  : tailors
    ? ["culture", "#ae2ac4", "#f4e3f7", "#dba1e4", "#e8b6ef"]
    : ["science", "#087eb3", "#dceff9", "#87c4e3", "#aad9f3"]
const returns = bakers ? "culture" : focus,
  firstReturn = bakers ? "food" : tailors ? "production" : "faith"
const colors = {
  food: "#80af22",
  science: "#008cca",
  production: "#e68402",
  faith: "#8aabd8",
  culture: "#ac29c8",
}
const [first, second, third] = bakers
  ? ["Mill", "Bakery", "Café"]
  : tailors
    ? ["Textile Workshop", "Tailor", "Fashion House"]
    : ["Herbalist", "Apothecary", "Alchemist"]
const unlock = bakers ? "Urbanization" : tailors ? "Opera and Ballet" : "Chemistry"
const customers = {
  // Name, host, district icon, service icon, service, building stage, optional service index.
  market: ["Market", "Commercial Hub", "hub", bakers ? "inn" : "", bakers ? "Innkeeper" : "", 3],
  ...(bakers
    ? {
        granary: ["Granary", "City Center", "city", "store", "Storekeeper", 2],
        zoo: ["Zoo", "Entertainment Complex", "complex", "grounds", "Groundskeeper", 4, 0],
        wheel: ["Ferris Wheel", "Water Park", "park", "ride", "Ride Technician", 4, 1],
        garden: ["Conservatory", "Leugi’s Garden", "gardenDistrict", "hort", "Horticulturist", 4, 2],
      }
    : tailors
      ? {
          lighthouse: ["Lighthouse", "Harbor", "harbor", "dock", "Dockmaster", 2],
          temple: ["Temple", "Holy Site", "holy", "sacristan", "Sacristan", 3],
          amphitheater: ["Amphitheater", "Theater Square", "theater", "manager", "Stage Manager", 4, 0],
          bolshoi: ["Bolshoi Theatre", "", "", "dancer", "Ballet Dancer", 4, 1],
          broadway: ["Broadway", "", "", "actor", "Musical Actor", 4, 2],
          sydney: ["Sydney Opera House", "", "", "singer", "Opera Singer", 4, 3],
        }
      : {
          shrine: ["Shrine", "Holy Site", "holy", "bearer", "Incense Bearer", 2],
          armory: ["Armory", "Encampment", "encampment", "surgeon", "Surgeon", 3],
          university: ["University", "Campus", "campus", "pharmacologist", "Pharmacologist", 4, 0],
        }),
}
const upstream = bakers ? "granary" : tailors ? "lighthouse" : "shrine"
const lower = tailors ? "temple" : "armory"
const right = Object.keys(customers).filter((k) => customers[k][5] === 4)
const [firstIcon, secondIcon, thirdIcon] = bakers
  ? ["water", "bakery", "cafe"]
  : tailors
    ? ["workshop", "tailor", "fashion"]
    : ["herbalist", "apothecary", "alchemist"]
const sections = {
  quarter: [quarterName, "quarter", rules.quarter, ["first", "base", "specialty", "lights"]],
  base: [
    "Base materials",
    materials.base[0][0],
    rules.materials.slice(0, 2),
    ["first", "mc", upstream],
  ],
  specialty: [
    "Specialty materials",
    materials.specialty[0][0],
    rules.materials.slice(2),
    ["third", "mc"],
  ],
  mc: ["Monopolies & Corporations", "", rules.materials, ["base", "specialty"]],
  first: [
    bakers ? "Water Mill or Wind Mill" : first,
    firstIcon,
    rules.first,
    ["base", upstream, "second", "third"],
  ],
  second: [second, secondIcon, rules.second, ["first", "market", ...(bakers ? [] : [lower]), "routes"]],
  third: [third, thirdIcon, rules.third, ["first", "specialty", ...right, "routes"]],
  local: [
    "Local exchanges",
    firstIcon,
    [rules.first.at(-3), rules.second[4], rules.third[4]],
    ["first", "second", "third"],
  ],
  specialists: [
    "Quarter specialists",
    "citizen",
    [rules.second[5], rules.third[7]],
    ["second", "third"],
  ],
  routes: [
    "Incoming trade routes",
    "trader",
    [rules.second.at(-1), rules.third.at(-1)],
    ["second", "third"],
  ],
  unlock: [
    unlock,
    bakers ? "urban" : tailors ? "opera" : "chemistry",
    rules.third.slice(10, -1),
    [...right.map((k) => customers[k][3]), "third"],
  ],
  lights: ["City Lights", "quarter", rules.quarter.slice(-2), ["quarter"]],
}
const serviceSupplier = new Map()
for (const [id, [name, district, host, job, title, stage, index]] of Object.entries(customers)) {
  const source = rules[["first", "second", "third"][stage - 2]]
  const building = source[stage === 4 ? 9 : stage === 3 ? 7 : source.length - 2]
  const rule = stage === 4 ? source[10 + index] : source.at(stage === 2 ? -1 : -2)
  const owner = ["first", "second", "third"][stage - 2]
  const adjacency = rules.quarter[stage === 2 || (bakers && id === "market") ? 6 : 7]
  sections[id] = [
    name,
    id === "garden" ? "" : id,
    [...(district ? [adjacency] : []), building, ...(job ? [rule] : [])],
    [owner, ...(job ? [job] : [])],
  ]
  if (job) {
    serviceSupplier.set(job, owner)
    sections[job] = [title, job, [rule], [id, owner, stage === 4 ? "specialty" : "base"]]
  }
}
const defaults = () => ({
  base: 1,
  specialty: 1,
  pop: 12,
  mill: "both",
  animals: true,
  mods: false,
  example: false,
})

root.style.setProperty("--accent", accent)
root.style.setProperty("--heading", bakers ? "#527122" : tailors ? "#782384" : "#12668a")
function render() {
  v =
    "<defs>" +
    Object.entries(icons)
      .map(
        ([k, url]) =>
          '<symbol id="i' +
          k +
          '" viewBox="0 0 100 100"><image href="' +
          url +
          '" width="100" height="100"/></symbol>',
      )
      .join("") +
    "</defs>"
  const { animals, mods, pop, mill, example } = state
  const market = example ? +(pop / 10).toFixed(1) : "0.1n",
    five = example ? Math.floor(pop / 5) : "(n/5)"
  group("quarter", () => {
    box(530, 445, 1257, 911, tint, edge, 11, 76, "12 11", "backdrop")
    hit(1320, 878, 276, 406)
    ic(1457, 985, "quarter", 189)
    text(1457, 1134, quarterName.split(" ")[0], apoths ? 35 : 40)
    text(1457, 1192, "Quarter", 40)
    text(1428, 1258, "Main yield focus:", 22)
    ic(1558, 1250, focus, 38)
  })
  for (const [id, x, w, split, rx, ix, title, imps] of [
    [
      "base",
      apoths ? 425 : 502,
      apoths ? 537 : 460,
      765,
      apoths ? 595 : 632,
      862,
      "Base materials",
      apoths
        ? ["plantation", ...(animals ? ["camp"] : []), ...(mods ? ["boats", "mine"] : [])]
        : ["farm", "plantation", "pasture"],
    ],
    [
      "specialty",
      1356,
      545,
      1554,
      1726,
      1456,
      "Specialty materials",
      bakers ? ["plantation", "camp", "mine"] : tailors ? ["plantation", "mine"] : ["mine"],
    ],
  ]) {
    group(id, () => {
      box(x, 59, w, 260, beige, ochre, 3, 22)
      text(x + w / 2, 97, title, 24)
      text(rx, 139, "Resources", 21, ochre)
      text(ix, 139, "Improvements", 21, ochre)
      v +=
        '<path d="M' +
        split +
        ' 119v188" stroke="' +
        ochre +
        '" stroke-dasharray="1 5" stroke-width="2.6" stroke-linecap="round"/>'
      let list = materials[id].filter((r) => (animals || !r[3]) && (mods || !r[2] || r[2] === "CSC"))

      if (bakers && !mods) {
        const order = (
          id === "base"
            ? "BANANAS CSC_FLAX CATTLE MAIZE RICE WHEAT"
            : "COCOA COFFEE WINE HONEY OLIVES SALT SUGAR SPICES TEA"
        ).split(" ")
        list.sort((a, b) => order.indexOf(a[0]) - order.indexOf(b[0]))
        if (list.length === 9) {
          ic(1847, 118, "TEA", 71, "Tea")
          list.pop()
        }
      }
      const maxCols = id === "base" && !apoths ? 3 : 4
      const cols =
        list.length > 16
          ? 6
          : list.length > 8
            ? maxCols === 3
              ? 5
              : 6
            : list.length <= 4
              ? 2
              : maxCols
      const rows = Math.ceil(list.length / cols)
      const spacing = Math.min(79, (maxCols === 3 ? 246 : 320) / cols, 158 / rows)
      list.forEach(([k, name, m, a], i) => {
        const j = i % cols,
          count = Math.min(cols, list.length - i + j)
        ic(
          rx + (j - (count - 1) / 2) * spacing,
          232 + (Math.floor(i / cols) - (rows - 1) / 2) * spacing,
          k,
          spacing - 2,
          name + (m ? " · " + m : "") + (a ? " · Include animal resources" : ""),
        )
      })
      const shown = imps.filter((k) => animals || (k !== "camp" && (k !== "pasture" || tailors)))
      shown.forEach((k, i) => {
        const single = shown.length === 1 || (shown.length === 3 && i === 2)
        ic(
          ix + (single ? 0 : i % 2 ? 34 : -34),
          shown.length < 3 ? 231 : i < 2 ? 196 : 271,
          k,
          70,
          k === "boats" ? "Fishing Boats" : k[0].toUpperCase() + k.slice(1),
        )
      })
    })
  }
  group("mc", () => {
    box(1082, 59, 167, 262, beige, ochre, 2, 20, "9 8")
    text(1166, 90, "Optional from", 18, muted, 500)
    text(1166, 115, "Monopolies &", 18, muted)
    text(1166, 140, "Corporations", 18, muted)
    ic(1145, 211, "industry", 48, "Industry")
    ic(1145, 264, "corporation", 48, "Corporation")
    text(1194, 220, "×2", 25)
    text(1194, 273, "×3", 25)
  })
  group(
    "mc",
    () =>
      arrow(
        [
          [1081, 239],
          [964, 239],
        ],
        ochre,
        true,
        3,
      ),
    "baseMode",
  )
  group(
    "mc",
    () =>
      arrow(
        [
          [1251, 239],
          [1354, 239],
        ],
        ochre,
        true,
        3,
      ),
    "specialtyMode",
  )
  for (const [x, y] of [
    [1166, 407],
    [446, 935],
    [1868, 1006],
    [bakers ? 1120 : 950, 1398],
  ])
    text(x, y, "Adjacent", 27, "#aaa")
  for (const [key, x, rx] of [
    ["base", 855, 658],
    ["specialty", 1456, 1654],
  ]) {
    group(
      key,
      () => {
        hit(x - 84, 322, 168, 216)
        both([x, 323], [x, 539])
        yld(x + 47, 378, state[key], "production gold")
        yld(x + 47, 497, state[key], focus)
      },
      key + "Supply",
    )
    group(
      "quarter",
      () => {
        hit(rx - (key === "base" ? 89 : 20), 326, 118, 104)
        band(rx, 338, 90, orange, 85)
        yld(rx + (key === "base" ? -52 : 52), 380, 1, "production")
      },
      key + "Border",
    )
  }
  group(
    bakers ? "first" : "quarter",
    () => {
      for (const [key, x, y, icon, condition] of [
        ["water", 447, 406, "grass", "per 2 river segments"],
        ["wind", 635, 516, "hills", "on Hills"],
      ]) {
        if (!bakers && key === "wind") continue
        if (mill !== "both" && mill !== key) continue
        hit(x - 95, y - 64, 190, 135)
        text(x, y - 35, bakers ? labels[key] : "River", 22, muted)
        ic(x - 37, y, icon, 62, key === "water" ? "River" : "Hills")
        if (key === "water")
          v += `<path transform="translate(${x - 37} ${y})" d="M10 -18L-10 -5L9 5L-10 18" stroke="#52bfff" stroke-width="6" stroke-linejoin="round" fill="none"/>`
        yld(x + 34, y, 1, "production")
        text(x, y + 60, condition, 18, muted, 600)
      }
    },
    "terrain",
    !bakers
      ? "Quarter · +1 Production per two adjacent river segments"
      : "Water Mill · +1 Production per two adjacent river segments. Wind Mill · +1 Production on Hills.",
  )
  group("first", () => {
    box(740, 545, 230, 271, card, accent, 8, 24)
    if (!bakers) {
      ic(855, 621, firstIcon, 112)
      if (tailors) {
        text(855, 710, "Textile", 30)
        text(855, 743, "Workshop", 30)
      } else text(855, 725, first, 33)
    } else if (mill === "both") {
      ic(805, 601, "water", 86)
      ic(805, 700, "wind", 90)
      ;["Water", "Mill", "or", "Wind", "Mill"].forEach((n, i) =>
        text(899, 597 + i * 33, n, 24, ink, i === 2 ? 450 : 650),
      )
    } else {
      ic(855, 635, mill, 142)
      text(855, 739, labels[mill], 29)
    }
    mini(844, 774, "−2", "gold")
  })
  for (const [id, x, y, name, g, icon] of [
    ["second", 855, 990, second, 2, secondIcon],
    ["third", 1456, 545, third, 3, thirdIcon],
  ]) {
    group(id, () => {
      box(x - 115, y, 230, 271, card, accent, 8, 24)
      ic(x, y + 59, icon, 100)
      text(x, y + 142, name, name.length > 10 ? 28 : name.length > 7 ? 32 : 35)
      yld(x - 43, y + 187, 1, "amenity")
      yld(x + 43, y + 187, 1, "citizen")
      mini(x - 11, y + 229, "−" + g, "gold")
    })
  }
  group(
    "local",
    () => {
      hit(978, 603, 355, 100)
      both([976, 681], [1335, 681])
      yld(1041, 639, 1, "production gold")
      yld(1278, 652, 1, focus)
    },
    "thirdLocal",
  )
  group(
    "local",
    () => {
      hit(760, 822, 187, 160)
      both([855, 822], [855, 984])
      yld(801, 861, 1, "production gold")
      yld(801, 949, 1, focus)
    },
    "secondLocal",
  )
  group("routes", () => {
    box(1083, 812, 147, 156, "#e9e9e9", "#5c5c5c", 2.8, 20, "3 4")
    ic(1156, 862, "trader", 65)
    text(1156, 917, "Trade routes", 18)
    text(1156, 942, "to the city", 18)
  })
  group(
    "routes",
    () => {
      hit(1232, 694, 101, 186)
      both([1226, 815], [1336, 751], muted, true)
      yld(1280, 723, 1, "production gold", 22)
      yld(1280, 843, 1, focus + " amenity", 22)
    },
    "thirdTrade",
  )
  group(
    "routes",
    () => {
      hit(977, 889, 103, 206)
      both([1087, 959], [978, 1018], muted, true)
      yld(1029, 930, 1, focus + " amenity", 22)
      yld(1029, 1051, 1, "production gold", 22)
    },
    "secondTrade",
  )
  group("specialists", () => {
    box(1083, 1052, 147, 211, tint, accent, 2.6, 20, "3 5")
    ic(1156, 1096, "citizen", 41)
    text(1156, 1148, "Specialists", 20)
    v += '<g class="contribution" data-for="second">'
    yld(bakers ? 1156 : 1125, 1178, 2, focus, 19)
    if (!bakers) yld(1186, 1178, 1, "gold", 19)
    v += '</g><g class="contribution" data-for="third">'
    yld(1156, 1208, 1, focus, 19)
    yld(1156, 1238, bakers ? 1 : 2, bakers ? "culture" : "gold", 19)
    v += "</g>"
  })

  for (const [id, y] of [
    [upstream, 786],
    ["market", 1065],
  ]) {
    group(
      id,
      () => {
        hit(389, y - 68, 128, 141)
        band(507, y - 12, 180, colors[id === upstream ? firstReturn : focus], 105)
        band(401, y + 12, 0, yellow, 106)
        yld(451, y - 46, 1, id === upstream ? firstReturn : focus)
        yld(451, y + 45, 1, "gold")
      },
      id + "DistrictSale",
    )
  }
  // Separate host districts from the customers drawn inside them.
  group(
    upstream,
    () => {
      box(63, 600, 319, 254, paper, gray, 3, 25)
      ic(138, 796, customers[upstream][2], 77)
      text(265, 805, customers[upstream][1], 24)
    },
    customers[upstream][2],
    customers[upstream][1],
  )
  group(upstream, () => {
    box(89, 624, 267, 113, "#f1f1f1", gray, 2.8, 15)
    ic(155, 682, upstream, 88)
    text(270, 692, customers[upstream][0], 24)
  })
  group(
    upstream,
    () => {
      hit(359, 603, 373, 106)
      both([359, 681], [735, 681])
      yld(452, 653, 1, firstReturn)
      yld(656, 639, 1, "production gold")
    },
    upstream + "Sale",
  )
  group(
    "market",
    () => {
      box(63, 1004, 319, 260, paper, gray, 3, 25)
      ic(130, 1063, "hub", 78)
      text(269, 1057, "Commercial", 23)
      text(269, 1089, "Hub", 23)
    },
    "hub",
    "Commercial Hub",
  )
  group("market", () => {
    box(89, 1122, 267, 113, "#f1f1f1", gray, 2.8, 15)
    ic(159, 1178, "market", 92)
    text(268, 1188, "Market", 25)
  })
  group(
    "market",
    () => {
      hit(359, 1145, 373, 112)
      both([359, 1179], [735, 1179])
      yld(452, 1213, market, focus)
      yld(652, 1223, market, "production gold")
    },
    "marketSale",
  )
  function civic(x, y, k, title, h = 122) {
    box(x - 87, y, 174, h, "#f6ebf4", plum, 3.8, 24, "3 4")
    ic(x, y + 47, k, 64)
    title.forEach((s, i) => text(x, y + 99 + i * 25, s, 21, muted))
  }
  function dotted(x, y, end) {
    arrow(
      [
        [x, y],
        [x, end],
      ],
      plum,
      true,
      5,
    )
  }
  if (bakers) {
    group("store", () => {
      civic(221, 351, "feudal", ["Feudalism"])
      dotted(221, 476, 620)
      box(116, 501, 212, 59, "var(--page)", "none", 0, 0, "", "")
      text(188, 529, "+10%", 24, muted)
      yld(274, 520, 1, "engineer", 22)
      text(221, 554, "growth in the city", 15, muted)
    })
    group("inn", () => {
      civic(223, 1391, "faires", ["Medieval", "Faires"], 162)
      dotted(223, 1388, 1239)
      yld(153, 1314, 2, "housing")
      yld(288, 1314, 1, "citizen")
      text(288, 1350, "Innkeeper", 15, ink, 500)
    })
    group("unlock", () => civic(2121, 802, "urban", [unlock]))
    group("unlock", () => dotted(2121, 798, 734), "upperUnlock")
    group("unlock", () => dotted(2121, 928, 1000), "lowerUnlock")
    group(
      "zoo",
      () => {
        box(1961, 415, 319, 314, paper, gray, 3, 25)
        ic(2024, 612, "complex", 77)
        text(2162, 605, "Entertainment", 23)
        text(2162, 638, "Complex", 23)
      },
      "complex",
      "Entertainment Complex",
    )
    group("zoo", () => {
      box(1986, 437, 269, 113, "#f1f1f1", gray, 2.8, 15)
      ic(2069, 492, "zoo", 89)
      text(2176, 503, "Zoo", 25)
    })
    group(
      "wheel",
      () => {
        box(1961, 1005, 319, 314, paper, gray, 3, 25)
        ic(2037, 1196, "park", 77)
        text(2167, 1205, "Water Park", 24)
      },
      "park",
      "Water Park",
    )
    group("wheel", () => {
      box(1986, 1027, 269, 113, "#f1f1f1", gray, 2.8, 15)
      ic(2059, 1083, "wheel", 89)
      text(2168, 1077, "Ferris", 25)
      text(2168, 1111, "Wheel", 25)
    })
    group(
      "garden",
      () => {
        box(1961, 1358, 319, 239, "#f6f6f6", gray, 2, 20, "9 8")
        text(2120, 1473, "Optional from", 18, muted, 500)
        text(2120, 1501, "Leugi’s Garden District", 18, muted)
      },
      "gardenDistrict",
      "Garden District",
    )
    group("garden", () => {
      box(1986, 1380, 269, 52, "#eee", "#bbb", 2, 14, "9 8")
      text(2120, 1415, "Conservatory", 21, "#777")
    })
    for (const [id, y] of [
      ["zoo", 684],
      ["wheel", 1274],
      ["garden", 1552],
    ]) {
      const [, , , serviceId, title] = customers[id]
      group(serviceId, () => {
        hit(1968, y - 32, 305, 66)
        yld(2011, y, 2, "tourism", 20)
        text(2121, y + 6, title, 17, muted)
        yld(2232, y, 1, "citizen", 20)
      })
    }
  } else {
    const firstJob = customers[upstream][3],
      lowerJob = customers[lower][3]
    group(firstJob, () => {
      civic(
        221,
        321,
        tailors ? "naval" : "mysticism",
        tailors ? ["Naval", "Tradition"] : ["Mysticism"],
        tailors ? 147 : 122,
      )
      dotted(221, tailors ? 471 : 446, 620)
      hit(65, 480, 306, 96)
      mini(129, 515, tailors ? "+20%" : "+10%", firstReturn)
      text(127, 554, tailors ? "naval units" : "in the city", 17, muted)
      if (tailors) text(127, 578, "through Renaissance", 15, muted)
      yld(306, 515, 1, "citizen")
      text(305, 557, customers[upstream][4], 17, ink, 500)
    })
    // The second per-Citizen customer sits directly below the third-stage building.
    const [, hostName, host] = customers[lower]
    group(
      lower,
      () => {
        box(687, 1500, 566, 150, paper, gray, 3, 25)
        ic(1036, 1575, host, 76, hostName)
        text(1158, 1582, hostName, 23)
      },
      host,
      hostName,
    )
    group(lower, () => {
      box(721, 1519, 267, 113, "#f1f1f1", gray, 2.8, 15)
      ic(780, 1575, lower, 88)
      text(899, 1583, customers[lower][0], 25)
    })
    group(
      lower,
      () => {
        hit(714, 1267, 245, 248)
        both([855, 1267], [855, 1515])
        yld(775, 1312, market, "production gold", 22)
        yld(775, 1460, market, focus, 22)
      },
      lower + "Sale",
    )
    group(
      lower,
      () => {
        hit(990, 1374, 226, 115)
        band(1086, 1385, 90, colors[focus], 85)
        band(1110, 1470, -90, yellow, 85)
        yld(1030, 1430, 1, focus, 20)
        yld(1162, 1430, 1, "gold", 20)
      },
      lower + "DistrictSale",
    )
    group(lowerJob, () => {
      civic(266, 1512, tailors ? "divine" : "gunpowder", tailors ? ["Divine Right"] : ["Gunpowder"])
      arrow(
        [
          [356, 1575],
          [717, 1575],
        ],
        plum,
        true,
        5,
      )
      hit(368, 1466, 290, 196)
      if (tailors) mini(523, 1536, "+10%", "faith")
      else text(530, 1545, "+10 HP per turn", 22)
      yld(460, 1611, 1, "citizen")
      text(570, 1619, customers[lower][4], 19, ink, 500)
    })
    const id = right[0],
      job = customers[id][3]
    group(
      id,
      () => {
        box(1961, 415, 319, 254, paper, gray, 3, 25)
        ic(2023, 610, customers[id][2], 77)
        text(2164, 617, customers[id][1], 23)
      },
      customers[id][2],
      customers[id][1],
    )
    group(id, () => {
      box(1986, 437, 269, 113, "#f1f1f1", gray, 2.8, 15)
      ic(2038, 493, id, 83)
      text(2157, 502, customers[id][0], tailors ? 21 : 24)
    })
    group(job, () => {
      hit(1964, 680, 315, 120)
      dotted(2121, 798, 680)
      if (tailors) yld(2048, 727, 2, "tourism")
      else mini(2035, 727, "+10%", "science")
      yld(2200, 727, 1, "citizen")
      text(2201, 765, customers[id][4], 17, ink, 500)
    })
    group("unlock", () =>
      civic(
        2121,
        802,
        tailors ? "opera" : "chemistry",
        tailors ? ["Opera and", "Ballet"] : ["Chemistry"],
        tailors ? 146 : 122,
      ),
    )
    if (tailors) {
      group("unlock", () => dotted(2121, 951, 1014), "wonderUnlock")
      right.slice(1).forEach((w, i) => {
        const [name, , , serviceId, title] = customers[w],
          y = 1018 + i * 198
        group(w, () => {
          box(1961, y, 319, 175, paper, gray, 3, 23)
          ic(2025, y + 55, w, 86, name)
          const words = w === "sydney" ? ["Sydney", "Opera House"] : [name]
          words.forEach((s, j) => text(2164, y + (words.length === 1 ? 62 : 46) + j * 30, s, 22))
        })
        group(serviceId, () => {
          hit(1965, y + 100, 311, 70)
          yld(2013, y + 136, 2, "tourism", 20)
          text(2164, y + 143, title, 19, muted)
        })
      })
    }
  }
  group(
    "third",
    () => {
      hit(1580, 603, 138, 103)
      arrow([
        [1680, 681],
        [1577, 681],
      ])
      yld(1651, 639, five, "production gold", 22)
    },
    "thirdSale",
  )
  group(
    "quarter",
    () => {
      hit(1810, 609, 141, 150)
      band(1824, 669, 0, colors[returns], 106)
      band(1929, 700, 180, yellow, 106)
      yld(1873, 639, 1, returns)
      yld(1873, 733, 1, "gold")
    },
    "leisureSale",
  )

  const levels = bakers ? [493, 1083, 1406] : tailors ? [493, 1073, 1271, 1469] : [493]
  right.forEach((id, i) => {
    const y = levels[i]
    group(
      id,
      () => {
        hit(1720, y - 48, 237, 96)
        arrow(
          [
            [1680, 681],
            [1717, 681],
            [1717, y],
            [i && tailors ? 1957 : 1984, y],
          ],
          ink,
          id === "garden",
        )
        yld(1873, y + (i ? 36 : -28), five, returns)
      },
      id + "Sale",
    )
  })
  group("lights", () => {
    box(1280, 1501, 353, 143, paper, gray, 2, 18, "10 8")
    text(1456, 1625, "Optional from City Lights", 17, muted, 500)
  })
  for (const [x, a, b, k] of [
    [1370, "Rural", "Community", "production"],
    [1545, "Urban", "Borough", "gold"],
  ]) {
    group(
      "lights",
      () => {
        box(x - 72, 1519, 144, 75, "#eee", "#bbb", 2, 15, "8 7")
        text(x, 1549, a, 20, muted)
        text(x, 1577, b, 20, muted)
        band(x - 12, 1385, 90, colors[focus], 85)
        band(x + 12, 1470, -90, k === "gold" ? yellow : orange, 85)
        yld(x - 53, 1430, 1, focus, 19)
        yld(x + 51, 1430, 1, k, 19)
      },
      k === "gold" ? "borough" : "rural",
      a + " " + b,
    )
  }
  clearTrace()
  map.innerHTML = v
}
// Each row is a single relationship. Direct neighbours stay legible without
// recursively illuminating every other sale made by the same building.
const links = [
  "base first baseSupply",
  "specialty third specialtySupply",
  "base quarter baseBorder",
  "specialty quarter specialtyBorder",
  "base mc baseMode",
  "specialty mc specialtyMode",
  bakers ? "first terrain quarter" : "terrain quarter",
  "first second secondLocal",
  "first third thirdLocal",
  "second routes secondTrade",
  "third routes thirdTrade",
  "second specialists",
  "third specialists",

  "lights rural quarter",
  "lights borough quarter",
].map((l) => l.split(" "))
const extras = {
  mc: "baseSupply specialtySupply first third",
  baseMode: "baseSupply first",
  specialtyMode: "specialtySupply third",
  specialists: "second third",
}
for (const [id, [name, district, host, job, title, stage]] of Object.entries(customers)) {
  const owner = ["first", "second", "third"][stage - 2]
  const sale = id + "Sale"
  if (host) links.push(["quarter", host, stage === 4 ? "leisureSale" : id + "DistrictSale"])
  const row = [id, owner, sale]
  if (stage === 4) row.push("thirdSale", "unlock")
  if (job) row.push(job)
  if (!host) row.push("wonderUnlock")
  if (id === "zoo") row.push("upperUnlock")
  if (id === "wheel" || id === "garden") row.push("lowerUnlock")
  links.push(row)
  if (job && host) extras[job] = host
  if (id === "garden") {
    extras.gardenDistrict = id
    extras.garden = host
  }
}
const prose = (i) =>
  esc(i.trim().replace(/^\* /, ""))
    .replace(/\{\{(\w+)\}\}/g, (_, k) => (icons[k] ? img(k) : ""))
    .replace(/\s+/g, " ")
const jumpTo = (id) => '<button data-go="' + id + '">' + sections[id][0] + "</button>"
const btn = (k, x, s, pressed = state[k] === x) =>
  '<button data-opt="' + k + '" data-val="' + x + '" aria-pressed="' + pressed + '">' + s + "</button>"
const tier = (k) =>
  "<h3>" +
  (k === "base" ? "Base" : "Specialty") +
  ' improvement</h3><div class="inline">' +
  [1, 2, 3].map((n, i) => btn(k, n, ["Standard", "Industry", "Corporation"][i])).join("") +
  "</div><p>+" +
  state[k] +
  " " +
  img("production") +
  " Production and +" +
  state[k] +
  " " +
  img("gold") +
  " Gold to the improvement. +" +
  state[k] +
  " " +
  img(focus) +
  " " +
  labels[focus] +
  " to the " +
  (k === "base" ? first : third) +
  ".</p>"
function supplyNote(id) {
  const supplier =
    serviceSupplier.get(id) ?? (id === "unlock" ? "third" : id === upstream ? "first" : id)
  const base = "an adjacent improved Base Material"
  const specialty = "an adjacent improved Specialty Material"
  const notes = {
    first:
      `The ${first} needs ${base} for supply.` + (bakers ? " A Mill can supply only one Granary." : ""),
    second: `The ${second} needs ${base} for supply.`,
    third: `The ${third} needs both ${base} and ${specialty} for supply.`,
  }
  if (id === "routes") return notes.second + " " + notes.third
  if (!notes[supplier]) return ""
  const context =
    serviceSupplier.has(id) || id === "unlock"
      ? ""
      : " Ordinary adjacent building exchanges do not require material supply."
  return notes[supplier] + context
}

function show(id, keep = false) {
  const pos = keep ? dialog.scrollTop : 0
  clearTrace()
  selected = id
  const [title, key, refs, more] = sections[id]
  $("badge").innerHTML = key ? img(key, serviceSupplier.has(id) ? "service" : "") : ""
  $("name").textContent = title
  const customer = customers[id]
  $("subtitle").textContent = customer?.[1] || ""
  let html = ""
  if (["base", "specialty"].includes(id)) {
    html =
      '<p>An asterisk marks resources that require the animal setting. These filters apply to both material groups.</p><div class="inline">' +
      btn(
        "animals",
        !state.animals,
        (state.animals ? "✓ " : "") + "Include animal resources",
        state.animals,
      ) +
      btn("mods", !state.mods, (state.mods ? "✓ " : "") + "Resource mods", state.mods) +
      "</div>"
    html +=
      '<h3>Resources shown</h3><div class="grid">' +
      materials[id]
        .filter((r) => (!r[3] || state.animals) && (!r[2] || r[2] === "CSC" || state.mods))
        .map(
          ([k, s, m, a]) =>
            "<div>" +
            img(k, "") +
            "<span>" +
            s +
            (a ? " *" : "") +
            "<small>" +
            ({
              R2: "Resourceful 2",
              LAR: "Latin American Resources",
              CSC: "CSC",
              SO: "Sukritact’s Oceans",
              SR: "Sukritact’s Resources",
              CH: "Cannabis & Hemp",
            }[m] || "") +
            "</small></span></div>",
        )
        .join("") +
      "</div>"
    html +=
      "<small>These switches filter the diagram only. Selecting an improvement tier illustrates its yields where eligible.</small>" +
      tier(id)
  }
  if (id === "quarter")
    html =
      '<div class="rule">Each adjacent material resource grants Production. An improvement enables the separate material exchange.' +
      (bakers ? " A Mill is required for the river or Hills bonus." : "") +
      "</div>"
  if (id === "mc")
    html =
      "<p>Compare one eligible improvement of each type. The three exchange yields change together. Resource adjacency stays at +1 Production.</p>" +
      tier("base") +
      tier("specialty")
  if (bakers && id === "first")
    html =
      '<h3>Show in diagram</h3><div class="inline">' +
      btn("mill", "both", "Compare") +
      btn("mill", "water", "Water Mill") +
      btn("mill", "wind", "Wind Mill") +
      "</div><p>Both the Bakery and the Café require a Mill. The Water Mill gains +1 Production for every two adjacent river segments. The Wind Mill gains +1 Production on Hills instead.</p>"
  let calculator = ""

  if (customer && customer[5] >= 3) {
    calculator =
      '<div class="rule"><label for="pop">Customer city · <span id="pn"></span></label><input id="pop" type="range" min="1" max="50" value="' +
      state.pop +
      '"><div id="amount"></div><div class="inline" style="margin-top:10px">' +
      btn("example", true, "Use example on diagram") +
      btn("example", false, "Show formulas") +
      "</div></div>"
    const scaling =
      customer[5] === 4
        ? "Both sides count only full groups of five Citizens."
        : "Each Citizen counts toward both sides of the sale."
    calculator += `<small>n is the population of the customer’s city. ${scaling} The example uses the same population for all customer cities.</small>`
  }
  if (id === "local")
    html +=
      "<p>The " + second + " and the " + third + " each trade independently with the " + first + ".</p>"
  if (id === "specialists")
    html += "<p>Each building adds one slot. These yields go to Citizens working in the Quarter.</p>"
  html += "<h3>Design rules</h3>"
  const headings = customer ? [customer[1], customer[0], customer[4]].filter(Boolean) : []
  refs.forEach((rule, i) => {
    if (headings[i]) html += "<h4>" + headings[i] + "</h4>"
    html += "<p data-source>" + prose(rule) + "</p>"
  })
  html += calculator
  const note = supplyNote(id)
  if (note) html += '<aside class="rule">' + esc(note) + "</aside>"
  html += "<footer>" + more.map(jumpTo).join("") + "</footer>"
  $("body").innerHTML = html
  if ($("pop")) {
    function update() {
      state.pop = +$("pop").value
      let n = state.pop,
        a = +(n / 10).toFixed(1),
        b = Math.floor(n / 5)
      $("pn").textContent = n + (n === 1 ? " Citizen" : " Citizens")
      const byFive = customer[5] === 4,
        value = byFive ? b : a
      const target = byFive ? third : second,
        sent = byFive ? returns : focus
      $("amount").innerHTML =
        "<p><b>Per " +
        title +
        "</b>　+" +
        value +
        img("production") +
        " +" +
        value +
        img("gold") +
        " to the " +
        target +
        " and +" +
        value +
        img(sent) +
        " in return.</p>"
      if (state.example) render()
    }
    $("pop").oninput = update
    update()
  }
  if (!dialog.open) dialog.showModal()
  dialog.scrollTop = pos
}
$("body").onclick = (e) => {
  const b = e.target.closest("button")
  if (!b) return
  if (b.dataset.go) return show(b.dataset.go)
  let k = b.dataset.opt,
    val = k === "mill" ? b.dataset.val : JSON.parse(b.dataset.val)
  state[k] = val
  show(selected, true)
  render()
  const focus =
    $("body").querySelector('[data-opt="' + k + '"][data-val="' + val + '"]') ||
    $("body").querySelector('[data-opt="' + k + '"]')
  focus?.focus({ preventScroll: true })
}
state = defaults()
render()
