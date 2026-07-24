/**
 * Vessel Input Form Component
 * Renders the parametric vessel input form (principal dimensions,
 * form coefficients, vessel type) and handles field-level validation
 * and data collection. This component does not perform calculations
 * or API calls — it only renders the form and emits data via events.
 */

/**
 * Field schema grouped by section. Each field maps to a form-field
 * block styled by forms.css.
 */
const FIELD_SCHEMA = [
  {
    section: 'Principal Dimensions',
    fields: [
      { id: 'lwl', label: 'Length on Waterline', unit: 'm', type: 'number', step: '0.01', min: '0', required: true },
      { id: 'beam', label: 'Beam', unit: 'm', type: 'number', step: '0.01', min: '0', required: true },
      { id: 'draft', label: 'Draft', unit: 'm', type: 'number', step: '0.01', min: '0', required: true },
      { id: 'depth', label: 'Depth', unit: 'm', type: 'number', step: '0.01', min: '0', required: true },
    ],
  },
  {
    section: 'Form Coefficients',
    isCoefficientGroup: true,
    fields: [
      { id: 'cb', label: 'Block Coeff. (Cb)', unit: '', type: 'number', step: '0.001', min: '0', max: '1', required: true },
      { id: 'cp', label: 'Prismatic Coeff. (Cp)', unit: '', type: 'number', step: '0.001', min: '0', max: '1' },
      { id: 'cm', label: 'Midship Coeff. (Cm)', unit: '', type: 'number', step: '0.001', min: '0', max: '1' },
      { id: 'cwp', label: 'Waterplane Coeff. (Cwp)', unit: '', type: 'number', step: '0.001', min: '0', max: '1' },
    ],
  },
  {
    section: 'Loading & Operation',
    fields: [
      { id: 'displacement', label: 'Displacement', unit: 'kg', type: 'number', step: '1', min: '0', required: true },
      { id: 'designSpeed', label: 'Design Speed', unit: 'kn', type: 'number', step: '0.1', min: '0', required: true },
      { id: 'deadrise', label: 'Deadrise Angle', unit: 'deg', type: 'number', step: '0.1', min: '0', max: '50' },
      {
        id: 'vesselType', label: 'Vessel Type', unit: '', type: 'select', required: true,
        options: [
          { value: '', label: 'Select type…' },
          { value: 'survey', label: 'Survey Vessel' },
          { value: 'fishing', label: 'Fishing Boat' },
          { value: 'asv', label: 'Autonomous Surface Vessel' },
        ],
      },
    ],
  },
];

/**
 * Render the vessel input form into a container element.
 * @param {HTMLElement} container
 * @param {object} [initialData]
 */
export function renderVesselInputForm(container, initialData = {}) {
  container.innerHTML = '';
  container.classList.add('vessel-form');
  container.noValidate = true;

  FIELD_SCHEMA.forEach((group) => {
    const section = document.createElement('div');
    section.className = group.isCoefficientGroup
      ? 'vessel-form__section coefficient-group'
      : 'vessel-form__section';

    const title = document.createElement('div');
    title.className = 'vessel-form__section-title';
    title.textContent = group.section;
    section.appendChild(title);

    const fieldsWrap = group.isCoefficientGroup ? section : section;

    group.fields.forEach((field) => {
      fieldsWrap.appendChild(buildField(field, initialData[field.id]));
    });

    container.appendChild(section);
  });

  const actions = document.createElement('div');
  actions.className = 'form-actions';
  actions.innerHTML = `
    <button type="button" class="btn btn-secondary" data-action="reset">Reset</button>
    <button type="submit" class="btn btn-primary" data-action="submit">Run Analysis</button>
  `;
  container.appendChild(actions);

  container.addEventListener('submit', (event) => {
    event.preventDefault();
    handleSubmit(container);
  });

  const resetBtn = container.querySelector('[data-action="reset"]');
  resetBtn.addEventListener('click', () => container.reset());
}

/**
 * Build a single form-field block.
 * @param {object} field
 * @param {string|number} [value]
 * @returns {HTMLElement}
 */
function buildField(field, value) {
  const wrap = document.createElement('div');
  wrap.className = 'form-field';
  wrap.dataset.fieldId = field.id;

  const label = document.createElement('label');
  label.setAttribute('for', `field-${field.id}`);
  label.innerHTML = field.unit
    ? `${field.label} <span class="unit">[${field.unit}]</span>`
    : field.label;
  wrap.appendChild(label);

  let input;
  if (field.type === 'select') {
    input = document.createElement('select');
    field.options.forEach((opt) => {
      const optionEl = document.createElement('option');
      optionEl.value = opt.value;
      optionEl.textContent = opt.label;
      input.appendChild(optionEl);
    });
  } else {
    input = document.createElement('input');
    input.type = field.type;
    if (field.step) input.step = field.step;
    if (field.min !== undefined) input.min = field.min;
    if (field.max !== undefined) input.max = field.max;
  }

  input.id = `field-${field.id}`;
  input.name = field.id;
  if (field.required) input.required = true;
  if (value !== undefined) input.value = value;

  input.addEventListener('blur', () => validateField(wrap, input, field));

  wrap.appendChild(input);

  const error = document.createElement('div');
  error.className = 'form-field__error';
  error.textContent = requiredMessage(field);
  wrap.appendChild(error);

  return wrap;
}

/**
 * Validate a single field and toggle the has-error state.
 * @param {HTMLElement} wrap
 * @param {HTMLInputElement|HTMLSelectElement} input
 * @param {object} field
 * @returns {boolean} isValid
 */
function validateField(wrap, input, field) {
  const isValid = input.checkValidity();
  wrap.classList.toggle('has-error', !isValid);
  return isValid;
}

function requiredMessage(field) {
  if (field.min !== undefined && field.max !== undefined) {
    return `Enter a value between ${field.min} and ${field.max}.`;
  }
  return `${field.label} is required.`;
}

/**
 * Validate all fields, collect data, and dispatch the submit event.
 * @param {HTMLElement} formEl
 */
function handleSubmit(formEl) {
  const fieldWraps = formEl.querySelectorAll('.form-field');
  let allValid = true;

  fieldWraps.forEach((wrap) => {
    const input = wrap.querySelector('input, select');
    const field = FIELD_SCHEMA.flatMap((g) => g.fields).find((f) => f.id === wrap.dataset.fieldId);
    const isValid = validateField(wrap, input, field);
    if (!isValid) allValid = false;
  });

  if (!allValid) {
    const firstError = formEl.querySelector('.has-error input, .has-error select');
    if (firstError) firstError.focus();
    return;
  }

  const data = collectFormData(formEl);
  formEl.dispatchEvent(
    new CustomEvent('vessel-form:submit', { detail: data, bubbles: true })
  );
}

/**
 * Collect current form values into a plain data object.
 * @param {HTMLElement} formEl
 * @returns {object}
 */
export function collectFormData(formEl) {
  const data = {};
  formEl.querySelectorAll('input, select').forEach((input) => {
    if (!input.name) return;
    data[input.name] = input.type === 'number' ? parseFloat(input.value) : input.value;
  });
  return data;
}

/**
 * Populate the form fields from a data object (e.g. when a preset is applied).
 * @param {HTMLElement} formEl
 * @param {object} data
 */
export function populateForm(formEl, data) {
  Object.entries(data).forEach(([key, value]) => {
    const input = formEl.querySelector(`[name="${key}"]`);
    if (input) input.value = value;
  });
}