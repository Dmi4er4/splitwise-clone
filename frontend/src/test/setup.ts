import '@testing-library/jest-dom';
import { afterEach } from 'vitest';
import { cleanup } from '@testing-library/react';
import '../i18n/config'; // Initialize i18n for tests

// Cleanup after each test
afterEach(() => {
  cleanup();
});

