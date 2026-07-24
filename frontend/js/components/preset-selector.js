/**
 * Preset Selector Component
 * Renders selectable vessel-type preset chips (e.g. Survey Vessel,
 * Fishing Boat) and dispatches a custom event when a preset is chosen.
 */

/**
 * Render preset chips into a container element.
 * @param {HTMLElement} container - target element (e.g. .preset-selector)
 * @param {Array<{id: string, label: string, description?: string}>} presets
 * @param {string|null} activePresetId
 */
export function renderPresetSelector(container, presets, activePresetId = null) {
  container.innerHTML = '';
  container.setAttribute('role', 'group');
  container.setAttribute('aria-label', 'Vessel type presets');

  presets.forEach((preset) => {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'preset-chip';
    chip.dataset.presetId = preset.id;
    chip.textContent = preset.label;
    chip.setAttribute('aria-pressed', String(preset.id === activePresetId));
    if (preset.description) {
      chip.title = preset.description;
    }

    chip.addEventListener('click', () => {
      setActivePreset(container, preset.id);
      container.dispatchEvent(
        new CustomEvent('preset:selected', {
          detail: { presetId: preset.id, preset },
          bubbles: true,
        })
      );
    });

    container.appendChild(chip);
  });
}

/**
 * Update aria-pressed state across all chips in the container.
 * @param {HTMLElement} container
 * @param {string} presetId
 */
export function setActivePreset(container, presetId) {
  const chips = container.querySelectorAll('.preset-chip');
  chips.forEach((chip) => {
    chip.setAttribute('aria-pressed', String(chip.dataset.presetId === presetId));
  });
}