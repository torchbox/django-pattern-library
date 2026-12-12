// Each example loads this classic script immediately after its icon template.
{
    const template = document.currentScript?.previousElementSibling;
    if (template instanceof HTMLTemplateElement) {
        const source = template.content.querySelector('svg');
        const symbols =
            template.previousElementSibling?.querySelectorAll('symbol');
        const list = document.createElement('ul');
        list.setAttribute('aria-label', 'Available icons');

        for (const symbol of symbols ?? []) {
            const icon = source?.cloneNode(true);
            if (!(icon instanceof SVGSVGElement)) {
                continue;
            }
            icon.classList.replace('icon--__icon__', `icon--${symbol.id}`);
            const use = icon.querySelector('use');
            use?.removeAttributeNS('http://www.w3.org/1999/xlink', 'href');
            use?.setAttribute('href', `#${symbol.id}`);

            const item = document.createElement('li');
            item.append(symbol.id, ' ', icon);
            list.append(item);
        }
        template.after(list);
    }
}
