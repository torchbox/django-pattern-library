import '../scss/main.scss';
import persistMenu from './components/persist-menu';
import patternSearch from './components/pattern-search';
import tabbedContent from './components/tabbed-content';
import syntaxHighlighting from './components/syntax-highlighting';
import hideMenuMobile from './components/hide-menu-mobile';
import { resizeIframe } from './components/iframe';
import { toggleNav, toggleNavItems } from './components/navigation';

document.addEventListener('DOMContentLoaded', () => {
    syntaxHighlighting();
    toggleNavItems();
    resizeIframe();
    toggleNav();
    tabbedContent();
    persistMenu();
    patternSearch();
    hideMenuMobile();
});
