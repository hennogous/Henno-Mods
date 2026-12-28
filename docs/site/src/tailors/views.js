import { story } from "./story.js"
import { mapView } from "./map.js"
import { sales } from "./sales.js"
export function initial(view) {
  switch (view) {
    case "story":
      return { step: 0, branch: 1, improved: 1, tier: 0, silk: 1, civic: 1 }
    case "map":
      return { tiles: [2, 1, 2, 2, 2, 2], selected: -1 }
    case "sales":
      return { population: 12, buyer: 0, venue: 0, supply: 2, route: 0 }
  }
}
export function render(view, state) {
  return { story, map: mapView, sales }[view](state)
}
