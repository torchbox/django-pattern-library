import '../scss/main.scss';
import persistMenu from './components/persist-menu';
import patternSearch from './components/pattern-search';
import tabbedContent from './components/tabbed-content';
import syntaxHighlighting from './components/syntax-highlighting';
import { resizeIframe } from './components/iframe';
import { toggleNav } from './components/navigation';

document.addEventListener('DOMContentLoaded', () => {
    syntaxHighlighting();
    resizeIframe();
    toggleNav();
    tabbedContent();
    persistMenu();
    patternSearch();
});
