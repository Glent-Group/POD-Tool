import { projectConfig } from 'glent/eslint';

// The legacy baseline and lint exceptions live in .glent/ and are managed
// by glent and agents (guidelines/REFACTORING.md -> Baselines).
export default projectConfig(import.meta.dirname);
