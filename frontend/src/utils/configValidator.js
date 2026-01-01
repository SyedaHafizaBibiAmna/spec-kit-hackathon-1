/**
 * Configuration Validator for RAG Chatbot
 * Validates configuration settings and provides defaults
 */

// Define expected configuration structure and defaults
const configSchema = {
  api: {
    baseUrl: {
      type: 'string',
      required: true,
      default: 'http://localhost:8000',
      validator: (value) => {
        try {
          new URL(value);
          return true;
        } catch {
          return false;
        }
      }
    },
    apiKey: {
      type: 'string',
      required: false,
      default: null
    },
    timeout: {
      type: 'number',
      required: false,
      default: 30000, // 30 seconds
      validator: (value) => typeof value === 'number' && value > 0
    }
  },
  chatbot: {
    initialOpen: {
      type: 'boolean',
      required: false,
      default: false
    },
    contextAware: {
      type: 'boolean',
      required: false,
      default: true
    },
    theme: {
      type: 'string',
      required: false,
      default: 'light',
      validator: (value) => ['light', 'dark'].includes(value)
    },
    position: {
      type: 'string',
      required: false,
      default: 'bottom-right',
      validator: (value) => ['bottom-right', 'bottom-left', 'top-right', 'top-left'].includes(value)
    }
  },
  session: {
    timeout: {
      type: 'number',
      required: false,
      default: 1800000, // 30 minutes in milliseconds
      validator: (value) => typeof value === 'number' && value > 0
    },
    storageKey: {
      type: 'string',
      required: false,
      default: 'rag_chat_session'
    }
  },
  ui: {
    maxMessageLength: {
      type: 'number',
      required: false,
      default: 2000,
      validator: (value) => typeof value === 'number' && value > 0
    },
    maxHistoryLength: {
      type: 'number',
      required: false,
      default: 50,
      validator: (value) => typeof value === 'number' && value > 0
    }
  },
  features: {
    enabled: {
      type: 'boolean',
      required: false,
      default: true
    },
    rateLimiting: {
      type: 'boolean',
      required: false,
      default: false
    }
  }
};

/**
 * Validates a configuration object against the schema
 * @param {Object} config - Configuration object to validate
 * @returns {Object} Validation result with isValid flag and errors array
 */
function validateConfig(config) {
  const errors = [];

  // Check if config is an object
  if (!config || typeof config !== 'object') {
    return {
      isValid: false,
      errors: ['Configuration must be an object']
    };
  }

  // Validate each section of the configuration
  for (const [sectionKey, sectionSchema] of Object.entries(configSchema)) {
    const sectionValue = config[sectionKey];

    // Check if section exists in config
    if (!sectionValue || typeof sectionValue !== 'object') {
      errors.push(`Configuration section '${sectionKey}' is missing or not an object`);
      continue;
    }

    // Validate each field in the section
    for (const [fieldKey, fieldSchema] of Object.entries(sectionSchema)) {
      const fieldValue = sectionValue[fieldKey];
      const isRequired = fieldSchema.required === true;

      // Check if required field is missing
      if (isRequired && (fieldValue === undefined || fieldValue === null)) {
        errors.push(`Required configuration field '${sectionKey}.${fieldKey}' is missing`);
        continue;
      }

      // Skip validation for undefined optional fields
      if (fieldValue === undefined || fieldValue === null) {
        continue;
      }

      // Check type
      if (typeof fieldValue !== fieldSchema.type) {
        errors.push(`Configuration field '${sectionKey}.${fieldKey}' has incorrect type. Expected ${fieldSchema.type}, got ${typeof fieldValue}`);
        continue;
      }

      // Run custom validator if provided
      if (fieldSchema.validator && typeof fieldSchema.validator === 'function') {
        if (!fieldSchema.validator(fieldValue)) {
          errors.push(`Configuration field '${sectionKey}.${fieldKey}' failed validation`);
          continue;
        }
      }
    }
  }

  return {
    isValid: errors.length === 0,
    errors
  };
}

/**
 * Applies default values to a configuration object
 * @param {Object} config - Configuration object to apply defaults to
 * @returns {Object} Configuration object with defaults applied
 */
function applyDefaults(config) {
  const result = { ...config };

  for (const [sectionKey, sectionSchema] of Object.entries(configSchema)) {
    // Initialize section if it doesn't exist
    if (!result[sectionKey] || typeof result[sectionKey] !== 'object') {
      result[sectionKey] = {};
    }

    // Apply defaults for each field in the section
    for (const [fieldKey, fieldSchema] of Object.entries(sectionSchema)) {
      // Only apply default if field is not defined
      if (result[sectionKey][fieldKey] === undefined) {
        result[sectionKey][fieldKey] = fieldSchema.default;
      }
    }
  }

  return result;
}

/**
 * Validates and normalizes the configuration
 * @param {Object} config - Raw configuration object
 * @returns {Object} Validated and normalized configuration
 */
function validateAndNormalizeConfig(config) {
  // Apply defaults first
  const configWithDefaults = applyDefaults(config);

  // Validate the configuration
  const validation = validateConfig(configWithDefaults);

  if (!validation.isValid) {
    console.warn('Configuration validation warnings:', validation.errors);
    // We still return the config with defaults applied even if validation fails
    // This allows the app to continue running with potentially invalid values
  }

  return {
    config: configWithDefaults,
    validation
  };
}

/**
 * Gets the default configuration
 * @returns {Object} Default configuration object
 */
function getDefaultConfig() {
  const defaultConfig = {};

  for (const [sectionKey, sectionSchema] of Object.entries(configSchema)) {
    defaultConfig[sectionKey] = {};
    for (const [fieldKey, fieldSchema] of Object.entries(sectionSchema)) {
      defaultConfig[sectionKey][fieldKey] = fieldSchema.default;
    }
  }

  return defaultConfig;
}

// Export the validation functions
module.exports = {
  validateConfig,
  applyDefaults,
  validateAndNormalizeConfig,
  getDefaultConfig,
  configSchema
};