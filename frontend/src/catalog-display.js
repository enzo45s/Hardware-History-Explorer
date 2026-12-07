// Display aliases never replace the stored keys used by imports and evidence.
export function displaySpecification(spec) {
  return { ...(spec.normalized || spec), ...spec.display };
}

export const displayDescription = item => item.display_description ?? item.description;
export const displayConfigurationName = config => config.display_name ?? config.variant_name;
export const displayConfigurations = computer => computer.display_configurations ?? computer.configurations;

// Announcing a system does not establish when it went on sale.
export function displayComputerDate(computer) {
  if (computer.first_release) return computer.first_release;
  if (computer.year) return String(computer.year);
  if (computer.announcement_date) return `Annuncio: ${computer.announcement_date}`;
  return 'Data non disponibile';
}
