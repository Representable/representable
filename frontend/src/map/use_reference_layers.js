import { reactive } from "vue";
import {
  addReferenceLayers,
  listBoundaryLayers,
  listDemographics,
  listElections,
  showDemographicShading,
  showElectionShading,
  showOnlyBoundaryLayer,
  showUploadedDistrictPlan,
} from "./reference_layers.js";

/** State behind the layer switches. getMap is read lazily because the map is created on mount. */
export function useReferenceLayers(getMap, { stateAbbreviation, mapboxAccountName }) {
  const boundaryLayers = listBoundaryLayers(stateAbbreviation, mapboxAccountName);
  const selection = reactive({ boundaryLayerId: null, electionId: null, demographicId: null });

  return {
    boundaryLayers,
    elections: listElections(stateAbbreviation),
    demographics: listDemographics(stateAbbreviation),
    selection,
    addToMap: () => addReferenceLayers(getMap(), { stateAbbreviation, mapboxAccountName, selection }),
    selectBoundaryLayer(layerId) {
      selection.boundaryLayerId = layerId;
      showOnlyBoundaryLayer(getMap(), boundaryLayers.map((layer) => layer.id), layerId);
      if (layerId !== null) mixpanel.track("Clicked on data layer", { layer: layerId });
    },
    selectElection(electionId) {
      selection.electionId = electionId;
      showElectionShading(getMap(), stateAbbreviation, electionId);
    },
    selectDemographic(censusColumn) {
      selection.demographicId = censusColumn;
      showDemographicShading(getMap(), censusColumn);
    },
    async uploadDistrictPlan(changeEvent) {
      const [file] = changeEvent.target.files;
      if (file) showUploadedDistrictPlan(getMap(), JSON.parse(await file.text()));
    },
  };
}
