export const FIELDS = [
  'case_id', 'question', 'expected_workspace', 'observed_workspace',
  'expected_source', 'observed_source', 'expected_version', 'observed_version',
  'expected_outcome', 'observed_outcome'
];
const outcomes = new Set(['answer', 'human_review']);

export function review(document) {
  if (!document || typeof document !== 'object' || !Array.isArray(document.cases)) {
    throw new Error('Input must contain a cases array');
  }
  if (!document.cases.length) throw new Error('cases must contain at least one observation');
  const seen = new Set();
  const mismatches = [];
  for (const row of document.cases) {
    if (!row || typeof row !== 'object' || Array.isArray(row)) {
      throw new Error('Each observation must be an object');
    }
    for (const field of FIELDS) {
      if (typeof row[field] !== 'string' || !row[field].trim()) {
        throw new Error(`Missing or empty string: ${field}`);
      }
      if (row[field] !== row[field].trim()) {
        throw new Error(`Remove surrounding whitespace: ${field}`);
      }
    }
    if (seen.has(row.case_id)) throw new Error(`Duplicate case_id: ${row.case_id}`);
    seen.add(row.case_id);
    for (const field of ['expected_outcome', 'observed_outcome']) {
      if (!outcomes.has(row[field])) throw new Error(`Unknown outcome: ${field}`);
    }
    for (const field of ['workspace', 'source', 'version', 'outcome']) {
      const expected = row[`expected_${field}`];
      const observed = row[`observed_${field}`];
      if (expected !== observed) mismatches.push({case_id: row.case_id, field, expected, observed});
    }
  }
  return {cases: seen.size, mismatches};
}
