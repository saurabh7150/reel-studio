// Prints where Chrome is, for `studio.py check`.
import { chromePath } from './chrome.mjs';
try {
  console.log(chromePath());
} catch {
  process.exit(1);
}
