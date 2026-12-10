import stylesheet from '../scss/main.scss?inline';
import persistMenu from './components/persist-menu.js';
import patternSearch from './components/pattern-search.js';
import tabbedContent from './components/tabbed-content.js';
import syntaxHighlighting from './components/syntax-highlighting.js';
import hideMenuMobile from './components/hide-menu-mobile.js';
import { setIframeSize, resizeIframe } from './components/iframe.js';
import { toggleNav, toggleNavItems } from './components/navigation.js';

// Custom base templates load this bundle as the pattern library's only asset.
const style = document.createElement('style');
style.textContent = stylesheet;
document.head.appendChild(style);

document.addEventListener('DOMContentLoaded', () => {
    syntaxHighlighting();
    toggleNavItems();
    resizeIframe();
    setIframeSize();
    toggleNav();
    tabbedContent();
    persistMenu();
    patternSearch();
    hideMenuMobile();
});
