/*
 * Which census units make up a community, how clicks change that, and undoing.
 * The selection is one object: unit ID to {population, bounds}.
 */
import { computed, ref, shallowRef } from "vue";
import { mergeBounds } from "./unit_selection_map.js";

// the contiguity data and exports are not built for larger communities
export const MAXIMUM_UNITS = 4000;

/** Whether the selected block groups touch each other, going by the neighbours of each. */
function isContiguous(unitIds, neighboursById) {
  const remaining = new Set(unitIds);
  const toVisit = [unitIds[0]];
  remaining.delete(unitIds[0]);
  while (toVisit.length) {
    for (const neighbourId of neighboursById[toVisit.pop()]?.adj_geoids ?? []) {
      if (remaining.delete(neighbourId)) toVisit.push(neighbourId);
    }
  }
  return remaining.size === 0;
}

const areDisjoint = (first, second) =>
  first[2] < second[0] || second[2] < first[0] || first[3] < second[1] || second[3] < first[1];

export function useUnitSelection(initialSelection) {
  const selection = shallowRef(initialSelection);
  const history = shallowRef([]);
  const tool = ref("draw");
  const isToolbarOpen = ref(true);
  const radius = ref(0);
  const warningKey = ref("");
  // neighbours of each block group, when the server has them
  const blockGroupNeighbours = shallowRef(null);

  const unitIds = computed(() => Object.keys(selection.value));
  const population = computed(() => Object.values(selection.value).reduce((total, unit) => total + unit.population, 0));

  const replaceWith = (nextSelection) => {
    history.value = [...history.value, selection.value];
    selection.value = nextSelection;
  };

  /** Erase removes. Draw adds, and at the smallest selection size a second click also removes. */
  const applyClick = (units, unitType) => {
    const isToggling = radius.value === 0 && units[0].id in selection.value;
    const isErasing = tool.value === "erase" || isToggling;

    const nextSelection = { ...selection.value };
    let changedCount = 0;
    for (const { id, ...unit } of units) {
      if ((id in nextSelection) !== isErasing) continue;
      changedCount += 1;
      if (isErasing) delete nextSelection[id];
      else nextSelection[id] = unit;
    }
    if (!changedCount) return;
    const nextIds = Object.keys(nextSelection);
    if (nextIds.length > MAXIMUM_UNITS) {
      warningKey.value = "too_large";
      return;
    }

    const previousUnits = Object.values(selection.value);
    let hasGap = false;
    if (blockGroupNeighbours.value && unitType === "BG") {
      hasGap = nextIds.length > 0 && !isContiguous(nextIds, blockGroupNeighbours.value);
    } else if (!isErasing && previousUnits.length) {
      // without neighbour data, only a click clearly apart from the rest is caught
      hasGap = areDisjoint(
        mergeBounds(units.map((unit) => unit.bounds)),
        mergeBounds(previousUnits.map((unit) => unit.bounds)),
      );
    }
    warningKey.value = hasGap ? "gap_warning" : "";
    replaceWith(nextSelection);
  };

  const undo = () => {
    if (!history.value.length) {
      warningKey.value = "nothing_to_undo";
      return;
    }
    selection.value = history.value.at(-1);
    history.value = history.value.slice(0, -1);
    warningKey.value = "";
  };

  /** Forgets everything, as when switching between unit types. */
  const reset = () => {
    selection.value = {};
    history.value = [];
    warningKey.value = "";
  };

  return { selection, unitIds, population, tool, isToolbarOpen, radius, warningKey, blockGroupNeighbours, applyClick, undo, reset, clear: () => replaceWith({}) };
}
