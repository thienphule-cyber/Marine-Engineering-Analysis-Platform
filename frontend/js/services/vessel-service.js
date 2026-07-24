/**
 * Vessel Service
 * Wraps all vessel analysis and design-management endpoints:
 * hydrostatics, stability, resistance/power, weight estimation,
 * and design CRUD/comparison (Module 1 + Module 3).
 */

import { apiGet, apiPost, apiPut, apiDelete } from './api.js';

/**
 * Run the full analysis pipeline (all modules) for a given vessel input.
 * @param {object} vesselInput - parametric vessel data from the input form
 * @returns {Promise<object>} combined analysis result
 */
export function runFullAnalysis(vesselInput) {
  return apiPost('/design/analyze', vesselInput);
}

/**
 * Run hydrostatics calculations only.
 * @param {object} vesselInput
 * @returns {Promise<object>}
 */
export function calculateHydrostatics(vesselInput) {
  return apiPost('/hydrostatics/calculate', vesselInput);
}

/**
 * Run stability calculations (GZ curve, GM) only.
 * @param {object} vesselInput
 * @returns {Promise<object>}
 */
export function calculateStability(vesselInput) {
  return apiPost('/stability/calculate', vesselInput);
}

/**
 * Run resistance and power calculations only.
 * @param {object} vesselInput
 * @returns {Promise<object>}
 */
export function calculateResistancePower(vesselInput) {
  return apiPost('/resistance/calculate', vesselInput);
}

/**
 * Run weight estimation calculations only.
 * @param {object} vesselInput
 * @returns {Promise<object>}
 */
export function calculateWeightEstimation(vesselInput) {
  return apiPost('/weight/calculate', vesselInput);
}

/* ---- Vessel type presets ---- */

/**
 * Fetch the available vessel type presets (survey vessel, fishing boat, etc.).
 * @returns {Promise<Array<{id: string, label: string, description: string, defaults: object}>>}
 */
export function getPresets() {
  return apiGet('/design/presets');
}

/* ---- Case studies (Module 5) ---- */

/**
 * Fetch reference case study vessels used for demonstration/validation.
 * @returns {Promise<Array<object>>}
 */
export function getCaseStudies() {
  return apiGet('/design/case-studies');
}

/**
 * Fetch a single case study by id.
 * @param {string} caseStudyId
 * @returns {Promise<object>}
 */
export function getCaseStudyById(caseStudyId) {
  return apiGet(`/design/case-studies/${caseStudyId}`);
}

/* ---- Design management (Module 3) ---- */

/**
 * Fetch all saved designs for the current session/user.
 * @returns {Promise<Array<{id: string, name: string, input: object, results: object}>>}
 */
export function listDesigns() {
  return apiGet('/design');
}

/**
 * Fetch a single saved design by id.
 * @param {string} designId
 * @returns {Promise<object>}
 */
export function getDesign(designId) {
  return apiGet(`/design/${designId}`);
}

/**
 * Save a new design (vessel input + computed results).
 * @param {{name: string, input: object, results: object}} design
 * @returns {Promise<object>} saved design with assigned id
 */
export function saveDesign(design) {
  return apiPost('/design', design);
}

/**
 * Update an existing saved design.
 * @param {string} designId
 * @param {{name?: string, input?: object, results?: object}} updates
 * @returns {Promise<object>}
 */
export function updateDesign(designId, updates) {
  return apiPut(`/design/${designId}`, updates);
}

/**
 * Delete a saved design.
 * @param {string} designId
 * @returns {Promise<void>}
 */
export function deleteDesign(designId) {
  return apiDelete(`/design/${designId}`);
}

/**
 * Fetch a comparison payload for a set of design ids, structured for
 * design-comparison-table.js (grouped rows + per-design values).
 * @param {Array<string>} designIds
 * @param {string} baselineId
 * @returns {Promise<object>}
 */
export function compareDesigns(designIds, baselineId) {
  return apiPost('/design/compare', { designIds, baselineId });
}