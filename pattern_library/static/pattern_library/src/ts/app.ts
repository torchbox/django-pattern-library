import '../scss/main.scss';
import { resizeIframe } from './components/iframe.js';
import { toggleNav } from './components/navigation.js';
import { patternSearch } from './components/pattern-search.js';
import { persistMenu } from './components/persist-menu.js';
import { syntaxHighlighting } from './components/syntax-highlighting.js';
import { tabbedContent } from './components/tabbed-content.js';

document.addEventListener('DOMContentLoaded', () => {
    syntaxHighlighting();
    resizeIframe();
    toggleNav();
    tabbedContent();
    persistMenu();
    patternSearch();
});
